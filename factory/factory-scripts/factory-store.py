#!/usr/bin/env python3
"""factory-store — JSON canonical store cho Factory Z.

Chỉ dùng Python 3 stdlib. Không network. Chỉ ghi dưới `artifact_root`.

    factory-store.py direction init --artifact-root <abs> --name <slug> \
        --route <GĐ1→GĐ2→GĐ3|direct> [--task-thread <text>] \
        [--approver <approval=owner> ...]
    factory-store.py direction approve --artifact-root <abs> \
        --decision approved-do|approved-no-do --approved-by <who> \
        --quote <text> --at <ISO8601> --channel <label> [--expected-sha256 <hex>]
    factory-store.py direction show --artifact-root <abs>
    factory-store.py order write --artifact-root <abs> --input <abs order JSON>
    factory-store.py order show --order-file <abs order JSON>
    factory-store.py state init --artifact-root <abs> --direction-file <abs> \
        --order-file <abs> [--order-file <abs> ...] [--render]
    factory-store.py state handover --artifact-root <abs> --order <id> \
        --stage <GĐ1|GĐ2|GĐ3|direct> --session <ses_...> --workspace <abs> \
        --dispatch-ref <d-NN-token-xxxxxxxx> --dispatch-mode cli|manual \
        --at <ISO8601> --expect-revision <n>
    factory-store.py state approve --artifact-root <abs> --order <id> \
        --stage <stage> --approval <ui|scenario|tech|direct> \
        --result approved|rejected --evidence <abs> [--evidence <abs> ...] \
        --at <ISO8601> --expect-revision <n>
    factory-store.py state block --artifact-root <abs> --order <id> \
        --stage <stage> --reason <code> --owner <who> --next-check <text> \
        --at <ISO8601> --expect-revision <n>
    factory-store.py state change --artifact-root <abs> --order <id> \
        --scope <text> --route-delta <text> --invalidated-approvals <text> \
        --decision-source <text> --new-order <id> --status <text> \
        --at <ISO8601> --expect-revision <n>
    factory-store.py state order-transition --artifact-root <abs> --order <id> \
        --to <status> --at <ISO8601> --expect-revision <n>
    factory-store.py state close-direction --artifact-root <abs> \
        --at <ISO8601> --expect-revision <n>
    factory-store.py state render --artifact-root <abs>
    factory-store.py state show --artifact-root <abs>

Mã lỗi: `[factory-store] <code>: <message>`. Exit 2 cho lỗi tham số/schema,
exit 1 cho lỗi đọc/ghi. Không transaction nhiều file.
"""

from __future__ import annotations

import argparse
import errno
import fcntl
import hashlib
import json
import os
import re
import secrets
import stat
import sys
import tempfile
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path

DIRECTION_SCHEMA = "factory-direction/v2"
ORDER_SCHEMA = "factory-order/v1"
STATE_SCHEMA = "factory-state/v3"
EVIDENCE_SCHEMA = "factory-evidence/v2"

STAGES = ("GĐ1", "GĐ2", "GĐ3", "direct")
STAGE_APPROVAL = {"GĐ1": "ui", "GĐ2": "scenario", "GĐ3": "tech", "direct": "direct"}
APPROVALS = ("ui", "scenario", "tech", "direct")
DEFAULT_APPROVERS = {
    "ui": "người làm",
    "scenario": "người làm",
    "tech": "factory-ori",
    "direct": "người làm",
}
DEFAULT_AGENT_MAP = {
    "GĐ1": "factory-rei",
    "GĐ2": "factory-bard",
    "GĐ3": "factory-jack",
    "direct": "factory-jack",
}
DEFAULT_CHANNELS = {
    "exchange": "session-chat",
    "approval": "session-chat",
}
DIRECTION_STATUS = {"draft", "awaiting-user", "approved-do", "approved-no-do"}
APPROVED = {"approved-do", "approved-no-do"}
DIRECTION_LIVE = {"ordered", "closed"}
ORDER_STATUSES = {
    "draft", "queued", "handed-off", "in-progress", "waiting-approval",
    "blocked", "done", "cancelled",
}
STAGE_STATUSES = {"pending", "in-progress", "waiting-approval", "approved", "rejected", "blocked"}
ORDER_TRANSITIONS = {
    "draft": {"queued", "cancelled"},
    "queued": {"handed-off", "in-progress", "cancelled"},
    "handed-off": {"in-progress", "cancelled"},
    "in-progress": {"waiting-approval", "blocked", "cancelled"},
    "waiting-approval": {"in-progress", "blocked", "done", "cancelled"},
    "blocked": {"in-progress", "cancelled"},
    "done": set(),
    "cancelled": set(),
}
BLOCKED_REASONS = {
    "missing-info", "dependency", "dependency-cancelled", "permission",
    "agent-not-allowed", "directory-not-allowed", "unverified-report",
    "wrong-owner", "missing-evidence", "approval-not-ready", "stale-evidence",
    "state-evidence-mismatch", "duplicate-trigger", "duplicate-dispatch",
    "dispatch-ambiguous", "session-unverified", "dispatch-failed",
    "session-not-ready", "scope-change-rejected", "manual-required",
}
APPROVAL_EVIDENCE_KIND = {"ui": "single", "scenario": "bundle", "tech": "bundle", "direct": "single"}
APPROVAL_ASSURANCE = {
    "ui": {"self-attested"},
    "scenario": {"self-attested"},
    "tech": {"lifecycle-approvals", "evidence-audit"},
    "direct": {"human-direct"},
}
ORDER_RE = re.compile(r"^order-([0-9]{2})-[a-z0-9-]+$")
SESSION_RE = re.compile(r"^ses_[A-Za-z0-9]+$")
DISPATCH_RE = re.compile(r"^d-([0-9]{2})-(gd1|gd2|gd3|direct)-([a-z0-9]{8})$")
AC_RE = re.compile(r"^AC[0-9]+$")
PLACEHOLDER_RE = re.compile(r"<[^>]+>")
CHANNEL_RE = re.compile(r"[^\x00-\x1f\x7f]{1,128}")
APPROVAL_STAGE = {approval: stage for stage, approval in STAGE_APPROVAL.items()}
ROUTES = {"GĐ1→GĐ2→GĐ3", "GĐ2→GĐ3", "GĐ1", "GĐ2", "GĐ3", "direct"}


class StoreError(Exception):
    def __init__(self, code: str, message: str, status: int = 2):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status


def fail(exc: Exception) -> int:
    if isinstance(exc, StoreError):
        print(f"[factory-store] {exc.code}: {exc.message}", file=sys.stderr)
        return exc.status
    print(f"[factory-store] io-error: {exc}", file=sys.stderr)
    return 1


# ---------------------------------------------------------------------------
# Time / paths
# ---------------------------------------------------------------------------


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def now_dt() -> datetime:
    return datetime.now().astimezone()


def expect_int(value, label: str) -> int:
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise StoreError("schema-invalid", f"{label} phải là số nguyên: {value!r}") from exc


