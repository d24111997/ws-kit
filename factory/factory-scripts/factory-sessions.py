#!/usr/bin/env python3
"""factory-sessions — ghi/đọc session resume của subagent Factory.

Chỉ dùng Python 3 stdlib. Không network. Chỉ ghi `<artifact_root>/factory-sessions.json`.
Chỉ `factory-jack` dùng script này.

    factory-sessions.py init --artifact-root <abs> --order <order-id>
    factory-sessions.py record --artifact-root <abs> --agent factory-developer \
        --session-id ses_x --status active --round 1
    factory-sessions.py show --artifact-root <abs>
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

SCHEMA = "factory-sessions/v1"
ORDER_RE = re.compile(r"^order-([0-9]{2})-[a-z0-9-]+$")
SESSION_RE = re.compile(r"^ses_[A-Za-z0-9]+$")
STATUSES = {"pending", "active", "done", "fix-required"}
SUBAGENTS = {
    "factory-developer",
    "factory-planner",
    "factory-impl-reviewer",
    "factory-test-engineer",
    "factory-code-reviewer",
    "factory-security-auditor",
}


def fail(message: str) -> int:
    print(f"[factory-sessions] {message}", file=sys.stderr)
    return 1


def file_path(root: Path) -> Path:
    return root / "factory-sessions.json"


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


def cmd_init(args) -> int:
    root = Path(args.artifact_root)
    if not root.is_absolute() or not root.is_dir():
        return fail("artifact-root phải là directory tuyệt đối đã tồn tại")
    if not ORDER_RE.match(args.order):
        return fail(f"order không hợp lệ: {args.order}")
    path = file_path(root)
    if path.exists():
        return fail(f"{path.name} đã tồn tại; không ghi đè")
    save(root, {"schema": SCHEMA, "order": args.order, "subagents": {}})
    print(path)
    return 0


def cmd_record(args) -> int:
    try:
        root = Path(args.artifact_root)
        data = load(root)
        agent = args.agent.strip()
        if agent not in SUBAGENTS:
            raise ValueError(f"agent phải là subagent Factory: {agent}")
        if not SESSION_RE.match(args.session_id):
            raise ValueError(f"session_id không khớp ^ses_[A-Za-z0-9]+$: {args.session_id}")
        if args.status not in STATUSES:
            raise ValueError(f"status phải là {sorted(STATUSES)}")
        round_no = int(args.round)
        if round_no < 0:
            raise ValueError("round không được âm")
        data["subagents"][agent] = {
            "session_id": args.session_id,
            "status": args.status,
            "round": round_no,
            "last_result": args.last_result,
            "notes": args.notes or "",
        }
        save(root, data)
    except (ValueError, TypeError, OSError) as exc:
        return fail(str(exc))
    return 0


def cmd_show(args) -> int:
    try:
        data = load(Path(args.artifact_root))
    except (ValueError, json.JSONDecodeError) as exc:
        return fail(str(exc))
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="factory-sessions.py", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init")
    init.add_argument("--artifact-root", required=True)
    init.add_argument("--order", required=True)
    init.set_defaults(func=cmd_init)

    record = sub.add_parser("record")
    record.add_argument("--artifact-root", required=True)
    record.add_argument("--agent", required=True)
    record.add_argument("--session-id", required=True)
    record.add_argument("--status", required=True)
    record.add_argument("--round", required=True)
    record.add_argument("--last-result")
    record.add_argument("--notes")
    record.set_defaults(func=cmd_record)

    show = sub.add_parser("show")
    show.add_argument("--artifact-root", required=True)
    show.set_defaults(func=cmd_show)
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
