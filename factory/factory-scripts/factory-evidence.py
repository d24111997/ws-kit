#!/usr/bin/env python3
"""factory-evidence — ghi/đọc evidence theo order cho Factory.

Chỉ dùng Python 3 stdlib. Không network. Chỉ ghi `<artifact_root>/factory-evidence.json`.
Canonical `payload_digest`; không nhận provenance từ caller.

    factory-evidence.py init --artifact-root <abs> --order <order-id>
    factory-evidence.py record-approval --artifact-root <abs> --state <abs> \
        --order-file <abs> --expect-revision <n> --approval tech --result approved \
        --evidence <abs> [--evidence <abs> ...] --evidence-kind single|bundle \
        [--bundle-root <abs>] --assurance lifecycle-approvals --at <ISO8601>
    factory-evidence.py record-history --artifact-root <abs> --actor factory-jack \
        --event plan-approved --ref <abs> --at <ISO8601>
    factory-evidence.py record-reference --artifact-root <abs> --kind test-run --path <abs> --at <ISO8601>
    factory-evidence.py show --artifact-root <abs>
"""

from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import re
import stat
import sys
import tempfile
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path

SCHEMA = "factory-evidence/v2"
STATE_SCHEMA = "factory-state/v3"
ORDER_SCHEMA = "factory-order/v1"
ORDER_RE = re.compile(r"^order-([0-9]{2})-[a-z0-9-]+$")
SESSION_RE = re.compile(r"^ses_[A-Za-z0-9]+$")
APPROVALS = {"ui", "scenario", "tech", "direct"}
APPROVAL_STAGE = {"ui": "GĐ1", "scenario": "GĐ2", "tech": "GĐ3", "direct": "direct"}
RESULTS = {"approved", "rejected"}
ASSURANCE = {"self-attested", "lifecycle-approvals", "evidence-audit", "human-direct"}
APPROVAL_EVIDENCE_KIND = {
    "ui": "single",
    "scenario": "bundle",
    "tech": "bundle",
    "direct": "single",
}
APPROVAL_ASSURANCE = {
    "ui": {"self-attested"},
    "scenario": {"self-attested"},
    "tech": {"lifecycle-approvals", "evidence-audit"},
    "direct": {"human-direct"},
}
APPROVAL_SOURCE = {
    "self-attested": "direct-session",
    "lifecycle-approvals": "lifecycle-approvals",
    "evidence-audit": "evidence-audit",
    "human-direct": "direct-session",
}
VERIFIED_BY = {
    "self-attested": "self-attested",
    "lifecycle-approvals": "lifecycle-approvals",
    "evidence-audit": "evidence-audit",
    "human-direct": "human-direct",
}
APPROVAL_HEADING = "## Trạng thái duyệt"
FRONTMATTER_SKIP = {"approved_by", "approved_at", "approval_source", "session"}


def fail(message: str) -> int:
    print(f"[factory-evidence] {message}", file=sys.stderr)
    return 1


def now() -> datetime:
    return datetime.now().astimezone()


def file_path(root: Path) -> Path:
    return root / "factory-evidence.json"


def store_file(root: Path) -> Path:
    path = file_path(root)
    try:
        info = path.lstat()
    except OSError as exc:
        raise ValueError(f"thiếu {path.name}; chạy init trước") from exc
    if stat.S_ISLNK(info.st_mode):
        raise ValueError(f"{path.name} không được là symlink: {path}")
    if not stat.S_ISREG(info.st_mode):
        raise ValueError(f"{path.name} phải là regular file: {path}")
    resolved = Path(os.path.realpath(path))
    if not inside(resolved, [root]):
        raise ValueError(f"{path.name} nằm ngoài artifact_root: {resolved}")
    return resolved


@contextmanager
def store_lock(root: Path):
    """Lock tư vấn quanh một lần đọc-sửa-ghi trên factory-evidence.json."""
    lock = file_path(root).with_name(file_path(root).name + ".lock")
    fd = os.open(lock, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode):
            raise ValueError(f"lock không phải regular file: {lock}")
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        try:
            fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)


