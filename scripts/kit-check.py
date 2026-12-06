#!/usr/bin/env python3
"""kit-check — kiểm cấu trúc và nội dung tối thiểu của kit.

Chỉ dùng Python 3 stdlib, không network, deterministic.
Lỗi in `[kit-check] ...` và exit 1.

Đây là content checker, KHÔNG phải state engine: không kiểm hành vi agent,
transition trạng thái, API session hay quyền `ask`.
"""

import argparse
import re
import shutil
import sys
import tempfile
from pathlib import Path

# ---------------------------------------------------------------------------
# Rule registry
# ---------------------------------------------------------------------------

OPENCODE_REF = "skills/factory-handoff/references/opencode.md"
TMS_REF = "skills/factory-handoff/references/tms.md"
VERIFY_SKILL = "skills/factory-verify-session/SKILL.md"

REQUIRED_FILES = {
    "core": [
        "references/factory-workflow.md",
        "references/workflow-stages.md",
    ],
    "o": [
        "agents/o.md",
        "references/direction-template.md",
    ],
    "pm": [
        "agents/pm.md",
        "references/order-template.md",
        "references/factory-workflow.md",
    ],
    "templates": [
        "references/direction-template.md",
        "references/order-template.md",
        "references/ui-handover-template.md",
        "references/scenario-template.md",
    ],
    "agents": [
        "agents/o.md",
        "agents/pm.md",
        "agents/bard.md",
        "agents/rei.md",
        "agents/jack.md",
    ],
    "handoff": [
        "skills/factory-handoff/SKILL.md",
        OPENCODE_REF,
        TMS_REF,
        VERIFY_SKILL,
    ],
    "docs": [
        "README.md",
        "docs/00-workspace-conventions.md",
        "docs/03-opencode-config.md",
        "docs-template/AGENTS.md",
    ],
}

# group -> path -> [dangerous command constructs / forbidden flags]
# Negative checks only: reject risky constructs when present; no prose requirements.
FORBIDDEN_RULES = {
    "core": {
        "references/factory-workflow.md": [
            "sleep 2",
            "session list | head",
            "2>&1 &",
        ],
    },
    "handoff": {
        "skills/factory-handoff/SKILL.md": [
            "sleep 2",
            "sleep 5",
            "head -3",
            "| head",
            "tail -5",
            "2>&1 &",
        ],
        OPENCODE_REF: [
            "sleep 2",
            "sleep 5",
            "head -3",
            "| head",
            "tail -5",
            "2>&1 &",
        ],
    },
}

# group -> files scanned for broken references
REF_RULES = {
    "core": [
        "references/factory-workflow.md",
        "references/workflow-stages.md",
    ],
    "o": ["references/direction-template.md", "agents/o.md"],
    "pm": [
        "references/factory-workflow.md",
        "references/order-template.md",
        "agents/pm.md",
    ],
    "templates": [
        "references/direction-template.md",
        "references/order-template.md",
    ],
    "agents": ["agents/bard.md", "agents/rei.md", "agents/jack.md"],
    "handoff": [
        "skills/factory-handoff/SKILL.md",
        OPENCODE_REF,
        TMS_REF,
        VERIFY_SKILL,
    ],
    "docs": [
        "README.md",
        "docs/00-workspace-conventions.md",
        "docs/03-opencode-config.md",
        "docs-template/AGENTS.md",
    ],
}

AGENT_RULES = {
    "all": {
        "agents/o.md": {"mode": "primary"},
        "agents/pm.md": {"mode": "primary"},
    },
    "o": {"agents/o.md": {"mode": "primary"}},
    "pm": {"agents/pm.md": {"mode": "primary"}},
    "agents": {
        "agents/o.md": {"mode": "primary"},
        "agents/pm.md": {"mode": "primary"},
        "agents/bard.md": {"mode": None},
        "agents/rei.md": {"mode": None},
        "agents/jack.md": {"mode": None},
    },
}

RUN_FLAG_FILES = (
    "references/factory-workflow.md",
    "skills/factory-handoff/SKILL.md",
    OPENCODE_REF,
)
API_LOOKUP_FILES = ("references/factory-workflow.md", OPENCODE_REF)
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
RUN_FLAG_PATTERN = re.compile(r"(?<!\S)(--?[A-Za-z][A-Za-z0-9-]*)")
RUN_BLOCK_PATTERN = re.compile(r"opencode run(?P<body>.*?)(?:```|\Z)", re.S)

