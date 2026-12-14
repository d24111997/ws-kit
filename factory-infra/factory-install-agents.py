#!/usr/bin/env python3
"""factory-install-agents — chép các file agent Factory vào một thư mục agent và kiểm lại cấu trúc đã chép.

Chỉ dùng Python 3 stdlib. Không chạy OpenCode, không mở phiên, không ghi config ngoài thư mục đích.

    factory-install-agents.py --package-root <abs factory> --agents-dir <abs dir> \
        --mode copy|symlink

`--agents-dir` là thư mục agent đích, ví dụ `~/.config/opencode/agents` cho cả máy
hoặc `<project>/.opencode/agents` cho một project.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
from pathlib import Path

CORE_SKILLS = {
    "factory-ori-consult",
    "factory-ori-create-tasks",
    "factory-ori-progress",
    "factory-ori-open-primary-session",
}
METHOD_SKILLS = {
    "factory-jack-implement-task",
    "factory-subagent-load-context",
    "factory-planner-plan",
    "factory-test-driven-development",
    "factory-incremental-implementation",
    "factory-code-review-and-quality",
    "factory-impl-reviewer-review",
    "factory-test-engineer-coverage",
    "factory-security-auditor-audit",
}
FORBIDDEN_FIELDS = ("model", "tools", "prompt", "maxSteps")


def fail(message: str) -> int:
    print(f"[factory-install-agents] {message}", file=sys.stderr)
    return 1


def frontmatter(text: str):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text
    data = {}
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            body = "\n".join(lines[index + 1:]).strip()
            return data, body
        key, sep, value = lines[index].partition(":")
        if sep:
            data[key.strip()] = value.strip()
    return None, ""


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="factory-install-agents.py", description=__doc__)
    parser.add_argument("--package-root", required=True)
    parser.add_argument("--agents-dir", required=True)
    parser.add_argument("--mode", choices=("copy", "symlink"), required=True)
    args = parser.parse_args(argv)

    package = Path(args.package_root)
    agents_dir = Path(args.agents_dir).expanduser()
    if not package.is_absolute() or not package.is_dir():
        return fail("package-root phải là directory tuyệt đối")
    if not agents_dir.is_absolute():
        return fail("agents-dir phải là đường dẫn tuyệt đối")
    agents_dir.mkdir(parents=True, exist_ok=True)

    sources = {p.stem: p for p in sorted((package / "factory-use-case" / "agents").glob("factory-*.md"))}
    if not sources:
        return fail("package không có agent nào trong factory-use-case/agents")

    for agent_id, source in sources.items():
        staged_path = agents_dir / source.name
        if staged_path.exists() or staged_path.is_symlink():
            staged_path.unlink()
        if args.mode == "copy":
            shutil.copy2(source, staged_path)
        else:
            os.symlink(source, staged_path)

    for agent_id, source in sources.items():
        staged_path = agents_dir / f"{agent_id}.md"
        if not staged_path.exists():
            return fail(f"thiếu agent trong thư mục đích: {agent_id}")
        if staged_path.is_symlink():
            if staged_path.resolve() != source.resolve():
                return fail(f"symlink sai target: {agent_id}")
        elif not staged_path.is_file():
            return fail(f"agent không phải regular file: {agent_id}")
        meta, body = frontmatter(staged_path.read_text(encoding="utf-8", errors="replace"))
        if meta is None:
            return fail(f"{agent_id} thiếu frontmatter")
        if not meta.get("description"):
            return fail(f"{agent_id} thiếu description")
        if meta.get("mode") not in ("primary", "subagent"):
            return fail(f"{agent_id} mode phải là primary hoặc subagent")
        if not body:
            return fail(f"{agent_id} body rỗng")
        for field in FORBIDDEN_FIELDS:
            if field in meta:
                return fail(f"{agent_id} không được khai {field}")

    skills = [p for p in (package / "factory-use-case" / "skills").iterdir() if p.is_dir()]
    names = []
    for directory in skills:
        skill = directory / "SKILL.md"
        if not skill.is_file():
            return fail(f"{directory.name} thiếu SKILL.md")
        match = re.search(r"^name:\s*(.+)$", skill.read_text(encoding="utf-8"), re.M)
        if not match:
            return fail(f"{directory.name} thiếu name")
        names.append(match.group(1).strip())
    if len(names) != len(set(names)):
        return fail("trùng skill ID")
    if not CORE_SKILLS <= set(names) or not METHOD_SKILLS <= set(names):
        return fail("thiếu skill lõi hoặc skill phương pháp bắt buộc")

    profile = package.parent / "references" / "factory-opencode.jsonc"
    if not profile.is_file():
        return fail("thiếu profile ví dụ")
    text = profile.read_text(encoding="utf-8")
    if "factory/factory-use-case/skills" not in text:
        return fail("profile skills phải trỏ factory/factory-use-case/skills")
    if "ws-kit/skills" in text:
        return fail("profile không được trỏ skills của kit")

    print(f"[factory-install-agents] pass — {args.mode}, {len(sources)} agent")
    return 0


if __name__ == "__main__":
    sys.exit(main())
