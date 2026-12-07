#!/usr/bin/env python3
"""Adapter OpenCode cho skill factory-handoff — chỉ dùng khi harness là OpenCode.

Chỉ dùng Python 3 stdlib. Gọi đúng hai lệnh OpenCode, foreground, không background.

    factory-opencode-dispatch.py --workspace <abs> --agent <id> --title <title> \
        --handoff <abs path> [--dry-run]

Kết quả in ra stdout: một dòng JSON.
    0  {"status":"session-verified", session, agent, workspace, title}
    1  {"status":"session-unverified"|"dispatch-ambiguous", ...}
    4  {"status":"dispatch-failed", ...}

`inspect` đúng một lần: chỉ `opencode api get /api/session/<id>`, không messages/tools.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import stat
import subprocess
import sys
from pathlib import Path

SESSION_RE = re.compile(r"^ses_[A-Za-z0-9]+$")
MAX_BYTES = 2 * 1024
MAX_LOG = 2000


def emit(payload: dict, code: int) -> None:
    print(json.dumps(payload, ensure_ascii=False))
    raise SystemExit(code)


def bounded(text: str) -> str:
    text = (text or "").strip()
    return text if len(text) <= MAX_LOG else text[:MAX_LOG] + "…[cắt]"


def parse_session_ids(stdout: str) -> list[str]:
    """Gom sessionID distinct, nonempty từ NDJSON; bỏ qua dòng không phải JSON."""
    seen: list[str] = []
    for line in stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        stack = [event]
        while stack:
            node = stack.pop()
            if isinstance(node, dict):
                for key, value in node.items():
                    if key in ("sessionID", "session_id") and isinstance(value, str):
                        value = value.strip()
                        if value and value not in seen:
                            seen.append(value)
                    elif isinstance(value, (dict, list)):
                        stack.append(value)
            elif isinstance(node, list):
                stack.extend(node)
    return seen


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="factory-opencode-dispatch.py", description=__doc__)
    parser.add_argument("--workspace", required=True)
    parser.add_argument("--agent", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--handoff", required=True)
    parser.add_argument("--dry-run", action="store_true", help="in lệnh sẽ chạy, không mở phiên")
    args = parser.parse_args(argv)

    workspace = Path(args.workspace)
    if not workspace.is_absolute():
        emit({"status": "dispatch-failed", "reason": "workspace phải là đường dẫn tuyệt đối"}, 4)
    if not workspace.is_dir():
        emit({"status": "dispatch-failed", "reason": f"workspace không phải directory: {workspace}"}, 4)
    workspace = Path(os.path.realpath(workspace))

    handoff = Path(args.handoff)
    if not handoff.is_absolute():
        emit({"status": "dispatch-failed", "reason": "handoff phải là đường dẫn tuyệt đối"}, 4)
    try:
        info = handoff.lstat()
    except OSError as exc:
        emit({"status": "dispatch-failed", "reason": f"không đọc được handoff: {exc}"}, 4)
    if not stat.S_ISREG(info.st_mode):
        emit({"status": "dispatch-failed", "reason": "handoff phải là regular file, không symlink"}, 4)
    if info.st_size > MAX_BYTES:
        emit({"status": "dispatch-failed", "reason": f"handoff {info.st_size} byte > {MAX_BYTES} byte"}, 4)
    if not args.agent.strip() or not args.title.strip():
        emit({"status": "blocked", "reason": "agent-not-allowed", "detail": "agent/title rỗng"}, 4)

    prompt = handoff.read_text(encoding="utf-8")
    cmd = [
        "opencode", "run",
        "--agent", args.agent,
        "--title", args.title,
        "--format", "json",
        prompt,
    ]

    if args.dry_run:
        emit({
            "status": "dry-run",
            "command": ["opencode", "run", "--agent", args.agent, "--title", args.title,
                        "--format", "json", f"@<{handoff}>"],
            "workspace": str(workspace),
        }, 0)

    try:
        run = subprocess.run(cmd, cwd=workspace, capture_output=True, text=True, check=False)
    except OSError as exc:
        emit({"status": "dispatch-failed", "reason": f"không chạy được opencode: {exc}"}, 4)

    ids = parse_session_ids(run.stdout)
    if len(ids) > 1:
        emit({"status": "dispatch-ambiguous", "sessions": ids,
              "reason": "NDJSON trả nhiều sessionID; không chọn hộ"}, 1)
    if len(ids) == 0:
        emit({"status": "dispatch-failed" if run.returncode != 0 else "session-unverified",
              "reason": "không có sessionID exact trong NDJSON",
              "exit": run.returncode, "stderr": bounded(run.stderr)}, 4)

    session = ids[0]
    if not SESSION_RE.match(session):
        emit({"status": "session-unverified", "reason": "sessionID ngoài pattern ^ses_[A-Za-z0-9]+$"}, 1)

    lookup = subprocess.run(
        ["opencode", "api", "get", f"/api/session/{session}"],
        cwd=workspace, capture_output=True, text=True, check=False,
    )
    if lookup.returncode != 0:
        emit({"status": "session-unverified", "session": session,
              "reason": "inspect thất bại", "stderr": bounded(lookup.stderr)}, 1)

    try:
        data = json.loads(lookup.stdout)["data"]
    except (json.JSONDecodeError, KeyError, TypeError):
        emit({"status": "session-unverified", "session": session,
              "reason": "inspect không trả JSON có data"}, 1)

    mismatches = []
    if data.get("id") != session:
        mismatches.append("id")
    if data.get("agent") != args.agent:
        mismatches.append("agent")
    location = (data.get("location") or {}).get("directory")
    if not location or Path(os.path.realpath(location)) != workspace:
        mismatches.append("workspace")
    if data.get("title") != args.title:
        mismatches.append("title")
    if mismatches:
        emit({"status": "session-unverified", "session": session,
              "reason": "metadata lệch handoff", "mismatch": mismatches}, 1)

    emit({"status": "session-verified", "session": session, "agent": args.agent,
          "workspace": str(workspace), "title": args.title}, 0)


if __name__ == "__main__":
    sys.exit(main())