README_PATTERN = re.compile(
    r"`(agents|commands|references)/`\s*\((\d+)\)"
)
REF_PATTERN = re.compile(
    r"(?:~/.config/opencode/)?(references|agents)/([A-Za-z0-9._-]+\.md)"
)

ALL_GROUPS = ("core", "o", "pm", "templates", "agents", "handoff", "docs")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def parse_frontmatter(text):
    """Trả dict frontmatter đơn giản; None nếu không có block."""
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


def contains_ci(text, needle):
    return needle.lower() in text.lower()


def check_counts(root):
    """So số trong README với số file thật; không hardcode kỳ vọng."""
    errors = []
    readme = root / "README.md"
    if not readme.exists():
        return errors
    text = readme.read_text(encoding="utf-8")
    found = {kind: int(count) for kind, count in README_PATTERN.findall(text)}
    for kind in ("agents", "commands", "references"):
        if kind not in found:
            errors.append(
                f"[kit-check] README thiếu số lượng `{kind}/` (dạng `{kind}/` (N))"
            )
            continue
        actual = len(list((root / kind).glob("*.md")))
        if found[kind] != actual:
            errors.append(
                f"[kit-check] README ghi `{kind}/` ({found[kind]}) "
                f"nhưng thực tế có {actual} file .md"
            )
    return errors


def scan_refs(root, files):
    errors = []
    for rel in files:
        path = root / rel
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        for kind, name in REF_PATTERN.findall(text):
            target = path.parent / kind / name
            if not target.exists():
                target = root / kind / name
            if not target.exists():
                errors.append(
                    f"[kit-check] {rel} nhắc {kind}/{name} nhưng file không tồn tại"
                )
    return errors


API_LOOKUP_FORBIDDEN = (
    "opencode api post",
    "/messages",
    "--server",
    "--standalone",
)
API_EXAMPLE_CANDIDATE = re.compile(
    r'^\s*`?cd "\$WORKSPACE" && opencode api\b'
)
API_EXAMPLE_OK = re.compile(
    r'^\s*`?cd "\$WORKSPACE" && opencode api get '
    r'/api/session/<validated-session-id>`?\s*$'
)


def check_api_lookup(root):
    """Chỉ kiểm các dòng API lookup có mặt; không bắt buộc phải có literal."""
    errors = []
    for rel in API_LOOKUP_FILES:
        path = root / rel
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        for line in text.splitlines():
            if "opencode api" not in line:
                continue
            if API_EXAMPLE_CANDIDATE.match(line) and not API_EXAMPLE_OK.match(line):
                errors.append(f"[kit-check] {rel} executable API GET sai path/flags")
            for bad in API_LOOKUP_FORBIDDEN:
                if bad in line:
                    errors.append(
                        f"[kit-check] {rel} API lookup chứa cụm bị cấm: {bad}"
                    )
    return errors


def check_run_flags(root):
    """Chỉ cho lệnh `opencode run` dùng cờ đã duyệt; cấm cờ bypass."""
    errors = []
    for rel in RUN_FLAG_FILES:
        path = root / rel
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        for match in RUN_BLOCK_PATTERN.finditer(text):
            block = match.group("body")
            flags = {m.group(1) for m in RUN_FLAG_PATTERN.finditer(block)}
            for flag in sorted(flags & set(RUN_FLAGS_FORBIDDEN)):
                errors.append(
                    f"[kit-check] {rel} dùng cờ bị cấm trong lệnh "
                    f"`opencode run`: {flag}"
                )
            for flag in sorted(flags - set(RUN_FLAGS_ALLOWED) - set(RUN_FLAGS_FORBIDDEN)):
                errors.append(
                    f"[kit-check] {rel} dùng cờ ngoài allowlist trong lệnh "
                    f"`opencode run`: {flag}"
                )
    return errors


