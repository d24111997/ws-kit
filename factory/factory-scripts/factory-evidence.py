#!/usr/bin/env python3
"""factory-evidence — ghi/đọc evidence theo order cho Factory.

Chỉ dùng Python 3 stdlib. Không network. Chỉ ghi `<artifact_root>/factory-evidence.json`.
Canonical `payload_digest`; không nhận provenance từ caller.

    factory-evidence.py init --artifact-root <abs> --order <order-id>
    factory-evidence.py record-gate --artifact-root <abs> --state <abs> \
        --order-file <abs> --expect-revision <n> --gate tech --result approved \
        --evidence <abs> [--evidence <abs> ...] --evidence-kind single|bundle \
        [--bundle-root <abs>] --assurance lifecycle-gates --at <ISO8601>
    factory-evidence.py record-history --artifact-root <abs> --actor factory-jack \
        --event plan-approved --ref <abs> --at <ISO8601>
    factory-evidence.py record-reference --artifact-root <abs> --kind test-run --path <abs> --at <ISO8601>
    factory-evidence.py show --artifact-root <abs>
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

SCHEMA = "factory-evidence/v1"
ORDER_RE = re.compile(r"^order-([0-9]{2})-[a-z0-9-]+$")
SESSION_RE = re.compile(r"^ses_[A-Za-z0-9]+$")
GATES = {"ui", "scenario", "tech", "direct"}
GATE_STAGE = {"ui": "GĐ1", "scenario": "GĐ2", "tech": "GĐ3", "direct": "direct"}
RESULTS = {"approved", "rejected"}
ASSURANCE = {"self-attested", "lifecycle-gates", "evidence-audit", "human-direct"}
GATE_EVIDENCE_KIND = {
    "ui": "single",
    "scenario": "bundle",
    "tech": "bundle",
    "direct": "single",
}
GATE_ASSURANCE = {
    "ui": {"self-attested"},
    "scenario": {"self-attested"},
    "tech": {"lifecycle-gates", "evidence-audit"},
    "direct": {"human-direct"},
}
APPROVAL_SOURCE = {
    "self-attested": "direct-session",
    "lifecycle-gates": "lifecycle-gates",
    "evidence-audit": "evidence-audit",
    "human-direct": "direct-session",
}
VERIFIED_BY = {
    "self-attested": "self-attested",
    "lifecycle-gates": "lifecycle-gates",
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


def load(root: Path) -> dict:
    path = file_path(root)
    if not path.is_file():
        raise ValueError(f"thiếu {path.name}; chạy init trước")
    return json.loads(path.read_text(encoding="utf-8"))


def save(root: Path, data: dict) -> None:
    path = file_path(root)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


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


def parse_frontmatter(text: str) -> dict:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("thiếu frontmatter")
    data = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return data
        if not line.strip() or line.startswith((" ", "\t")):
            continue
        key, sep, value = line.partition(":")
        if not sep:
            raise ValueError(f"frontmatter hỏng: {line}")
        data[key.strip()] = value.strip()
    raise ValueError("frontmatter không đóng")


def parse_inline_map(value: str, label: str) -> dict:
    value = value.strip()
    if not value.startswith("{") or not value.endswith("}"):
        raise ValueError(f"{label} không phải map: {value}")
    result = {}
    body = value[1:-1].strip()
    if not body:
        return result
    for item in body.split(","):
        key, sep, val = item.partition(":")
        if not sep:
            raise ValueError(f"{label} hỏng: {item}")
        key, val = key.strip().strip("'\""), val.strip().strip("'\"")
        if not key or key in result:
            raise ValueError(f"{label} key trùng/rỗng: {key!r}")
        result[key] = val
    return result


def split_row(line: str) -> list:
    body = line.strip().strip("|")
    return [cell.strip().strip("`").strip() for cell in body.split("|")]


def parse_tables(text: str):
    lines = text.splitlines()
    tables = []
    i = 0
    while i < len(lines):
        if lines[i].strip().startswith("|") and i + 1 < len(lines):
            sep = lines[i + 1].strip()
            if re.match(r"^\|?[\s:|-]+\|?$", sep) and "-" in sep:
                headers = split_row(lines[i])
                rows = []
                j = i + 2
                while j < len(lines) and lines[j].strip().startswith("|"):
                    cells = split_row(lines[j])
                    if len(cells) == len(headers):
                        rows.append(dict(zip(headers, cells)))
                    j += 1
                tables.append((headers, rows))
                i = j
                continue
        i += 1
    return tables


def find_rows(text: str, required):
    for headers, rows in parse_tables(text):
        if required <= set(headers):
            return headers, rows
    raise ValueError(f"thiếu bảng có cột {sorted(required)}")


def split_sections(text: str) -> dict:
    sections = {}
    current = None
    for line in text.splitlines():
        match = re.match(r"^##\s+(.+?)\s*$", line)
        if match:
            current = match.group(1).strip()
            if current in sections:
                raise ValueError(f"section H2 bị trùng: {current}")
            sections[current] = []
        elif current is not None:
            sections[current].append(line)
    return sections


def section_rows(text: str, title: str, required):
    sections = split_sections(text)
    if title not in sections:
        raise ValueError(f"state thiếu section '## {title}'")
    tables = parse_tables("\n".join(sections[title]))
    found = [(h, r) for h, r in tables if required <= set(h)]
    if len(found) != 1:
        raise ValueError(f"{title}: cần đúng một bảng có cột {sorted(required)}")
    return found[0][1]


def state_values(state_text: str, order: str, stage: str):
    fm = parse_frontmatter(state_text)
    try:
        revision = int(fm["revision"])
    except (KeyError, ValueError) as exc:
        raise ValueError("state.revision thiếu hoặc không phải số") from exc
    gates = parse_inline_map(fm.get("gates", ""), "state.gates")
    rows = section_rows(state_text, "Stages", {"order", "stage", "session"})
    matches = [r for r in rows if r.get("order") == order and r.get("stage") == stage]
    if len(matches) != 1:
        raise ValueError(f"Stages: cần đúng một hàng {order}/{stage}")
    session = matches[0].get("session", "").strip()
    return revision, gates, session, fm.get("artifact_root", "").strip()


def latest_handover(state_text: str, order: str, stage: str):
    try:
        rows = section_rows(state_text, "Handover", {"at", "order", "stage"})
    except ValueError:
        return None
    values = []
    for row in rows:
        if row.get("order") == order and row.get("stage") == stage:
            try:
                values.append(datetime.fromisoformat(row["at"]))
            except (KeyError, ValueError):
                raise ValueError(f"Handover.at không hợp lệ: {row}")
    return max(values) if values else None


def repo_root_of(order_text: str, stage: str) -> Path:
    sections = {}
    current = None
    for line in order_text.splitlines():
        match = re.match(r"^##\s+(.+?)\s*$", line)
        if match:
            current = match.group(1)
            sections[current] = []
        elif current is not None:
            sections[current].append(line)
    titles = [t for t in sections if t.startswith("7. Repo")]
    if len(titles) != 1:
        raise ValueError("order thiếu section '7. Repo'")
    tables = parse_tables("\n".join(sections[titles[0]]))
    found = [(h, r) for h, r in tables if {"Stage", "Repo root"} <= set(h)]
    if len(found) != 1:
        raise ValueError("order §7 thiếu bảng Stage/Repo root")
    _, rows = found[0]
    matches = [r for r in rows if r.get("Stage", "").strip() == stage]
    if len(matches) != 1:
        raise ValueError(f"order §7 thiếu hàng cho stage {stage}")
    value = matches[0].get("Repo root", "").strip()
    if not value:
        raise ValueError(f"order §7 thiếu Repo root cho stage {stage}")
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
        path = file_path(root)
        if path.exists():
            raise ValueError(f"{path.name} đã tồn tại; không ghi đè")
        save(root, {
            "schema": SCHEMA,
            "order": args.order,
            "revision": 1,
            "gates": [],
            "history": [],
            "references": [],
        })
    except (ValueError, OSError) as exc:
        return fail(str(exc))
    print(file_path(root))
    return 0


def cmd_record_gate(args) -> int:
    try:
        root = absolute_dir(args.artifact_root, "artifact-root")
        if args.gate not in GATES:
            raise ValueError(f"gate phải là {sorted(GATES)}")
        if args.result not in RESULTS:
            raise ValueError(f"result phải là {sorted(RESULTS)}")
        if args.assurance not in ASSURANCE:
            raise ValueError(f"assurance phải là {sorted(ASSURANCE)}")
        if args.assurance not in GATE_ASSURANCE[args.gate]:
            raise ValueError(
                f"assurance cho gate {args.gate} phải là "
                f"{sorted(GATE_ASSURANCE[args.gate])}"
            )
        if args.evidence_kind not in ("single", "bundle"):
            raise ValueError("--evidence-kind phải là single hoặc bundle")
        if args.evidence_kind != GATE_EVIDENCE_KIND[args.gate]:
            raise ValueError(
                f"gate {args.gate} yêu cầu evidence-kind "
                f"{GATE_EVIDENCE_KIND[args.gate]}"
            )
        state_path = regular_file(args.state, "state", [root])
        order_path = regular_file(args.order_file, "order-file", [root])
        state_text = state_path.read_text(encoding="utf-8")
        order_text = order_path.read_text(encoding="utf-8")
        order_id = parse_frontmatter(order_text).get("order", "").strip()
        if not ORDER_RE.match(order_id):
            raise ValueError(f"order frontmatter không hợp lệ: {order_id!r}")
        revision, gates, session, state_root = state_values(
            state_text, order_id, GATE_STAGE[args.gate]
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
        owner = gates.get(args.gate, "").strip()
        if not owner:
            raise ValueError(f"wrong-owner: state.gates thiếu '{args.gate}'")
        if not SESSION_RE.match(session) or session == "manual":
            raise ValueError(f"session-unverified: Stages.session không hợp lệ: {session}")
        when = parse_at(args.at)
        if when > now() + timedelta(minutes=5):
            raise ValueError("--at vượt hiện tại quá 5 phút")
        handover = latest_handover(state_text, order_id, GATE_STAGE[args.gate])
        if handover is not None and when < handover:
            raise ValueError("--at sớm hơn Handover.at gần nhất")
        repo_root = repo_root_of(order_text, GATE_STAGE[args.gate])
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
        data["gates"].append({
            "gate": args.gate,
            "result": args.result,
            "evidence": [str(p) for p in evidence],
            "evidence_kind": args.evidence_kind,
            "payload_digest": payload_digest,
            "assurance": args.assurance,
            "approved_by": owner,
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

    gate = sub.add_parser("record-gate")
    gate.add_argument("--artifact-root", required=True)
    gate.add_argument("--state", required=True)
    gate.add_argument("--order-file", required=True)
    gate.add_argument("--expect-revision", required=True)
    gate.add_argument("--gate", required=True)
    gate.add_argument("--result", required=True)
    gate.add_argument("--evidence", action="append", required=True)
    gate.add_argument("--evidence-kind", required=True)
    gate.add_argument("--bundle-root")
    gate.add_argument("--assurance", required=True)
    gate.add_argument("--at", required=True)
    gate.set_defaults(func=cmd_record_gate)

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