def iso_at(value: str, label: str) -> str:
    try:
        when = datetime.fromisoformat(value)
    except ValueError as exc:
        raise StoreError("schema-invalid", f"{label} không phải ISO8601: {value}") from exc
    if when.tzinfo is None:
        raise StoreError("schema-invalid", f"{label} phải có timezone: {value}")
    return when.isoformat()


def absolute_dir(value: str, label: str) -> Path:
    path = Path(value)
    if not path.is_absolute():
        raise StoreError("path-invalid", f"{label} phải là đường dẫn tuyệt đối: {value}")
    try:
        info = path.lstat()
    except OSError as exc:
        raise StoreError("path-invalid", f"không lstat được {label}: {exc}") from exc
    if stat.S_ISLNK(info.st_mode):
        raise StoreError("path-invalid", f"{label} không được là symlink: {path}")
    if not stat.S_ISDIR(info.st_mode):
        raise StoreError("path-invalid", f"{label} phải là directory: {path}")
    return Path(os.path.realpath(path))


def absolute_file(value: str, label: str, roots=None) -> Path:
    path = Path(value)
    if not path.is_absolute():
        raise StoreError("path-invalid", f"{label} phải là đường dẫn tuyệt đối: {value}")
    try:
        info = path.lstat()
    except OSError as exc:
        raise StoreError("path-invalid", f"không lstat được {label}: {exc}") from exc
    if stat.S_ISLNK(info.st_mode):
        raise StoreError("path-invalid", f"{label} không được là symlink: {path}")
    if not stat.S_ISREG(info.st_mode):
        raise StoreError("path-invalid", f"{label} phải là regular file: {path}")
    resolved = Path(os.path.realpath(path))
    if roots is not None and not inside(resolved, roots):
        raise StoreError("path-invalid", f"{label} nằm ngoài trusted root: {resolved}")
    return resolved


def inside(path: Path, roots) -> bool:
    resolved = Path(os.path.realpath(path))
    return any(resolved == root or root in resolved.parents for root in roots)


# ---------------------------------------------------------------------------
# JSON / atomic write / lock
# ---------------------------------------------------------------------------


def read_json(path: Path, label: str, schema: str | None = None) -> dict:
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise StoreError("io-error", f"không đọc được {label}: {exc}", 1) from exc
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise StoreError("schema-invalid", f"{label} không phải UTF-8: {exc}") from exc
    if "\x00" in text:
        raise StoreError("schema-invalid", f"{label} chứa NUL")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise StoreError("schema-invalid", f"{label} không phải JSON hợp lệ: {exc}") from exc
    if not isinstance(data, dict):
        raise StoreError("schema-invalid", f"{label} phải là JSON object")
    if schema is not None and data.get("schema") != schema:
        raise StoreError(
            "schema-invalid", f"{label} sai schema: {data.get('schema')!r}, cần {schema}"
        )
    return data


