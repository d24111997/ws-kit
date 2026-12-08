#!/usr/bin/env python3
"""Lõi harness-agnostic của skill factory-handoff.

Chỉ dùng Python 3 stdlib. Không network, không gọi harness nào.

    factory-handoff.py ref   <order-id> <stage> [--state <factory-state.json>]
    factory-handoff.py write <artifact-root> <stage> <dispatch-ref> <prompt-file>

Mã lỗi in ra stdout/stderr và exit != 0:
    2  order-invalid / stage-invalid / ref-invalid / duplicate-dispatch
    3  artifact-root-invalid / prompt-invalid / handoff-exists
    4  handoff-too-large
"""

from __future__ import annotations

import argparse
import json
import os
import re
import secrets
import stat
import sys
from pathlib import Path

ORDER_RE = re.compile(r"^order-([0-9]{2})-[a-z0-9-]+$")
REF_RE = re.compile(r"^d-([0-9]{2})-(gd1|gd2|gd3|direct)-([a-z0-9]{8})$")
# Allowlist stage -> token: điểm mở rộng duy nhất khi pipeline thêm stage.
# Thêm stage mới thì thêm một dòng ở đây và cập nhật REF_RE + SKILL.md.
STAGE_TOKENS = {"GĐ1": "gd1", "GĐ2": "gd2", "GĐ3": "gd3", "direct": "direct"}
TOKEN_STAGES = {v: k for k, v in STAGE_TOKENS.items()}
ALPHABET = "abcdefghijklmnopqrstuvwxyz0123456789"
MAX_BYTES = 2 * 1024


def fail(code: str, message: str, status: int) -> "NoReturn":  # type: ignore[name-defined]
    print(f"[handoff] {code}: {message}", file=sys.stderr)
    raise SystemExit(status)


def stage_token(stage: str) -> str:
    if stage not in STAGE_TOKENS:
        fail("stage-invalid", f"stage phải là {sorted(STAGE_TOKENS)}", 2)
    return STAGE_TOKENS[stage]


def cmd_ref(args: argparse.Namespace) -> None:
    match = ORDER_RE.match(args.order)
    if not match:
        fail("order-invalid", f"order không khớp ^order-([0-9]{{2}})-[a-z0-9-]+$: {args.order}", 2)
    order_token = match.group(1)
    token = stage_token(args.stage)

    used: set[str] = set()
    if args.state:
        state_path = Path(args.state)
        if not state_path.is_absolute():
            fail("state-invalid", "state phải là đường dẫn tuyệt đối", 3)
        try:
            info = state_path.lstat()
        except OSError as exc:
            fail("state-invalid", f"không lstat được state: {exc}", 3)
        if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode):
            fail("state-invalid", "state phải là regular file, không symlink", 3)
        try:
            data = json.loads(state_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            fail("state-invalid", f"state không phải JSON hợp lệ: {exc}", 3)
        if not isinstance(data, dict):
            fail("state-invalid", "state phải là JSON object", 3)
        if data.get("schema") != "factory-state/v2":
            fail("state-invalid", "state sai schema", 3)

        def collect(node) -> None:
            if isinstance(node, str):
                used.add(node)
            elif isinstance(node, dict):
                for value in node.values():
                    collect(value)
            elif isinstance(node, list):
                for value in node:
                    collect(value)

        collect(data)

    for _ in range(64):
        ref = f"d-{order_token}-{token}-{''.join(secrets.choice(ALPHABET) for _ in range(8))}"
        if ref not in used:
            print(ref)
            return
    fail("duplicate-dispatch", "không sinh được dispatch_ref chưa dùng sau 64 lần thử", 2)


def cmd_write(args: argparse.Namespace) -> None:
    root = Path(args.artifact_root)
    if not root.is_absolute():
        fail("artifact-root-invalid", "artifact_root phải là đường dẫn tuyệt đối", 3)
    if not root.exists() or not root.is_dir():
        fail("artifact-root-invalid", f"artifact_root không phải directory: {root}", 3)
    root = Path(os.path.realpath(root))

    token = stage_token(args.stage)

    match = REF_RE.match(args.dispatch_ref)
    if not match:
        fail("ref-invalid", f"dispatch_ref không khớp ^d-[0-9]{{2}}-(gd1|gd2|gd3|direct)-[a-z0-9]{{8}}$: {args.dispatch_ref}", 2)
    if match.group(2) != token:
        fail("ref-invalid", f"dispatch_ref dùng stage token {match.group(2)} nhưng stage là {args.stage}", 2)

    prompt_path = Path(args.prompt_file)
    if not prompt_path.is_absolute():
        fail("prompt-invalid", "prompt_file phải là đường dẫn tuyệt đối", 3)
    try:
        info = prompt_path.lstat()
    except OSError as exc:
        fail("prompt-invalid", f"không đọc được prompt_file: {exc}", 3)
    if not stat.S_ISREG(info.st_mode):
        fail("prompt-invalid", "prompt_file phải là regular file, không symlink", 3)
    if info.st_size > MAX_BYTES:
        fail("handoff-too-large", f"prompt_file {info.st_size} byte > {MAX_BYTES} byte", 4)

    target = root / f"handoff-{args.stage}-{args.dispatch_ref}.txt"
    payload = prompt_path.read_bytes()

    tmp = root / f".{target.name}.tmp.{secrets.token_hex(6)}"
    fd = os.open(tmp, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        try:
            os.link(tmp, target)
        except FileExistsError:
            fail("handoff-exists", f"handoff đã tồn tại, không ghi đè: {target}", 3)
    finally:
        try:
            tmp.unlink()
        except FileNotFoundError:
            pass

    check = target.lstat()
    if not stat.S_ISREG(check.st_mode):
        fail("handoff-exists", "handoff sau khi ghi không phải regular file", 3)
    if check.st_size > MAX_BYTES:
        fail("handoff-too-large", f"handoff {check.st_size} byte > {MAX_BYTES} byte", 4)
    print(target)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="factory-handoff.py", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    ref = sub.add_parser("ref", help="sinh dispatch_ref, kiểm trùng với state nếu có")
    ref.add_argument("order", help="order id, dạng order-NN-slug")
    ref.add_argument("stage", choices=sorted(STAGE_TOKENS), help="GĐ1/GĐ2/GĐ3/direct")
    ref.add_argument("--state", help="factory-state.json để kiểm dispatch_ref đã dùng")
    ref.set_defaults(func=cmd_ref)

    write = sub.add_parser("write", help="ghi handoff canonical, không ghi đè")
    write.add_argument("artifact_root")
    write.add_argument("stage", choices=sorted(STAGE_TOKENS))
    write.add_argument("dispatch_ref")
    write.add_argument("prompt_file")
    write.set_defaults(func=cmd_write)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