def load(root: Path) -> dict:
    path = store_file(root)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"không đọc được {path.name}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"{path.name} phải là JSON object")
    if data.get("schema") != SCHEMA:
        raise ValueError(f"{path.name} sai schema: {data.get('schema')!r}, cần {SCHEMA}")
    return data


def save(root: Path, data: dict) -> None:
    path = file_path(root)
    payload = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    fd, name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=str(root))
    tmp = Path(name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
        dir_fd = os.open(root, os.O_RDONLY)
        try:
            os.fsync(dir_fd)
        finally:
            os.close(dir_fd)
    except OSError:
        try:
            tmp.unlink()
        except OSError:
            pass
        raise


def absolute_dir(value: str, label: str) -> Path:
    path = Path(value)
    if not path.is_absolute():
        raise ValueError(f"{label} phải là đường dẫn tuyệt đối: {value}")
    try:
        info = path.lstat()
    except OSError as exc:
        raise ValueError(f"không lstat được {label}: {exc}") from exc
    if stat.S_ISLNK(info.st_mode):
        raise ValueError(f"{label} không được là symlink: {path}")
    if not stat.S_ISDIR(info.st_mode):
        raise ValueError(f"{label} phải là directory: {path}")
    return Path(os.path.realpath(path))


def inside(path: Path, roots) -> bool:
    resolved = Path(os.path.realpath(path))
    return any(resolved == root or root in resolved.parents for root in roots)


def regular_file(value: str, label: str, roots=None) -> Path:
    path = Path(value)
    if not path.is_absolute():
        raise ValueError(f"{label} phải là đường dẫn tuyệt đối: {value}")
    try:
        info = path.lstat()
    except OSError as exc:
        raise ValueError(f"không lstat được {label}: {exc}") from exc
    if stat.S_ISLNK(info.st_mode):
        raise ValueError(f"{label} không được là symlink: {path}")
    if not stat.S_ISREG(info.st_mode):
        raise ValueError(f"{label} phải là regular file: {path}")
    resolved = Path(os.path.realpath(path))
    if roots is not None and not inside(resolved, roots):
        raise ValueError(f"{label} nằm ngoài trusted root: {resolved}")
    return resolved


def load_doc(path: Path, label: str, schema: str) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"{label} không phải JSON hợp lệ: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"{label} phải là JSON object")
    if data.get("schema") != schema:
        raise ValueError(f"{label} sai schema: {data.get('schema')!r}, cần {schema}")
    return data


def state_values(state: dict, order: str, stage: str):
    try:
        revision = int(state["revision"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("state.revision thiếu hoặc không phải số") from exc
    approvers = state.get("approvers")
    if not isinstance(approvers, dict):
        raise ValueError("state.approvers thiếu hoặc sai kiểu")
    rows = [
        row for row in state.get("stages", [])
        if isinstance(row, dict) and row.get("order") == order and row.get("stage") == stage
    ]
    if len(rows) != 1:
        raise ValueError(f"Stages: cần đúng một hàng {order}/{stage}")
    session = str(rows[0].get("session", "")).strip()
    return revision, approvers, session, str(state.get("artifact_root", "")).strip()


def latest_handover(state: dict, order: str, stage: str):
    values = []
    for row in state.get("handover", []):
        if not isinstance(row, dict) or row.get("order") != order or row.get("stage") != stage:
            continue
        try:
            values.append(datetime.fromisoformat(row["at"]))
        except (KeyError, ValueError) as exc:
            raise ValueError(f"Handover.at không hợp lệ: {row}") from exc
    return max(values) if values else None


def repo_root_of(order: dict, stage: str) -> Path:
    rows = [
        row for row in order.get("repo_map", [])
        if isinstance(row, dict) and row.get("stage") == stage
    ]
    if len(rows) != 1:
        raise ValueError(f"order.repo_map thiếu đúng một hàng cho stage {stage}")
    value = str(rows[0].get("repo_root", "")).strip()
    if not value:
        raise ValueError(f"order.repo_map thiếu repo_root cho stage {stage}")
    return absolute_dir(value, "Repo root")


def normalize_text(raw: bytes) -> str:
    try:
        text = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise ValueError(f"evidence không phải UTF-8: {exc}") from exc
    if "\x00" in text:
        raise ValueError("evidence chứa NUL")
    return text.replace("\r\n", "\n").replace("\r", "\n")


def h2_lines(lines):
    result = []
    in_fence = False
    for index, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence and stripped.startswith("## "):
            result.append((index, stripped))
    return result


def strip_approval(text: str, required: bool) -> str:
    lines = text.splitlines(keepends=True)
    headings = h2_lines(lines)
    matches = [idx for idx, title in headings if title == APPROVAL_HEADING]
    if not matches:
        if required:
            raise ValueError(f"evidence thiếu heading '{APPROVAL_HEADING}'")
        return text
    if len(matches) > 1:
        raise ValueError(f"evidence có nhiều heading '{APPROVAL_HEADING}'")
    if headings and headings[-1][1] != APPROVAL_HEADING:
        raise ValueError(f"'{APPROVAL_HEADING}' phải là H2 cuối")
    return "".join(lines[: matches[0]])


def strip_frontmatter_keys(text: str) -> str:
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        return text
    close = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            close = index
            break
    if close is None:
        return text
    kept = ["---\n"]
    for line in lines[1:close]:
        key = line.partition(":")[0].strip()
        if key not in FRONTMATTER_SKIP:
            kept.append(line if line.endswith("\n") else line + "\n")
    kept.append("---\n")
    return "".join(kept) + "".join(lines[close + 1:])


def sha256_text(text: str) -> str:
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def single_payload(path: Path) -> str:
    text = normalize_text(path.read_bytes())
    return sha256_text(strip_approval(text, required=True))


def bundle_payload(root: Path, files) -> str:
    entries = []
    for path in files:
        rel = os.path.relpath(path, root).replace(os.sep, "/")
        if rel.startswith(".."):
            raise ValueError(f"file ngoài bundle-root: {path}")
        text = normalize_text(path.read_bytes())
        text = strip_frontmatter_keys(text)
        text = strip_approval(text, required=False)
        entries.append((rel, hashlib.sha256(text.encode("utf-8")).hexdigest()))
    entries.sort(key=lambda item: item[0].encode("utf-8"))
    joined = "".join(f"{rel}:{digest}\n" for rel, digest in entries)
    return "sha256:" + hashlib.sha256(joined.encode("utf-8")).hexdigest()


def parse_at(value: str) -> datetime:
    try:
        when = datetime.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"--at không phải ISO8601: {value}") from exc
    if when.tzinfo is None:
        raise ValueError("--at phải có timezone")
    return when


def cmd_init(args) -> int:
    try:
        root = absolute_dir(args.artifact_root, "artifact-root")
        if not ORDER_RE.match(args.order):
            raise ValueError(f"order không hợp lệ: {args.order}")
        with store_lock(root):
            path = file_path(root)
            if path.exists():
                raise ValueError(f"{path.name} đã tồn tại; không ghi đè")
            save(root, {
                "schema": SCHEMA,
                "order": args.order,
                "revision": 1,
                "approvals": [],
                "history": [],
                "references": [],
            })
    except (ValueError, OSError) as exc:
        return fail(str(exc))
    print(file_path(root))
    return 0


def cmd_record_approval(args) -> int:
    try:
        root = absolute_dir(args.artifact_root, "artifact-root")
        with store_lock(root):
            if args.approval not in APPROVALS:
                raise ValueError(f"approval phải là {sorted(APPROVALS)}")
            if args.result not in RESULTS:
                raise ValueError(f"result phải là {sorted(RESULTS)}")
            if args.assurance not in ASSURANCE:
                raise ValueError(f"assurance phải là {sorted(ASSURANCE)}")
            if args.assurance not in APPROVAL_ASSURANCE[args.approval]:
                raise ValueError(
                    f"assurance cho approval {args.approval} phải là "
                    f"{sorted(APPROVAL_ASSURANCE[args.approval])}"
                )
            if args.evidence_kind not in ("single", "bundle"):
                raise ValueError("--evidence-kind phải là single hoặc bundle")
            if args.evidence_kind != APPROVAL_EVIDENCE_KIND[args.approval]:
                raise ValueError(
                    f"approval {args.approval} yêu cầu evidence-kind "
                    f"{APPROVAL_EVIDENCE_KIND[args.approval]}"
                )
            state_path = regular_file(args.state, "state", [root])
            order_path = regular_file(args.order_file, "order-file", [root])
            state = load_doc(state_path, "state", STATE_SCHEMA)
            order = load_doc(order_path, "order-file", ORDER_SCHEMA)
            order_id = str(order.get("order", "")).strip()
            if not ORDER_RE.match(order_id):
                raise ValueError(f"order JSON không hợp lệ: {order_id!r}")
            revision, approvals, session, state_root = state_values(
                state, order_id, APPROVAL_STAGE[args.approval]
            )
            if not state_root:
                raise ValueError("state thiếu artifact_root")
            if not Path(state_root).is_absolute():
                raise ValueError("state.artifact_root phải là đường dẫn tuyệt đối")
            if Path(os.path.realpath(state_root)) != root:
                raise ValueError("artifact-root không khớp artifact_root trong state")
            if int(args.expect_revision) != revision:
                raise ValueError(
                    f"state-evidence-mismatch: state.revision={revision}, "
                    f"--expect-revision={args.expect_revision}"
                )
            data = load(root)
            if data.get("order") != order_id:
                raise ValueError(
                    f"state-evidence-mismatch: evidence.order={data.get('order')}, order={order_id}"
                )
            evidence_revision = int(data.get("revision", 1))
            if evidence_revision > revision:
                raise ValueError(
                    f"state-evidence-mismatch: evidence.revision={evidence_revision}, "
                    f"state.revision={revision}"
                )
            approver = approvals.get(args.approval, "").strip()
            if not approver:
                raise ValueError(f"wrong-owner: state.approvers thiếu '{args.approval}'")
            if not SESSION_RE.match(session) or session == "manual":
                raise ValueError(f"session-unverified: stage.session không hợp lệ: {session}")
            when = parse_at(args.at)
            if when > now() + timedelta(minutes=5):
                raise ValueError("--at vượt hiện tại quá 5 phút")
            handover = latest_handover(state, order_id, APPROVAL_STAGE[args.approval])
            if handover is not None and when < handover:
                raise ValueError("--at sớm hơn Handover.at gần nhất")
            repo_root = repo_root_of(order, APPROVAL_STAGE[args.approval])
            roots = [root, repo_root]
            bundle_root = None
            if args.evidence_kind == "single":
                if len(args.evidence) != 1:
                    raise ValueError("single cần đúng một --evidence")
                evidence = [regular_file(args.evidence[0], "evidence", roots)]
                payload_digest = single_payload(evidence[0])
            else:
                if not args.bundle_root:
                    raise ValueError("bundle cần --bundle-root")
                bundle_root = absolute_dir(args.bundle_root, "bundle-root")
                if not inside(bundle_root, roots):
                    raise ValueError("bundle-root nằm ngoài trusted root")
                files = []
                for value in args.evidence:
                    path = Path(value)
                    if path.is_dir() and not path.is_symlink():
                        files.extend(sorted(path.rglob("*.md")))
                    else:
                        files.append(regular_file(value, "evidence", roots))
                if not files:
                    raise ValueError("bundle không có file evidence")
                checked = []
                for file in files:
                    resolved = regular_file(str(file), "evidence", roots)
                    if not inside(resolved, [bundle_root]):
                        raise ValueError(f"evidence ngoài bundle-root: {resolved}")
                    checked.append(resolved)
                payload_digest = bundle_payload(bundle_root, checked)
                evidence = checked
            evidence_list = [str(p) for p in evidence]
            same_identity = [
                row for row in data.get("approvals", [])
                if row.get("approval") == args.approval
                and row.get("result") == args.result
                and row.get("evidence") == evidence_list
            ]
            for row in same_identity:
                if (
                    row.get("payload_digest") == payload_digest
                    and row.get("assurance") == args.assurance
                    and row.get("session") == session
                ):
                    return 0
                raise ValueError(
                    "duplicate-approval: evidence đã ghi cho approval này với nội dung khác"
                )
            data["approvals"].append({
                "approval": args.approval,
                "result": args.result,
                "evidence": evidence_list,
                "evidence_kind": args.evidence_kind,
                "payload_digest": payload_digest,
                "assurance": args.assurance,
                "approved_by": approver,
                "approval_source": APPROVAL_SOURCE[args.assurance],
                "verified_by": VERIFIED_BY[args.assurance],
                "session": session,
                "revision": revision,
                "at": when.isoformat(),
            })
            data["revision"] = revision
            save(root, data)
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        return fail(str(exc))
    return 0


def cmd_record_history(args) -> int:
    try:
        root = absolute_dir(args.artifact_root, "artifact-root")
        with store_lock(root):
            data = load(root)
            ref = regular_file(args.ref, "ref", [root])
            if not args.actor.strip() or not args.event.strip():
                raise ValueError("actor và event không được rỗng")
            when = parse_at(args.at) if args.at else now()
            data["history"].append({
                "at": when.isoformat(),
                "actor": args.actor.strip(),
                "event": args.event.strip(),
                "ref": str(ref),
            })
            save(root, data)
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        return fail(str(exc))
    return 0


def cmd_record_reference(args) -> int:
    try:
        root = absolute_dir(args.artifact_root, "artifact-root")
        with store_lock(root):
            data = load(root)
            path = regular_file(args.path, "path", [root])
            if not args.kind.strip():
                raise ValueError("kind không được rỗng")
            when = parse_at(args.at) if args.at else now()
            data["references"].append({
                "kind": args.kind.strip(),
                "path": str(path),
                "at": when.isoformat(),
            })
            save(root, data)
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        return fail(str(exc))
    return 0


def cmd_show(args) -> int:
    try:
        data = load(absolute_dir(args.artifact_root, "artifact-root"))
    except (ValueError, json.JSONDecodeError) as exc:
        return fail(str(exc))
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="factory-evidence.py", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init")
    init.add_argument("--artifact-root", required=True)
    init.add_argument("--order", required=True)
    init.set_defaults(func=cmd_init)

    approval = sub.add_parser("record-approval")
    approval.add_argument("--artifact-root", required=True)
    approval.add_argument("--state", required=True)
    approval.add_argument("--order-file", required=True)
    approval.add_argument("--expect-revision", required=True)
    approval.add_argument("--approval", required=True)
    approval.add_argument("--result", required=True)
    approval.add_argument("--evidence", action="append", required=True)
    approval.add_argument("--evidence-kind", required=True)
    approval.add_argument("--bundle-root")
    approval.add_argument("--assurance", required=True)
    approval.add_argument("--at", required=True)
    approval.set_defaults(func=cmd_record_approval)

    history = sub.add_parser("record-history")
    history.add_argument("--artifact-root", required=True)
    history.add_argument("--actor", required=True)
    history.add_argument("--event", required=True)
    history.add_argument("--ref", required=True)
    history.add_argument("--at")
    history.set_defaults(func=cmd_record_history)

    reference = sub.add_parser("record-reference")
    reference.add_argument("--artifact-root", required=True)
    reference.add_argument("--kind", required=True)
    reference.add_argument("--path", required=True)
    reference.add_argument("--at")
    reference.set_defaults(func=cmd_record_reference)

    show = sub.add_parser("show")
    show.add_argument("--artifact-root", required=True)
    show.set_defaults(func=cmd_show)
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
