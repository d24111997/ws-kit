#!/usr/bin/env python3
"""factory-test-runs — Factory test-run recorder/checker theo order.

Chỉ dùng Python 3 stdlib. Không network. Không gọi registry bên ngoài.
Ghi `<artifact_root>/factory-test-runs.json`.

    factory-test-runs.py init --artifact-root <abs> --order <order-id> --config <abs.json>
    factory-test-runs.py check --artifact-root <abs> --scope <scope> [--repo <abs>]
    factory-test-runs.py write --artifact-root <abs> --scope <scope> \
        --result pass|fail --duration <giây> --summary "<...>" [--repo <abs>]
    factory-test-runs.py show --artifact-root <abs>
"""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

SCHEMA = "factory-test-runs/v1"
ORDER_RE = re.compile(r"^order-([0-9]{2})-[a-z0-9-]+$")
CONFIG_KEYS = {"fingerprint_paths", "exclude", "full_suite", "scope_rule"}


def fail(message: str) -> int:
    print(f"[factory-test-runs] {message}", file=sys.stderr)
    return 1


def now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def file_path(root: Path) -> Path:
    return root / "factory-test-runs.json"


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


def valid_scope(scope: str) -> bool:
    return bool(scope) and " " not in scope and not scope.startswith(("/", "./")) \
        and not scope.endswith("/")


def fingerprint(repo: Path, config: dict) -> str:
    exclude = config.get("exclude", [])
    files = []
    for entry in config.get("fingerprint_paths", []):
        path = repo / entry
        if path.is_file():
            files.append(path)
        elif path.is_dir():
            files.extend(p for p in path.rglob("*") if p.is_file())
        else:
            print(f"[factory-test-runs] cảnh báo: không thấy {entry}", file=sys.stderr)
    unique = {}
    for path in files:
        rel = path.relative_to(repo).as_posix()
        if any(fnmatch.fnmatch(rel, pattern) or fnmatch.fnmatch(path.name, pattern)
               for pattern in exclude):
            continue
        unique[rel] = path
    hasher = hashlib.sha256()
    for rel in sorted(unique):
        hasher.update(rel.encode("utf-8"))
        hasher.update(b"\0")
        hasher.update(unique[rel].read_bytes())
        hasher.update(b"\n")
    return hasher.hexdigest()[:12]


def covers(run_scope: str, scope: str) -> bool:
    if run_scope == "full" or run_scope == scope:
        return True
    return scope.startswith(run_scope + "::")


def scope_overlaps(a: str, b: str) -> bool:
    if a == "full" or b == "full":
        return True
    if a == b:
        return True
    a_prefix = a.split(":", 1)[0]
    b_prefix = b.split(":", 1)[0]
    if a.endswith(":full") and b.endswith(":full") and a_prefix == b_prefix:
        return True
    if a.endswith(":full") and b_prefix == a_prefix:
        return True
    if b.endswith(":full") and a_prefix == b_prefix:
        return True
    if a.split("::", 1)[0] == b.split("::", 1)[0]:
        return True
    return False


def cmd_init(args) -> int:
    root = Path(args.artifact_root)
    if not root.is_absolute() or not root.is_dir():
        return fail("artifact-root phải là directory tuyệt đối đã tồn tại")
    if not ORDER_RE.match(args.order):
        return fail(f"order không hợp lệ: {args.order}")
    config_path = Path(args.config)
    try:
        config = json.loads(config_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return fail(f"không đọc được config: {exc}")
    missing = CONFIG_KEYS - set(config)
    if missing:
        return fail(f"config thiếu khoá {sorted(missing)}")
    path = file_path(root)
    if path.exists():
        return fail(f"{path.name} đã tồn tại; không ghi đè")
    save(root, {"schema": SCHEMA, "order": args.order, "config": config, "runs": [], "last": None})
    print(path)
    return 0


def absolute_root(value: str) -> Path:
    root = Path(value)
    if not root.is_absolute() or not root.is_dir():
        raise ValueError("artifact-root phải là directory tuyệt đối đã tồn tại")
    return root


def cmd_check(args) -> int:
    try:
        root = absolute_root(args.artifact_root)
        data = load(root)
        if not valid_scope(args.scope):
            raise ValueError(f"scope không hợp lệ: {args.scope}")
        fp = fingerprint(Path(args.repo).resolve(), data["config"])
        matching = [r for r in data.get("runs", []) if r.get("fingerprint") == fp]
        if any(
            r.get("result") == "fail" and scope_overlaps(r.get("scope", ""), args.scope)
            for r in matching
        ):
            print("run")
            return 0
        for run in matching:
            if run.get("result") == "pass" and covers(run.get("scope", ""), args.scope):
                print(
                    f"skip {args.scope}: mã {fp} = runs {run.get('at')} "
                    f"{run.get('scope')} {run.get('result')}"
                )
                return 10
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        return fail(str(exc))
    print("run")
    return 0


def cmd_write(args) -> int:
    try:
        root = absolute_root(args.artifact_root)
        data = load(root)
        if not valid_scope(args.scope):
            raise ValueError(f"scope không hợp lệ: {args.scope}")
        if args.result not in ("pass", "fail"):
            raise ValueError(f"result phải là pass hoặc fail: {args.result}")
        duration = float(args.duration)
        if duration < 0:
            raise ValueError("duration không được âm")
        fp = fingerprint(Path(args.repo).resolve(), data["config"])
        run = {
            "fingerprint": fp,
            "scope": args.scope,
            "result": args.result,
            "at": now(),
            "duration_s": round(duration, 2),
            "summary": args.summary,
        }
        data["runs"] = ([run] + list(data.get("runs", [])))[:10]
        data["last"] = run
        save(root, data)
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        return fail(str(exc))
    print(json.dumps(run, ensure_ascii=False))
    return 0


def cmd_show(args) -> int:
    try:
        data = load(Path(args.artifact_root))
    except (ValueError, json.JSONDecodeError) as exc:
        return fail(str(exc))
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="factory-test-runs.py", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init")
    init.add_argument("--artifact-root", required=True)
    init.add_argument("--order", required=True)
    init.add_argument("--config", required=True)
    init.set_defaults(func=cmd_init)

    check = sub.add_parser("check")
    check.add_argument("--artifact-root", required=True)
    check.add_argument("--scope", required=True)
    check.add_argument("--repo", default=".")
    check.set_defaults(func=cmd_check)

    write = sub.add_parser("write")
    write.add_argument("--artifact-root", required=True)
    write.add_argument("--scope", required=True)
    write.add_argument("--result", required=True)
    write.add_argument("--duration", required=True)
    write.add_argument("--summary", required=True)
    write.add_argument("--repo", default=".")
    write.set_defaults(func=cmd_write)

    show = sub.add_parser("show")
    show.add_argument("--artifact-root", required=True)
    show.set_defaults(func=cmd_show)
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