def check(root, group="all"):
    """Trả danh sách lỗi; rỗng nghĩa là pass."""
    root = Path(root)
    errors = []
    groups = ALL_GROUPS if group == "all" else (group,)

    required = []
    forbidden = {}
    refs = []
    for name in groups:
        required.extend(REQUIRED_FILES.get(name, []))
        for path, needles in FORBIDDEN_RULES.get(name, {}).items():
            forbidden.setdefault(path, [])
            for needle in needles:
                if needle not in forbidden[path]:
                    forbidden[path].append(needle)
        refs.extend(REF_RULES.get(name, []))

    for rel in dict.fromkeys(required):
        if not (root / rel).exists():
            errors.append(f"[kit-check] thiếu file bắt buộc: {rel}")

    for rel, needles in forbidden.items():
        path = root / rel
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        for needle in needles:
            if contains_ci(text, needle):
                errors.append(f"[kit-check] {rel} chứa cụm cấm: '{needle}'")

    if group in ("core", "handoff", "all"):
        errors.extend(check_run_flags(root))
        errors.extend(check_api_lookup(root))

    errors.extend(scan_refs(root, list(dict.fromkeys(refs))))

    agent_rule = AGENT_RULES.get(group, {})
    if group == "all":
        agent_rule = AGENT_RULES["all"]
    for rel, rule in agent_rule.items():
        path = root / rel
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        meta = parse_frontmatter(text)
        if meta is None:
            errors.append(f"[kit-check] {rel} thiếu frontmatter")
            continue
        if not meta.get("description"):
            errors.append(f"[kit-check] {rel} thiếu 'description'")
        if "mode" not in meta:
            errors.append(f"[kit-check] {rel} thiếu 'mode'")
        if rule.get("mode") and meta.get("mode") != rule["mode"]:
            errors.append(
                f"[kit-check] {rel} mode phải là '{rule['mode']}', "
                f"đang là '{meta.get('mode')}'"
            )
        if "model" in meta:
            errors.append(f"[kit-check] {rel} không được khai 'model'")
        for field in ("temperature", "tools", "prompt", "maxSteps"):
            if field in meta:
                errors.append(f"[kit-check] {rel} không được khai '{field}'")

    if group == "all":
        for path in sorted((root / "agents").glob("*.md")):
            rel = f"agents/{path.name}"
            if rel in agent_rule:
                continue
            meta = parse_frontmatter(path.read_text(encoding="utf-8"))
            if meta is None:
                errors.append(f"[kit-check] {rel} thiếu frontmatter")
                continue
            if not meta.get("description"):
                errors.append(f"[kit-check] {rel} thiếu 'description'")
            if "mode" not in meta:
                errors.append(f"[kit-check] {rel} thiếu 'mode'")
            if "model" in meta:
                errors.append(f"[kit-check] {rel} không được khai 'model'")
            for field in ("temperature", "tools", "prompt", "maxSteps"):
                if field in meta:
                    errors.append(f"[kit-check] {rel} không được khai '{field}'")

    if group in ("docs", "all"):
        errors.extend(check_counts(root))

    return errors


# ---------------------------------------------------------------------------
# Self-test — fixture tổng hợp, không đụng file thật
# ---------------------------------------------------------------------------

def _fixture_agent(mode="primary"):
    return (
        "---\n"
        "description: fixture\n"
        f"mode: {mode}\n"
        "---\n\n"
        "nội dung fixture.\n"
    )


def _write_fixture(root):
    def put(rel, text):
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    put("agents/o.md", _fixture_agent("primary"))
    put("agents/pm.md", _fixture_agent("primary"))
    put("agents/bard.md", _fixture_agent("subagent"))
    put("agents/rei.md", _fixture_agent("subagent"))
    put("agents/jack.md", _fixture_agent("subagent"))

    for rel in (
        "references/factory-workflow.md",
        "references/workflow-stages.md",
        "references/direction-template.md",
        "references/order-template.md",
        "references/ui-handover-template.md",
        "references/scenario-template.md",
        "skills/factory-handoff/SKILL.md",
        "skills/factory-handoff/references/tms.md",
        "skills/factory-verify-session/SKILL.md",
        "docs/00-workspace-conventions.md",
        "docs/03-opencode-config.md",
        "docs-template/AGENTS.md",
    ):
        put(rel, "nội dung fixture.\n")

    put(
        OPENCODE_REF,
        "   `cd \"$WORKSPACE\" && opencode api get "
        "/api/session/<validated-session-id>`\n"
        "```bash\n"
        "opencode run --agent rei --title t "
        "--format json \"x\"\n"
        "```\n",
    )
    put(
        "README.md",
        "# fixture\n\n"
        "| `agents/` (5) · `commands/` (0) · `references/` (6) |\n",
    )
    (root / "commands").mkdir(exist_ok=True)