def atomic_write(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    fd, name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent))
    tmp = Path(name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
        dir_fd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(dir_fd)
        finally:
            os.close(dir_fd)
    except OSError as exc:
        try:
            tmp.unlink()
        except OSError:
            pass
        raise StoreError("io-error", f"không ghi được {path}: {exc}", 1) from exc


def atomic_create(path: Path, data: dict) -> None:
    payload = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    fd, name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent))
    tmp = Path(name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        try:
            os.link(tmp, path)
        except FileExistsError as exc:
            raise StoreError("order-conflict", f"{path.name} đã tồn tại", 2) from exc
        dir_fd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(dir_fd)
        finally:
            os.close(dir_fd)
    except OSError as exc:
        raise StoreError("io-error", f"không ghi được {path}: {exc}", 1) from exc
    finally:
        try:
            tmp.unlink()
        except OSError:
            pass


@contextmanager
def file_lock(path: Path):
    lock_path = path.with_name(path.name + ".lock")
    try:
        fd = os.open(lock_path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    except OSError as exc:
        raise StoreError("path-invalid", f"không mở được lock {lock_path}: {exc}") from exc
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode):
            raise StoreError("path-invalid", f"lock không phải regular file: {lock_path}")
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        try:
            fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------


def require(cond: bool, code: str, message: str) -> None:
    if not cond:
        raise StoreError(code, message)


def require_text(value, code: str, label: str) -> str:
    require(isinstance(value, str), "schema-invalid", f"{label} phải là string")
    require(value.strip() != "", code, f"{label} không được rỗng")
    require(not PLACEHOLDER_RE.search(value), code, f"{label} còn placeholder")
    return value


def require_channel(value, code: str = "approval-invalid", label: str = "channel") -> str:
    """Nhãn kênh là metadata mờ do tầng gọi khai; không xác thực và không cấp quyền."""
    require(isinstance(value, str), code, f"{label} phải là string")
    require(value.strip() != "", code, f"{label} không được rỗng")
    require(not PLACEHOLDER_RE.search(value), code, f"{label} còn placeholder")
    require(CHANNEL_RE.fullmatch(value.strip()) is not None, code,
            f"{label} phải dài 1..128 ký tự và không chứa ký tự điều khiển")
    return value.strip()


def require_text_list(value, code: str, label: str, allow_empty: bool = False) -> list:
    require(isinstance(value, list), "schema-invalid", f"{label} phải là mảng")
    if not allow_empty:
        require(len(value) > 0, code, f"{label} không được rỗng")
    for item in value:
        require_text(item, code, label)
    return value


def require_abs_path(value, code: str, label: str) -> str:
    require(isinstance(value, str), "schema-invalid", f"{label} phải là string")
    require(not PLACEHOLDER_RE.search(value), code, f"{label} còn placeholder")
    require(Path(value).is_absolute(), code, f"{label} phải là đường dẫn tuyệt đối: {value}")
    return value


def parse_route(value) -> list:
    require(isinstance(value, str), "schema-invalid", "route phải là string")
    raw = value.strip()
    require(raw != "", "route-invalid", "route không được rỗng")
    parts = [item.strip() for item in raw.split("→")]
    require(all(parts), "route-invalid", f"route có stage rỗng: {value}")
    for stage in parts:
        require(stage in STAGES, "route-invalid", f"route có stage lạ: {stage}")
    require(len(set(parts)) == len(parts), "route-invalid", f"route bị trùng stage: {value}")
    joined = "→".join(parts)
    require(joined in ROUTES, "route-invalid", f"route không thuộc bộ hợp lệ: {joined}")
    return parts


def is_contiguous_subsequence(part: list, whole: list) -> bool:
    """Dãy con liên tiếp, giữ thứ tự (plan §4.2/§4.4)."""
    if not part or len(part) > len(whole):
        return False
    size = len(part)
    return any(whole[index:index + size] == part for index in range(len(whole) - size + 1))


def validate_approvers(value, required: bool) -> dict:
    require(isinstance(value, dict), "schema-invalid", "approvers phải là object")
    if required:
        require(set(value) == set(APPROVALS), "schema-invalid", f"approvers phải có đủ {sorted(APPROVALS)}")
    for approval, approver in value.items():
        require(approval in APPROVALS, "schema-invalid", f"approvers có approval lạ: {approval}")
        require_text(approver, "schema-invalid", f"approvers.{approval}")
    if required:
        require(value["tech"] == "factory-ori", "schema-invalid", "approvers.tech phải là factory-ori")
    return value


def validate_channels(value) -> dict:
    require(isinstance(value, dict), "schema-invalid", "state.channels phải là object")
    require(set(value) == {"exchange", "approval"}, "schema-invalid",
            "state.channels phải có đúng hai trường exchange và approval")
    for key in ("exchange", "approval"):
        require_text(value[key], "schema-invalid", f"state.channels.{key}")
    return value


def validate_direction(data: dict) -> dict:
    status = data.get("status")
    require(status in DIRECTION_STATUS, "direction-status", f"direction.status không hợp lệ: {status!r}")
    route = parse_route(data.get("route"))
    require_text(data.get("name"), "schema-invalid", "direction.name")
    validate_approvers(data.get("approvers", {}), required=status == "approved-do")
    require_text(data.get("created_by", ""), "schema-invalid", "direction.created_by")
    require("task_thread" in data, "schema-invalid", "direction thiếu task_thread")
    require(isinstance(data.get("task_thread"), str), "schema-invalid", "direction.task_thread phải là string")
    approval = data.get("approval")
    if status in APPROVED:
        require(isinstance(approval, dict), "approval-invalid", "direction đã duyệt nhưng thiếu approval")
        require(approval.get("decision") == status, "approval-invalid", "approval.decision không khớp status")
        require_text(approval.get("quote"), "approval-invalid", "approval.quote")
        require(approval.get("source") == "direct-session", "approval-invalid", "approval.source phải là direct-session")
        require_channel(approval.get("channel"), "approval-invalid", "approval.channel")
        require(approval.get("assurance") == "self-attested", "approval-invalid", "approval.assurance phải là self-attested")
        require_text(approval.get("approved_by"), "approval-invalid", "approval.approved_by")
        require("session" not in approval, "approval-invalid", "approval không được có session")
        iso_at(approval.get("at", ""), "approval.at")
    else:
        require(approval is None, "approval-invalid", "direction chưa duyệt nhưng có approval")
    iso_at(data.get("updated_at", ""), "direction.updated_at")
    return data


def validate_approval_ready(data: dict) -> None:
    require(data.get("status") == "approved-do", "direction-status", "direction chưa approved-do")
    require(isinstance(data.get("approval"), dict), "approval-invalid", "direction thiếu approval")


def load_direction(root: Path) -> dict:
    path = direction_path(root)
    if not path.exists():
        raise StoreError("missing-canonical", f"thiếu {path.name} trong artifact_root")
    path = absolute_file(str(path), "direction.json", [root])
    data = read_json(path, "direction.json", DIRECTION_SCHEMA)
    validate_direction(data)
    return data


# ---------------------------------------------------------------------------
# Direction commands
# ---------------------------------------------------------------------------


def direction_path(root: Path) -> Path:
    return root / "direction.json"


def cmd_direction_init(args) -> int:
    try:
        root = absolute_dir(args.artifact_root, "artifact-root")
        route = "→".join(parse_route(args.route))
        approvers = dict(DEFAULT_APPROVERS)
        for item in args.approver or []:
            approval, sep, approver = item.partition("=")
            require(bool(sep), "schema-invalid", f"--approver phải dạng <approval>=<người duyệt>: {item}")
            require(approval.strip() in APPROVALS, "schema-invalid", f"approval lạ: {approval}")
            require_text(approver.strip(), "schema-invalid", f"approvers.{approval}")
            approvers[approval.strip()] = approver.strip()
        data = {
            "schema": DIRECTION_SCHEMA,
            "name": args.name.strip(),
            "status": args.status,
            "created_by": args.created_by,
            "route": route,
            "approvers": approvers,
            "task_thread": args.task_thread.strip(),
            "approval": None,
            "updated_at": now_iso(),
        }
        validate_direction(data)
        path = direction_path(root)
        if path.exists():
            existing = read_json(path, "direction.json", DIRECTION_SCHEMA)
            require(
                existing.get("status") not in APPROVED,
                "direction-status",
                "direction đã duyệt; không ghi đè",
            )
        atomic_write(path, data)
    except (StoreError, OSError) as exc:
        return fail(exc)
    print(path)
    return 0


def cmd_direction_approve(args) -> int:
    try:
        root = absolute_dir(args.artifact_root, "artifact-root")
        path = direction_path(root)
        raw = path.read_bytes()
        if args.expected_sha256:
            actual = hashlib.sha256(raw).hexdigest()
            require(
                actual == args.expected_sha256.strip().lower(),
                "stale-direction",
                f"sha256 lệch: file={actual}",
            )
        data = read_json(path, "direction.json", DIRECTION_SCHEMA)
        validate_direction(data)
        require(
            data.get("status") == "awaiting-user",
            "direction-status",
            f"direction.status={data.get('status')!r}; cần awaiting-user",
        )
        require(args.decision in APPROVED, "schema-invalid", f"decision lạ: {args.decision}")
        require_text(args.quote, "approval-invalid", "quote")
        require_text(args.approved_by, "approval-invalid", "approved-by")
        channel = require_channel(args.channel)
        at = iso_at(args.at, "--at")
        validate_approvers(data.get("approvers", {}), required=args.decision == "approved-do")
        data["status"] = args.decision
        data["approval"] = {
            "decision": args.decision,
            "quote": args.quote.strip(),
            "source": "direct-session",
            "channel": channel,
            "assurance": "self-attested",
            "approved_by": args.approved_by.strip(),
            "at": at,
        }
        data["updated_at"] = at
        validate_direction(data)
        atomic_write(path, data)
    except (StoreError, OSError) as exc:
        return fail(exc)
    print(path)
    return 0


def cmd_direction_show(args) -> int:
    try:
        root = absolute_dir(args.artifact_root, "artifact-root")
        data = read_json(direction_path(root), "direction.json", DIRECTION_SCHEMA)
        validate_direction(data)
    except (StoreError, OSError) as exc:
        return fail(exc)
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0


# ---------------------------------------------------------------------------
# Order commands
# ---------------------------------------------------------------------------


ORDER_FORBIDDEN_FIELDS = ("status", "approvals", "agent_map", "stages", "evidence", "payload_digest")


def validate_order(data: dict, direction: dict, root: Path) -> dict:
    for field in ORDER_FORBIDDEN_FIELDS:
        require(field not in data, "schema-invalid", f"order không được có trường sống '{field}'")
    order_id = data.get("order")
    require(isinstance(order_id, str) and ORDER_RE.match(order_id), "order-invalid", f"order lạ: {order_id!r}")
    route = parse_route(data.get("route"))
    approved = parse_route(direction.get("route"))
    require(
        is_contiguous_subsequence(route, approved),
        "route-not-approved",
        f"route {data.get('route')!r} không phải dãy con liên tiếp của {direction.get('route')!r}",
    )
    direction_path_value = require_abs_path(data.get("direction"), "path-invalid", "order.direction")
    metadata_value = require_abs_path(
        data.get("direction_metadata"), "path-invalid", "order.direction_metadata"
    )
    expected_metadata = os.path.realpath(direction_path(root))
    require(
        os.path.realpath(metadata_value) == expected_metadata,
        "path-invalid",
        f"order.direction_metadata không phải {expected_metadata}",
    )
    require(
        os.path.dirname(os.path.realpath(metadata_value))
        == os.path.dirname(os.path.realpath(direction_path_value)),
        "path-invalid",
        "order.direction và direction_metadata khác thư mục",
    )

    require_text_list(data.get("objective"), "schema-invalid", "order.objective")
    require_text_list(data.get("scope"), "schema-invalid", "order.scope")
    require_text_list(data.get("out_of_scope"), "schema-invalid", "order.out_of_scope", allow_empty=True)

    criteria = data.get("acceptance_criteria")
    require(isinstance(criteria, list) and criteria, "schema-invalid", "order.acceptance_criteria không được rỗng")
    seen = set()
    for item in criteria:
        require(isinstance(item, dict), "schema-invalid", "acceptance_criteria phải là object")
        ac_id = item.get("id")
        require(
            isinstance(ac_id, str) and AC_RE.match(ac_id),
            "schema-invalid",
            f"AC id không hợp lệ: {ac_id!r}",
        )
        require(ac_id not in seen, "schema-invalid", f"AC id trùng: {ac_id}")
        seen.add(ac_id)
        require_text(item.get("text"), "schema-invalid", f"{ac_id}.text")
    require(len(seen) == len(criteria), "schema-invalid", "acceptance_criteria id trùng")

    references = data.get("references")
    require(isinstance(references, dict), "schema-invalid", "order.references phải là object")
    unknown = set(references) - {"ui_handover", "scenario", "other"}
    require(not unknown, "schema-invalid", f"order.references có khóa lạ: {sorted(unknown)}")
    for key in ("ui_handover", "scenario", "other"):
        value = references.get(key, [])
        require(isinstance(value, list), "schema-invalid", f"order.references.{key} phải là mảng")
        for path_value in value:
            require_abs_path(path_value, "path-invalid", f"order.references.{key}")

    repo_map = data.get("repo_map")
    require(isinstance(repo_map, list) and repo_map, "schema-invalid", "order.repo_map không được rỗng")
    rows = {}
    for row in repo_map:
        require(isinstance(row, dict), "schema-invalid", "repo_map phải là object")
        require(
            set(row) == {"stage", "repo", "repo_root", "expected_workspace"},
            "schema-invalid",
            "repo_map cần đúng stage, repo, repo_root, expected_workspace",
        )
        stage = row["stage"]
        require(stage in STAGES, "stage-invalid", f"repo_map stage lạ: {stage}")
        require(stage not in rows, "schema-invalid", f"repo_map trùng stage: {stage}")
        require_text(row["repo"], "schema-invalid", f"repo_map[{stage}].repo")
        repo_root = absolute_dir(row["repo_root"], f"repo_map[{stage}].repo_root")
        workspace = row["expected_workspace"]
        require_abs_path(workspace, "path-invalid", f"repo_map[{stage}].expected_workspace")
        require(
            inside(Path(workspace), [repo_root]),
            "directory-not-allowed",
            f"repo_map[{stage}].expected_workspace nằm ngoài repo_root",
        )
        rows[stage] = row
    require(
        set(rows) == set(route),
        "schema-invalid",
        f"repo_map phải có đúng các stage {route}",
    )

    for key in ("depends_on", "supersedes"):
        value = data.get(key, [])
        require(isinstance(value, list), "schema-invalid", f"order.{key} phải là mảng")
        for dep in value:
            require(
                isinstance(dep, str) and ORDER_RE.match(dep),
                "schema-invalid",
                f"order.{key} có id lạ: {dep!r}",
            )
            require(dep != order_id, "schema-invalid", f"order.{key} không được self")
    iso_at(data.get("created_at", ""), "order.created_at")
    return data


def cmd_order_write(args) -> int:
    try:
        root = absolute_dir(args.artifact_root, "artifact-root")
        direction = load_direction(root)
        validate_approval_ready(direction)
        source = absolute_file(args.input, "order-input")
        data = read_json(source, "order-input", ORDER_SCHEMA)
        validate_order(data, direction, root)
        target = root / f"{data['order']}.json"
        if target.exists():
            existing = read_json(target, target.name, ORDER_SCHEMA)
            if existing == data:
                print(target)
                return 0
            raise StoreError("order-conflict", f"{target.name} đã tồn tại với nội dung khác")
        atomic_create(target, data)
    except (StoreError, OSError) as exc:
        return fail(exc)
    print(target)
    return 0


def cmd_order_show(args) -> int:
    try:
        path = absolute_file(args.order_file, "order-file")
        data = read_json(path, path.name, ORDER_SCHEMA)
    except (StoreError, OSError) as exc:
        return fail(exc)
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0


# ---------------------------------------------------------------------------
# State commands
# ---------------------------------------------------------------------------


def state_path(root: Path) -> Path:
    return root / "factory-state.json"


def latest_handover_at(data: dict, order: str, stage: str):
    values = []
    for row in data.get("handover", []):
        if row.get("order") == order and row.get("stage") == stage:
            try:
                values.append(datetime.fromisoformat(row["at"]))
            except (KeyError, ValueError) as exc:
                raise StoreError("schema-invalid", f"handover.at không hợp lệ: {row!r}") from exc
    return max(values) if values else None


def stage_row(data: dict, order: str, stage: str) -> dict:
    matches = [
        row for row in data.get("stages", [])
        if row.get("order") == order and row.get("stage") == stage
    ]
    if not matches:
        raise StoreError("stage-invalid", f"không có stage {stage} cho {order}")
    if len(matches) > 1:
        raise StoreError("schema-invalid", f"stage {stage} của {order} bị trùng")
    return matches[0]


def order_row(data: dict, order: str) -> dict:
    matches = [row for row in data.get("orders", []) if row.get("order") == order]
    if not matches:
        raise StoreError("order-invalid", f"state không có order {order}")
    if len(matches) > 1:
        raise StoreError("schema-invalid", f"order {order} bị trùng trong state")
    return matches[0]


def apply_progress(order: dict, stage: dict | None, next_value, waiting_value) -> None:
    if next_value is not None:
        order["next"] = next_value.strip()
    if waiting_value is not None:
        text = waiting_value.strip()
        order["waiting_on"] = text
        if stage is not None:
            stage["waiting_on"] = text


def clear_progress(order: dict, data: dict) -> None:
    order["next"] = ""
    order["waiting_on"] = ""
    for row in data.get("stages", []):
        if row.get("order") == order.get("order"):
            row["waiting_on"] = ""


def load_state(root: Path) -> dict:
    path = state_path(root)
    if not path.exists():
        raise StoreError("missing-canonical", f"thiếu {path.name} trong artifact_root")
    path = absolute_file(str(path), "factory-state.json", [root])
    data = read_json(path, "factory-state.json", STATE_SCHEMA)
    return validate_state(data)


def validate_state(data: dict) -> dict:
    require(isinstance(data.get("revision"), int) and data["revision"] >= 1,
            "schema-invalid", "state.revision phải là số >= 1")
    for key in ("orders", "stages", "handover", "blocked", "approvals", "changes"):
        require(isinstance(data.get(key), list), "schema-invalid", f"state.{key} phải là mảng")
    require(isinstance(data.get("agent_map"), dict), "schema-invalid", "state.agent_map phải là object")
    validate_approvers(data.get("approvers", {}), required=True)
    if "channels" in data:
        validate_channels(data["channels"])
    require(data.get("direction_status") in DIRECTION_LIVE, "schema-invalid",
            f"state.direction_status lạ: {data.get('direction_status')!r}")
    require_abs_path(data.get("artifact_root"), "path-invalid", "state.artifact_root")
    return data


def atomic_write_text(path: Path, text: str) -> None:
    fd, name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent))
    tmp = Path(name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
        dir_fd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(dir_fd)
        finally:
            os.close(dir_fd)
    except OSError as exc:
        try:
            tmp.unlink()
        except OSError:
            pass
        raise StoreError("io-error", f"không ghi được {path}: {exc}", 1) from exc


def commit_state(root: Path, data: dict, at: str) -> None:
    data["updated_at"] = at
    data["revision"] = int(data["revision"]) + 1
    atomic_write(state_path(root), data)


def order_repo_root(root: Path, data: dict, order: dict, stage: str) -> Path:
    order_path = absolute_file(str(order.get("file", "")), "order-file", [root])
    order_data = read_json(order_path, order_path.name, ORDER_SCHEMA)
    rows = [row for row in order_data.get("repo_map", []) if row.get("stage") == stage]
    if len(rows) != 1:
        raise StoreError("schema-invalid", f"order.repo_map thiếu hàng cho {stage}")
    return absolute_dir(rows[0]["repo_root"], f"repo_root[{stage}]")


def cmd_state_init(args) -> int:
    try:
        root = absolute_dir(args.artifact_root, "artifact-root")
        direction_file = absolute_file(args.direction_file, "direction-file", [root])
        require(
            os.path.realpath(direction_file) == os.path.realpath(direction_path(root)),
            "path-invalid",
            f"direction-file phải là {direction_path(root)}",
        )
        direction = load_direction(root)
        validate_approval_ready(direction)
        if state_path(root).exists():
            raise StoreError("state-exists", f"{state_path(root).name} đã tồn tại; không ghi đè")
        orders = []
        for value in args.order_file:
            path = absolute_file(value, "order-file", [root])
            data = read_json(path, path.name, ORDER_SCHEMA)
            validate_order(data, direction, root)
            require(path.stem == data["order"], "schema-invalid",
                    f"tên file {path.name} không khớp order {data['order']}")
            require(data["order"] not in [item["data"]["order"] for item in orders], "schema-invalid",
                    f"order id trùng: {data['order']}")
            orders.append({"path": path, "data": data})
        require(len(orders) > 0, "order-invalid", "cần ít nhất một --order-file")

        known = {item["data"]["order"]: item["data"] for item in orders}
        for item in orders:
            for dep in item["data"].get("depends_on", []):
                require(dep in known, "schema-invalid",
                        f"depends_on trỏ order không tồn tại: {dep}")
            for old in item["data"].get("supersedes", []):
                require(old in known, "schema-invalid",
                        f"supersedes trỏ order không tồn tại: {old}")
        visiting, done = set(), set()

        def walk(order_id: str) -> None:
            if order_id in done:
                return
            require(order_id not in visiting, "schema-invalid", f"depends_on có chu trình tại {order_id}")
            visiting.add(order_id)
            for dep in known[order_id].get("depends_on", []):
                walk(dep)
            visiting.discard(order_id)
            done.add(order_id)

        for order_id in known:
            walk(order_id)

        at = now_iso()
        rows = []
        stages = []
        for item in orders:
            data = item["data"]
            rows.append({
                "order": data["order"],
                "file": str(item["path"]),
                "status": "queued",
                "owner": "factory-ori",
                "waiting_on": "",
                "next": "",
                "blocked_reason": None,
                "updated_at": at,
            })
            for stage in parse_route(data["route"]):
                approval = STAGE_APPROVAL[stage]
                stages.append({
                    "order": data["order"],
                    "stage": stage,
                    "status": "pending",
                    "owner": DEFAULT_AGENT_MAP[stage],
                    "session": "",
                    "workspace": "",
                    "dispatch_ref": "",
                    "dispatch_mode": "",
                    "session_verified": False,
                    "approval": approval,
                    "approver": direction["approvers"][approval],
                    "waiting_on": "",
                    "updated_at": at,
                })
        state = {
            "schema": STATE_SCHEMA,
            "artifact_root": str(root),
            "direction": os.path.realpath(root / "direction.md"),
            "direction_metadata": os.path.realpath(root / "direction.json"),
            "direction_status": "ordered",
            "agent_map": dict(DEFAULT_AGENT_MAP),
            "approvers": dict(direction["approvers"]),
            "channels": dict(DEFAULT_CHANNELS),
            "revision": 1,
            "updated_at": at,
            "orders": rows,
            "stages": stages,
            "handover": [],
            "blocked": [],
            "approvals": [],
            "changes": [],
        }
        with file_lock(state_path(root)):
            if state_path(root).exists():
                raise StoreError("state-exists", f"{state_path(root).name} đã tồn tại")
            atomic_write(state_path(root), state)
        if args.render:
            render_state(root, state)
    except (StoreError, OSError) as exc:
        return fail(exc)
    print(state_path(root))
    return 0


def cmd_state_handover(args) -> int:
    try:
        root = absolute_dir(args.artifact_root, "artifact-root")
        at = iso_at(args.at, "--at")
        require(isinstance(args.dispatch_ref, str) and DISPATCH_RE.match(args.dispatch_ref),
                "dispatch-invalid", f"dispatch_ref sai format: {args.dispatch_ref}")
        require(args.dispatch_mode in ("cli", "manual"), "schema-invalid",
                "--dispatch-mode phải là cli hoặc manual")
        require(SESSION_RE.match(args.session_id) and args.session_id != "manual",
                "session-unverified", f"session không hợp lệ: {args.session_id}")
        match = DISPATCH_RE.match(args.dispatch_ref)
        order_match = ORDER_RE.match(args.order)
        require(order_match is not None, "order-invalid", f"order lạ: {args.order}")
        require(match.group(1) == order_match.group(1), "dispatch-invalid",
                "dispatch_ref không khớp order token")
        expected_token = {"GĐ1": "gd1", "GĐ2": "gd2", "GĐ3": "gd3", "direct": "direct"}[args.stage]
        require(match.group(2) == expected_token, "dispatch-invalid",
                "dispatch_ref không khớp stage token")
        workspace = absolute_dir(args.workspace, "workspace")
        path = state_path(root)
        with file_lock(path):
            data = load_state(root)
            require(expect_int(args.expect_revision, "--expect-revision") == data["revision"], "revision-mismatch",
                    f"state.revision={data['revision']}, --expect-revision={args.expect_revision}")
            order = order_row(data, args.order)
            stage = stage_row(data, args.order, args.stage)
            require(
                order.get("status") not in ("done", "cancelled"),
                "scope-change-rejected",
                f"order {args.order} đã terminal ({order.get('status')}); mở lại cần order mới",
            )
            require(
                stage.get("status") != "approved",
                "duplicate-trigger",
                f"stage {args.stage} đã approved; mở lại cần order mới và invalidated_approvals",
            )
            require(
                order.get("status") != "blocked",
                "duplicate-trigger",
                f"order {args.order} đang blocked; chạy order-transition trước",
            )
            repo_root = order_repo_root(root, data, order, args.stage)
            require(inside(workspace, [repo_root]), "directory-not-allowed",
                    f"workspace ngoài repo_root {repo_root}")
            used = {row.get("dispatch_ref") for row in data["stages"]}
            used |= {row.get("dispatch_ref") for row in data["handover"]}
            require(args.dispatch_ref not in used, "duplicate-dispatch",
                    f"dispatch_ref đã dùng: {args.dispatch_ref}")
            agent = data["agent_map"].get(args.stage)
            require(isinstance(agent, str) and agent.startswith("factory-"),
                    "agent-not-allowed", f"agent_map thiếu stage {args.stage}")
            require(stage.get("owner") in ("", agent), "agent-not-allowed",
                    f"stage.owner={stage.get('owner')!r} không khớp {agent}")
            stage.update({
                "status": "in-progress",
                "owner": agent,
                "session": args.session_id,
                "workspace": str(workspace),
                "dispatch_ref": args.dispatch_ref,
                "dispatch_mode": args.dispatch_mode,
                "session_verified": True,
                "updated_at": at,
            })
            if order.get("status") in ("draft", "queued"):
                order["status"] = "handed-off"
            apply_progress(order, stage, args.next_value, args.waiting_on)
            order["updated_at"] = at
            data["handover"].append({
                "at": at,
                "order": args.order,
                "stage": args.stage,
                "from": "factory-ori",
                "to": agent,
                "agent": agent,
                "session": args.session_id,
                "directory": str(workspace),
                "dispatch_ref": args.dispatch_ref,
                "dispatch_mode": args.dispatch_mode,
                "verified": True,
                "prompt_file": args.prompt_file or "",
                "result": "ok",
            })
            commit_state(root, data, at)
    except (StoreError, OSError) as exc:
        return fail(exc)
    print(state_path(root))
    return 0


def approval_evidence_row(root: Path, order: str, approval: str, result: str, evidence: list) -> dict:
    path = root / "factory-evidence.json"
    if not path.exists():
        raise StoreError("missing-evidence", f"thiếu {path.name} cho approval {approval}")
    path = absolute_file(str(path), "factory-evidence.json", [root])
    data = read_json(path, "factory-evidence.json", EVIDENCE_SCHEMA)
    require(data.get("order") == order, "state-evidence-mismatch",
            f"evidence.order={data.get('order')!r} không khớp {order}")
    matches = []
    for row in data.get("approvals", []):
        if row.get("approval") != approval or row.get("result") != result:
            continue
        values = [os.path.realpath(item) for item in row.get("evidence", [])]
        if values == evidence:
            matches.append(row)
    if len(matches) != 1:
        raise StoreError("missing-evidence",
                         f"không thấy đúng một hàng evidence cho approval {approval} result {result}")
    return matches[0]


def cmd_state_approve(args) -> int:
    try:
        root = absolute_dir(args.artifact_root, "artifact-root")
        at = iso_at(args.at, "--at")
        require(args.result in ("approved", "rejected"), "schema-invalid",
                f"result lạ: {args.result}")
        require(args.approval in APPROVALS, "approval-invalid", f"approval lạ: {args.approval}")
        expected_approval = STAGE_APPROVAL.get(args.stage)
        require(expected_approval is not None, "stage-invalid", f"stage lạ: {args.stage}")
        require(args.approval == expected_approval, "approval-invalid",
                f"stage {args.stage} dùng approval {expected_approval}, không phải {args.approval}")
        path = state_path(root)
        with file_lock(path):
            data = load_state(root)
            require(expect_int(args.expect_revision, "--expect-revision") == data["revision"], "revision-mismatch",
                    f"state.revision={data['revision']}, --expect-revision={args.expect_revision}")
            order = order_row(data, args.order)
            stage = stage_row(data, args.order, args.stage)
            require(order.get("status") not in ("done", "cancelled"), "scope-change-rejected",
                    f"order {args.order} đã terminal ({order.get('status')})")
            require(stage.get("session_verified") is True, "session-unverified",
                    "stage chưa được verify session; ghi handover trước")
            require(SESSION_RE.match(str(stage.get("session", ""))) and stage.get("session") != "manual",
                    "session-unverified", "stage.session chưa hợp lệ")
            repo_root = order_repo_root(root, data, order, args.stage)
            evidence = [
                str(absolute_file(value, "evidence", [root, repo_root]))
                for value in args.evidence
            ]
            for item in evidence:
                require(inside(Path(item), [root, repo_root]), "missing-evidence",
                        f"evidence ngoài trusted root: {item}")
            row = approval_evidence_row(root, args.order, args.approval, args.result, evidence)
            digest = row.get("payload_digest")
            require(isinstance(digest, str) and digest.startswith("sha256:"),
                    "missing-evidence", "evidence thiếu payload_digest")
            require(row.get("approved_by") == data["approvers"][args.approval], "wrong-owner",
                    f"approved_by={row.get('approved_by')!r} không khớp approvers[{args.approval}]")
            require(row.get("session") == stage.get("session"), "session-unverified",
                    "evidence.session không khớp stage.session")
            assurance = row.get("assurance")
            require(assurance in APPROVAL_ASSURANCE[args.approval], "assurance-invalid",
                    f"assurance {assurance!r} không hợp lệ cho approval {args.approval}")
            evidence_revision = expect_int(row.get("revision", 0), "evidence.revision")
            require(evidence_revision <= data["revision"], "state-evidence-mismatch",
                    "evidence.revision cao hơn state.revision")
            handover_at = latest_handover_at(data, args.order, args.stage)
            if handover_at is not None:
                require(datetime.fromisoformat(at) > handover_at, "stale-evidence",
                        "--at phải muộn hơn Handover.at gần nhất")
            evidence_at_raw = row.get("at")
            require(isinstance(evidence_at_raw, str), "schema-invalid", "evidence.at thiếu")
            try:
                evidence_at = datetime.fromisoformat(evidence_at_raw)
            except ValueError as exc:
                raise StoreError("schema-invalid", "evidence.at không phải ISO8601") from exc
            approval_at = datetime.fromisoformat(at)
            require(approval_at >= evidence_at, "stale-evidence",
                    "--at sớm hơn evidence.at")
            require(approval_at <= now_dt() + timedelta(minutes=5), "stale-evidence",
                    "--at vượt hiện tại quá 5 phút")

            existing = [
                item for item in data["approvals"]
                if item.get("order") == args.order and item.get("stage") == args.stage
            ]
            for item in existing:
                same_identity = (
                    item.get("approval") == args.approval
                    and item.get("result") == args.result
                    and item.get("evidence") == evidence
                    and item.get("payload_digest") == digest
                )
                if same_identity:
                    approval_revision = expect_int(item.get("revision", -1), "approval.revision")
                    if approval_revision in (data["revision"], evidence_revision):
                        return 0
                    raise StoreError(
                        "state-evidence-mismatch",
                        f"hàng approval revision {approval_revision} không tham chiếu evidence "
                        f"revision {evidence_revision} hay state revision {data['revision']}",
                    )
                if item.get("approval") == args.approval and item.get("result") == "approved":
                    raise StoreError("duplicate-approval",
                                     f"approval {args.approval} của {args.order}/{args.stage} đã approved")
            data["approvals"].append({
                "order": args.order,
                "stage": args.stage,
                "approval": args.approval,
                "result": args.result,
                "evidence": evidence,
                "payload_digest": digest,
                "revision": data["revision"],
                "at": at,
            })
            stage["status"] = "approved" if args.result == "approved" else "rejected"
            stage["updated_at"] = at
            # `done` chỉ do `state order-transition` đặt, sau khi soát lại evidence.
            if args.result == "approved":
                if order.get("status") != "done":
                    order["status"] = "waiting-approval"
            else:
                if order.get("status") in ("done", "waiting-approval", "blocked"):
                    order["status"] = "in-progress"
            order["blocked_reason"] = None
            apply_progress(order, stage, args.next_value, args.waiting_on)
            order["updated_at"] = at
            commit_state(root, data, at)
    except (StoreError, OSError) as exc:
        return fail(exc)
    print(state_path(root))
    return 0


def cmd_state_block(args) -> int:
    try:
        root = absolute_dir(args.artifact_root, "artifact-root")
        at = iso_at(args.at, "--at")
        require(args.reason in BLOCKED_REASONS, "schema-invalid", f"reason lạ: {args.reason}")
        path = state_path(root)
        with file_lock(path):
            data = load_state(root)
            require(expect_int(args.expect_revision, "--expect-revision") == data["revision"], "revision-mismatch",
                    f"state.revision={data['revision']}")
            order = order_row(data, args.order)
            stage = stage_row(data, args.order, args.stage)
            require(order.get("status") not in ("done", "cancelled"), "scope-change-rejected",
                    f"order {args.order} đã terminal ({order.get('status')})")
            data["blocked"].append({
                "at": at,
                "order": args.order,
                "stage": args.stage,
                "reason": args.reason,
                "owner": args.owner,
                "next_check": args.next_check,
                "resolved_at": "",
            })
            stage["status"] = "blocked"
            stage["updated_at"] = at
            order["status"] = "blocked"
            order["blocked_reason"] = args.reason
            apply_progress(order, stage, args.next_value, args.waiting_on)
            order["updated_at"] = at
            commit_state(root, data, at)
    except (StoreError, OSError) as exc:
        return fail(exc)
    print(state_path(root))
    return 0


def cmd_state_change(args) -> int:
    try:
        root = absolute_dir(args.artifact_root, "artifact-root")
        at = iso_at(args.at, "--at")
        path = state_path(root)
        with file_lock(path):
            data = load_state(root)
            require(expect_int(args.expect_revision, "--expect-revision") == data["revision"], "revision-mismatch",
                    f"state.revision={data['revision']}")
            order_row(data, args.order)
            data["changes"].append({
                "at": at,
                "order": args.order,
                "scope": args.scope,
                "route_delta": args.route_delta,
                "invalidated_approvals": args.invalidated_approvals,
                "decision_source": args.decision_source,
                "new_order": args.new_order,
                "status": args.status,
            })
            commit_state(root, data, at)
    except (StoreError, OSError) as exc:
        return fail(exc)
    print(state_path(root))
    return 0


def order_done_check(root: Path, data: dict, order: dict) -> None:
    rows = [item for item in data["stages"] if item.get("order") == order["order"]]
    require(bool(rows), "approval-not-ready", "order không có stage")
    for row in rows:
        require(row.get("status") == "approved", "approval-not-ready",
                f"stage {row.get('stage')} chưa approved")
        approved = [
            item for item in data["approvals"]
            if item.get("order") == order["order"] and item.get("stage") == row.get("stage")
            and item.get("result") == "approved"
        ]
        require(len(approved) == 1, "approval-not-ready",
                f"stage {row.get('stage')} thiếu đúng một hàng approval approved")
        approval_row = approved[0]
        evidence = approval_evidence_row(
            root, order["order"], approval_row["approval"], "approved",
            [os.path.realpath(item) for item in approval_row["evidence"]])
        require(evidence.get("payload_digest") == approval_row.get("payload_digest"),
                "state-evidence-mismatch", "digest evidence và state lệch")
        require(evidence.get("approved_by") == data["approvers"][approval_row["approval"]],
                "wrong-owner", "evidence.approved_by lệch approvers")
        require(evidence.get("session") == row.get("session"), "session-unverified",
                "evidence.session lệch stage.session")
        require(evidence.get("assurance") in APPROVAL_ASSURANCE[approval_row["approval"]],
                "assurance-invalid", "assurance evidence không hợp lệ")


def cmd_state_order_transition(args) -> int:
    try:
        root = absolute_dir(args.artifact_root, "artifact-root")
        at = iso_at(args.at, "--at")
        require(args.to in ORDER_STATUSES, "schema-invalid", f"trạng thái lạ: {args.to}")
        path = state_path(root)
        with file_lock(path):
            data = load_state(root)
            require(expect_int(args.expect_revision, "--expect-revision") == data["revision"], "revision-mismatch",
                    f"state.revision={data['revision']}")
            order = order_row(data, args.order)
            current = order.get("status")
            if current in ("done", "cancelled"):
                require(args.to == current, "transition-invalid",
                        f"order đã terminal ({current}); không chuyển {current} → {args.to}")
                return 0
            require(args.to in ORDER_TRANSITIONS.get(current, set()), "transition-invalid",
                    f"không chuyển {current} → {args.to}")
            if args.to == "done":
                order_done_check(root, data, order)
            order["status"] = args.to
            order["updated_at"] = at
            if args.to == "blocked":
                order["blocked_reason"] = order.get("blocked_reason") or "approval-not-ready"
            else:
                order["blocked_reason"] = None
            if args.to in ("done", "cancelled"):
                clear_progress(order, data)
            else:
                apply_progress(order, None, args.next_value, args.waiting_on)
            commit_state(root, data, at)
    except (StoreError, OSError) as exc:
        return fail(exc)
    print(state_path(root))
    return 0


def cmd_state_close_direction(args) -> int:
    try:
        root = absolute_dir(args.artifact_root, "artifact-root")
        at = iso_at(args.at, "--at")
        path = state_path(root)
        with file_lock(path):
            data = load_state(root)
            require(expect_int(args.expect_revision, "--expect-revision") == data["revision"], "revision-mismatch",
                    f"state.revision={data['revision']}")
            if data["direction_status"] == "closed":
                return 0
            open_orders = [
                row["order"] for row in data["orders"]
                if row.get("status") not in ("done", "cancelled")
            ]
            require(not open_orders, "open-orders", f"còn order treo: {open_orders}")
            data["direction_status"] = "closed"
            commit_state(root, data, at)
    except (StoreError, OSError) as exc:
        return fail(exc)
    print(state_path(root))
    return 0


def render_state(root: Path, data: dict | None = None) -> Path:
    data = data or load_state(root)
    lines = [
        "# Factory State — bản tóm tắt",
        "",
        "> Sinh tự động từ `factory-state.json` bằng `factory-store.py state render`.",
        "> Không phải nguồn chuẩn. Không sửa tay. Không script nào parse file này.",
        "",
        f"- revision: {data['revision']}",
        f"- direction_status: {data['direction_status']}",
        f"- updated_at: {data['updated_at']}",
        "",
        "## Orders",
        "",
        "| order | status | owner | file |",
        "|---|---|---|---|",
    ]
    for row in data["orders"]:
        lines.append(f"| {row['order']} | {row['status']} | {row['owner']} | {row['file']} |")
    lines += ["", "## Stages", "", "| order | stage | status | owner | approval |", "|---|---|---|---|---|"]
    for row in data["stages"]:
        lines.append(
            f"| {row['order']} | {row['stage']} | {row['status']} | {row['owner']} | {row['approval']} |"
        )
    lines += ["", "## Approvals", "", "| order | stage | approval | result | payload_digest | revision |",
              "|---|---|---|---|---|---|"]
    for row in data["approvals"]:
        lines.append(
            f"| {row['order']} | {row['stage']} | {row['approval']} | {row['result']} | "
            f"{row['payload_digest']} | {row['revision']} |"
        )
    path = root / "factory-state.md"
    atomic_write_text(path, "\n".join(lines) + "\n")
    return path


def cmd_state_render(args) -> int:
    try:
        root = absolute_dir(args.artifact_root, "artifact-root")
        path = render_state(root)
    except (StoreError, OSError) as exc:
        return fail(exc)
    print(path)
    return 0


def cmd_state_show(args) -> int:
    try:
        root = absolute_dir(args.artifact_root, "artifact-root")
        data = load_state(root)
    except (StoreError, OSError) as exc:
        return fail(exc)
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="factory-store.py", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    direction = sub.add_parser("direction")
    dsub = direction.add_subparsers(dest="direction_command", required=True)
    init = dsub.add_parser("init")
    init.add_argument("--artifact-root", required=True)
    init.add_argument("--name", required=True)
    init.add_argument("--route", required=True)
    init.add_argument("--status", default="awaiting-user")
    init.add_argument("--created-by", default="factory-ori")
    init.add_argument("--task-thread", default="")
    init.add_argument("--approver", action="append")
    init.set_defaults(func=cmd_direction_init)
    approve = dsub.add_parser("approve")
    approve.add_argument("--artifact-root", required=True)
    approve.add_argument("--decision", required=True)
    approve.add_argument("--approved-by", required=True)
    approve.add_argument("--quote", required=True)
    approve.add_argument("--at", required=True)
    approve.add_argument("--channel")
    approve.add_argument("--expected-sha256")
    approve.set_defaults(func=cmd_direction_approve)
    show = dsub.add_parser("show")
    show.add_argument("--artifact-root", required=True)
    show.set_defaults(func=cmd_direction_show)

    order = sub.add_parser("order")
    osub = order.add_subparsers(dest="order_command", required=True)
    ou = osub.add_parser("write")
    ou.add_argument("--artifact-root", required=True)
    ou.add_argument("--input", required=True)
    ou.set_defaults(func=cmd_order_write)
    os_show = osub.add_parser("show")
    os_show.add_argument("--order-file", required=True)
    os_show.set_defaults(func=cmd_order_show)

    state = sub.add_parser("state")
    ssub = state.add_subparsers(dest="state_command", required=True)

    si = ssub.add_parser("init")
    si.add_argument("--artifact-root", required=True)
    si.add_argument("--direction-file", required=True)
    si.add_argument("--order-file", action="append", required=True)
    si.add_argument("--render", action="store_true")
    si.set_defaults(func=cmd_state_init)

    sh = ssub.add_parser("handover")
    sh.add_argument("--artifact-root", required=True)
    sh.add_argument("--order", required=True)
    sh.add_argument("--stage", required=True, choices=list(STAGES))
    sh.add_argument("--session-id", required=True)
    sh.add_argument("--workspace", required=True)
    sh.add_argument("--dispatch-ref", required=True)
    sh.add_argument("--dispatch-mode", required=True)
    sh.add_argument("--prompt-file")
    sh.add_argument("--next", dest="next_value")
    sh.add_argument("--waiting-on")
    sh.add_argument("--at", required=True)
    sh.add_argument("--expect-revision", required=True)
    sh.set_defaults(func=cmd_state_handover)

    sa = ssub.add_parser("approve")
    sa.add_argument("--artifact-root", required=True)
    sa.add_argument("--order", required=True)
    sa.add_argument("--stage", required=True, choices=list(STAGES))
    sa.add_argument("--approval", required=True)
    sa.add_argument("--result", required=True)
    sa.add_argument("--evidence", action="append", required=True)
    sa.add_argument("--next", dest="next_value")
    sa.add_argument("--waiting-on")
    sa.add_argument("--at", required=True)
    sa.add_argument("--expect-revision", required=True)
    sa.set_defaults(func=cmd_state_approve)

    sb = ssub.add_parser("block")
    sb.add_argument("--artifact-root", required=True)
    sb.add_argument("--order", required=True)
    sb.add_argument("--stage", required=True, choices=list(STAGES))
    sb.add_argument("--reason", required=True)
    sb.add_argument("--owner", required=True)
    sb.add_argument("--next-check", required=True)
    sb.add_argument("--next", dest="next_value")
    sb.add_argument("--waiting-on")
    sb.add_argument("--at", required=True)
    sb.add_argument("--expect-revision", required=True)
    sb.set_defaults(func=cmd_state_block)

    sc = ssub.add_parser("change")
    sc.add_argument("--artifact-root", required=True)
    sc.add_argument("--order", required=True)
    sc.add_argument("--scope", required=True)
    sc.add_argument("--route-delta", required=True)
    sc.add_argument("--invalidated-approvals", required=True)
    sc.add_argument("--decision-source", required=True)
    sc.add_argument("--new-order", required=True)
    sc.add_argument("--status", required=True)
    sc.add_argument("--at", required=True)
    sc.add_argument("--expect-revision", required=True)
    sc.set_defaults(func=cmd_state_change)

    st = ssub.add_parser("order-transition")
    st.add_argument("--artifact-root", required=True)
    st.add_argument("--order", required=True)
    st.add_argument("--to", required=True)
    st.add_argument("--next", dest="next_value")
    st.add_argument("--waiting-on")
    st.add_argument("--at", required=True)
    st.add_argument("--expect-revision", required=True)
    st.set_defaults(func=cmd_state_order_transition)

    sl = ssub.add_parser("close-direction")
    sl.add_argument("--artifact-root", required=True)
    sl.add_argument("--at", required=True)
    sl.add_argument("--expect-revision", required=True)
    sl.set_defaults(func=cmd_state_close_direction)

    sr = ssub.add_parser("render")
    sr.add_argument("--artifact-root", required=True)
    sr.set_defaults(func=cmd_state_render)

    ss = ssub.add_parser("show")
    ss.add_argument("--artifact-root", required=True)
    ss.set_defaults(func=cmd_state_show)

    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
