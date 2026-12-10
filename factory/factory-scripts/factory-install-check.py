#!/usr/bin/env python3
"""factory-install-check — kiểm cấu trúc cài agent Factory vào stage root.

Chỉ dùng Python 3 stdlib. Không chạy OpenCode, không mở phiên, không ghi config ngoài stage.

    factory-install-check.py --package-root <abs factory> --stage-dir <abs stage> \
        --mode copy|symlink
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
from pathlib import Path

AGENT_MODES = {
    "factory-ori": "primary",
    "factory-rei": "primary",
    "factory-bard": "primary",
    "factory-jack": "primary",
    "factory-developer": "subagent",
    "factory-planner": "subagent",
    "factory-impl-reviewer": "subagent",
    "factory-test-engineer": "subagent",
    "factory-code-reviewer": "subagent",
    "factory-security-auditor": "subagent",
}
CORE_SKILLS = {
    "factory-ori-direction",
    "factory-ori-create-orders",
    "factory-ori-progress",
    "factory-ori-handoff",
    "factory-ori-verify-session",
    "factory-ori-check-manual-evidence",
}
METHOD_SKILLS = {
    "factory-task-lifecycle",
    "factory-jack-re-verify-loop",
    "factory-plan-custom",
    "factory-test-driven-development",
    "factory-incremental-implementation",
    "factory-code-review-and-quality",
}
FORBIDDEN_FIELDS = ("model", "tools", "prompt", "maxSteps")


def fail(message: str) -> int:
    print(f"[factory-install-check] {message}", file=sys.stderr)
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
    parser = argparse.ArgumentParser(prog="factory-install-check.py", description=__doc__)
    parser.add_argument("--package-root", required=True)
    parser.add_argument("--stage-dir", required=True)
    parser.add_argument("--mode", choices=("copy", "symlink"), required=True)
    args = parser.parse_args(argv)

    package = Path(args.package_root)
    stage = Path(args.stage_dir)
    if not package.is_absolute() or not package.is_dir():
        return fail("package-root phải là directory tuyệt đối")
    if not stage.is_absolute():
        return fail("stage-dir phải là đường dẫn tuyệt đối")
    stage.mkdir(parents=True, exist_ok=True)
    agents_dir = stage / ".opencode" / "agents"
    agents_dir.mkdir(parents=True, exist_ok=True)

    sources = {p.stem: p for p in sorted((package / "factory-agents").glob("factory-*.md"))}
    if set(sources) != set(AGENT_MODES):
        return fail(f"package thiếu/thừa agent: {sorted(set(sources) ^ set(AGENT_MODES))}")

    for agent_id, source in sources.items():
        target = agents_dir / source.name
        if target.exists() or target.is_symlink():
            target.unlink()
        if args.mode == "copy":
            shutil.copy2(source, target)
        else:
            os.symlink(source, target)

    staged = {p.stem for p in agents_dir.glob("*.md")}
    if staged != set(AGENT_MODES):
        return fail(f"stage có agent lạ/thiếu: {sorted(staged ^ set(AGENT_MODES))}")

    for agent_id, expected_mode in AGENT_MODES.items():
        target = agents_dir / f"{agent_id}.md"
        if not target.exists():
            return fail(f"thiếu agent staged: {agent_id}")
        if target.is_symlink():
            expected = (package / "factory-agents" / f"{agent_id}.md").resolve()
            if target.resolve() != expected:
                return fail(f"symlink sai target: {agent_id}")
        elif not target.is_file():
            return fail(f"agent không phải regular file: {agent_id}")
        meta, body = frontmatter(target.read_text(encoding="utf-8", errors="replace"))
        if meta is None:
            return fail(f"{agent_id} thiếu frontmatter")
        if not meta.get("description"):
            return fail(f"{agent_id} thiếu description")
        if meta.get("mode") != expected_mode:
            return fail(f"{agent_id} mode phải là {expected_mode}")
        if not body:
            return fail(f"{agent_id} body rỗng")
        for field in FORBIDDEN_FIELDS:
            if field in meta:
                return fail(f"{agent_id} không được khai {field}")

    skills = [p for p in (package / "factory-skills").iterdir() if p.is_dir()]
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
        return fail("thiếu 6 skill lõi hoặc 6 skill phương pháp")

    profile = package / "factory-profiles" / "factory-opencode.jsonc"
    if not profile.is_file():
        return fail("thiếu profile ví dụ")
    text = profile.read_text(encoding="utf-8")
    if "factory/factory-skills" not in text:
        return fail("profile skills phải trỏ factory/factory-skills")
    if "ws-kit/skills" in text:
        return fail("profile không được trỏ skills của kit")

    print(f"[factory-install-check] pass — {args.mode}, {len(staged)} agent")
    return 0


if __name__ == "__main__":
    sys.exit(main())
