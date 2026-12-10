#!/usr/bin/env python3
"""factory-check — kiểm tĩnh lỗi quan sát được của gói `factory/`.

Chỉ dùng Python 3 stdlib. Không network. Deterministic.
Chỉ đọc cây được trỏ bởi `--root`; không mở phiên, không gọi runtime.

    python3 factory-check.py --root factory
    python3 factory-check.py --root factory --group safety

Bốn nhóm kiểm:

- `links`: liên kết nội bộ hỏng hoặc trỏ ra ngoài gói.
- `safety`: cụm lệnh nguy hiểm và cờ bị cấm trong tài liệu vận hành.
- `safety-code`: hằng chuỗi bị cấm trong script Python.
- `agents`: agent không được tự khai model/quyền (chính sách override).
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ALL_GROUPS = (
    "links",
    "safety",
    "safety-code",
    "agents",
)

SKIP_SCAN_DIRS = {"factory-tests", "factory-scripts", "__pycache__"}

DANGEROUS = (
    "sleep 2",
    "sleep 5",
    "| head",
    "head -3",
    "tail -5",
    "session list",
    "parentID",
    "2>&1 &",
)
RUN_FLAGS_FORBIDDEN = (
    "--auto",
    "--server",
    "--standalone",
    "--fork",
    "--archived",
    "-c",
    "--continue",
    "-w",
    "--worktree",
    "--file",
    "--session",
)
RUN_FLAGS_ALLOWED = ("--agent", "--title", "--format")
RUN_BLOCK_RE = re.compile(r"opencode run(?P<body>.*?)(?:```|\Z)", re.S)
FLAG_RE = re.compile(r"(?<!\S)(--?[A-Za-z][A-Za-z0-9-]*)")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
AGENT_FORBIDDEN_FIELDS = ("model", "temperature", "tools", "prompt", "maxSteps")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def iter_operational(root: Path, suffixes=(".md", ".py", ".jsonc", ".txt")):
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix not in suffixes:
            continue
        rel = path.relative_to(root)
        if any(part in SKIP_SCAN_DIRS for part in rel.parts[:-1]):
            continue
        yield path, rel.as_posix()


def parse_frontmatter(text: str):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    data = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return data
        if ":" in line:
            key, _, value = line.partition(":")
            data[key.strip()] = value.strip()
    return None


# ---------------------------------------------------------------------------
# Groups
# ---------------------------------------------------------------------------


def check_links(root: Path):
    errors = []
    for path, rel in iter_operational(root, (".md",)):
        text = read(path)
        for raw in LINK_RE.findall(text):
            target = raw.strip().strip("<>").split("#", 1)[0]
            if not target or target.startswith(("http://", "https://", "mailto:")):
                continue
            if target.startswith("~/.config") or "ws-kit/" in target:
                errors.append(f"[factory-check] links: {rel} trỏ ra ngoài gói: {target}")
                continue
            resolved = (path.parent / target).resolve()
            base = root.resolve()
            if not (resolved == base or resolved.is_relative_to(base)):
                errors.append(f"[factory-check] links: {rel} trỏ ra ngoài factory/: {target}")
                continue
            if not resolved.exists():
                errors.append(f"[factory-check] links: {rel} liên kết hỏng: {target}")
    return errors


def check_agents(root: Path):
    """Agent không được tự khai model/quyền; config của máy quyết định."""
    errors = []
    agent_dir = root / "factory-agents"
    if not agent_dir.is_dir():
        return errors
    for path in sorted(agent_dir.glob("*.md")):
        meta = parse_frontmatter(read(path))
        if meta is None:
            continue
        for field in AGENT_FORBIDDEN_FIELDS:
            if field in meta:
                errors.append(
                    f"[factory-check] agents: {path.name} không được khai '{field}'"
                )
    return errors


def check_safety_code(root: Path):
    import ast

    errors = []
    targets = []
    for directory in (
        root / "factory-scripts",
        root / "factory-skills" / "factory-ori-handoff" / "factory-scripts",
    ):
        if directory.is_dir():
            targets.extend(sorted(directory.glob("*.py")))
    forbidden = set(RUN_FLAGS_FORBIDDEN) | {"parentID", "sleep"}
    for path in targets:
        if path.name == "factory-check.py":
            continue  # rule table của validator chứa chính các cụm nó kiểm
        rel = path.relative_to(root).as_posix()
        try:
            tree = ast.parse(read(path))
        except SyntaxError as exc:
            errors.append(f"[factory-check] safety-code: {rel} không parse được: {exc}")
            continue
        docstrings = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                body = getattr(node, "body", [])
                if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
                    docstrings.add(id(body[0].value))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                if id(node) in docstrings:
                    continue
                if node.value in forbidden:
                    errors.append(
                        f"[factory-check] safety-code: {rel} chứa cờ/cụm cấm "
                        f"'{node.value}'"
                    )
    return errors


def check_safety(root: Path):
    errors = []
    for path, rel in iter_operational(root):
        text = read(path)
        lowered = text.lower()
        for needle in DANGEROUS:
            if needle.lower() in lowered:
                errors.append(f"[factory-check] safety: {rel} chứa cụm cấm '{needle}'")
        for match in RUN_BLOCK_RE.finditer(text):
            flags = {m.group(1) for m in FLAG_RE.finditer(match.group("body"))}
            for flag in sorted(flags & set(RUN_FLAGS_FORBIDDEN)):
                errors.append(
                    f"[factory-check] safety: {rel} dùng cờ bị cấm trong "
                    f"`opencode run`: {flag}"
                )
            for flag in sorted(flags - set(RUN_FLAGS_ALLOWED) - set(RUN_FLAGS_FORBIDDEN)):
                errors.append(
                    f"[factory-check] safety: {rel} dùng cờ ngoài allowlist trong "
                    f"`opencode run`: {flag}"
                )
    return errors


GROUP_CHECKS = {
    "links": check_links,
    "safety": check_safety,
    "safety-code": check_safety_code,
    "agents": check_agents,
}


def check(root: Path, group: str = "all"):
    root = Path(root)
    groups = ALL_GROUPS if group == "all" else (group,)
    errors = []
    for name in groups:
        errors.extend(GROUP_CHECKS[name](root))
    return errors


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main(argv=None):
    parser = argparse.ArgumentParser(description="Kiểm gói factory/ tĩnh.")
    parser.add_argument("--root", default="factory", help="gốc gói factory/")
    parser.add_argument("--group", choices=ALL_GROUPS + ("all",), default="all")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()

    if not root.is_dir():
        print(f"[factory-check] root không phải directory: {root}", file=sys.stderr)
        return 1

    errors = check(root, args.group)
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print(f"[factory-check] pass — nhóm {args.group}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