def self_test():
    """Tự kiểm checker bằng fixture xấu/tốt. Trả (ok, messages)."""
    problems = []
    base = Path(tempfile.mkdtemp(prefix="kit-check-selftest-"))
    try:
        _write_fixture(base)
        errors = check(base, "all")
        if errors:
            problems.append(f"fixture tốt vẫn báo lỗi: {errors}")

        def mutate(label, rel, transform, expected):
            target = base / rel
            original = target.read_text(encoding="utf-8")
            target.write_text(transform(original), encoding="utf-8")
            got = check(base, "all")
            target.write_text(original, encoding="utf-8")
            if not any(expected in err for err in got):
                problems.append(
                    f"{label}: không phát hiện lỗi chứa '{expected}' (got: {got})"
                )

        def expect_pass(label, rel, replacement):
            target = base / rel
            original = target.read_text(encoding="utf-8")
            target.write_text(replacement, encoding="utf-8")
            got = check(base, "all")
            target.write_text(original, encoding="utf-8")
            if got:
                problems.append(f"{label}: văn xuôi thường vẫn bị báo lỗi: {got}")

        (base / "agents/pm.md").unlink()
        if not any("thiếu file bắt buộc" in e for e in check(base, "all")):
            problems.append("thiếu file: checker không báo thiếu file")
        _write_fixture(base)

        mutate(
            "sai mode",
            "agents/pm.md",
            lambda text: text.replace("mode: primary", "mode: subagent"),
            "mode phải là 'primary'",
        )
        mutate(
            "thiếu description",
            "agents/o.md",
            lambda text: text.replace("description: fixture\n", ""),
            "thiếu 'description'",
        )
        mutate(
            "field cấm temperature",
            "agents/pm.md",
            lambda text: text.replace(
                "\n---\n\nnội dung", "\ntemperature: 0.2\n---\n\nnội dung"
            ),
            "không được khai 'temperature'",
        )
        mutate(
            "field cấm model",
            "agents/pm.md",
            lambda text: text.replace(
                "\n---\n\nnội dung", "\nmodel: x\n---\n\nnội dung"
            ),
            "không được khai 'model'",
        )
        mutate(
            "ref gãy",
            "references/factory-workflow.md",
            lambda text: text + "\nreferences/khong-ton-tai.md\n",
            "không tồn tại",
        )
        mutate(
            "count README lệch",
            "README.md",
            lambda text: text.replace("`agents/` (5)", "`agents/` (99)"),
            "nhưng thực tế có",
        )
        mutate(
            "cờ bị cấm",
            OPENCODE_REF,
            lambda text: text
            + '\n```bash\nopencode run --auto --agent x --title t '
            '--format json "x"\n```\n',
            "cờ bị cấm",
        )
        mutate(
            "cờ ngoài allowlist",
            OPENCODE_REF,
            lambda text: text
            + '\n```bash\nopencode run --agent x --bogus y --title t '
            '--format json "x"\n```\n',
            "cờ ngoài allowlist",
        )
        mutate(
            "API POST",
            OPENCODE_REF,
            lambda text: text.replace("opencode api get", "opencode api post"),
            "sai path/flags",
        )
        mutate(
            "API cờ cấm",
            OPENCODE_REF,
            lambda text: text + "\nopencode api get /api/session/x --server\n",
            "API lookup chứa cụm bị cấm",
        )
        mutate(
            "construct background",
            "skills/factory-handoff/SKILL.md",
            lambda text: text + '\n> "<log-path>" 2>&1 &\n',
            "cụm cấm",
        )

        expect_pass(
            "OpenCode ref đổi sang văn xuôi thường",
            OPENCODE_REF,
            "Mô tả tự do, không có lệnh hay heading cố định.\n",
        )
        expect_pass(
            "factory-workflow đổi sang văn xuôi thường",
            "references/factory-workflow.md",
            "Văn xuôi tự do, không có ví dụ canned.\n",
        )
        expect_pass(
            "handoff SKILL đổi sang văn xuôi thường",
            "skills/factory-handoff/SKILL.md",
            "Văn xuôi tự do, không có heading bắt buộc.\n",
        )
    finally:
        shutil.rmtree(base, ignore_errors=True)

    if problems:
        return False, problems
    return True, []


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Kiểm cấu trúc tối thiểu của kit."
    )
    parser.add_argument(
        "--root",
        default=".",
        help="Gốc repo để kiểm (mặc định: thư mục hiện tại).",
    )
    parser.add_argument(
        "--only",
        choices=ALL_GROUPS + ("all",),
        help="Chỉ kiểm một nhóm (hoặc 'all').",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Tự kiểm checker bằng fixture.",
    )
    args = parser.parse_args(argv)

    if args.self_test:
        ok, problems = self_test()
        if not ok:
            for problem in problems:
                print(f"[kit-check] self-test: {problem}", file=sys.stderr)
            return 1
        print("[kit-check] self-test pass")
        return 0

    group = args.only or "all"
    errors = check(args.root, group)
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print(f"[kit-check] pass — nhóm {group}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
