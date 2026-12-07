#!/usr/bin/env python3
"""factory-check — validator tĩnh cho gói `factory/`.

Chỉ dùng Python 3 stdlib. Không network. Deterministic.
Chỉ đọc cây được trỏ bởi `--root`; không mở phiên, không gọi runtime.

    python3 factory-check.py --root factory
    python3 factory-check.py --root factory --group agents
    python3 factory-check.py --self-test
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

ALL_GROUPS = (
    "tree",
    "agents",
    "skills",
    "links",
    "ids",
    "brief",
    "evidence",
    "digest",
    "safety",
    "safety-code",
    "fixtures",
)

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

SKILL_DIRS = (
    "factory-direction",
    "factory-create-orders",
    "factory-progress",
    "factory-handoff",
    "factory-verify-session",
    "factory-check-manual-evidence",
    "factory-discuss",
    "factory-task-lifecycle",
    "factory-re-verify-loop",
    "factory-plan-custom",
    "factory-test-driven-development",
    "factory-incremental-implementation",
    "factory-code-review-and-quality",
)

REQUIRED_FILES = [
    "factory-readme.md",
    "factory-agents/factory-ori.md",
    "factory-agents/factory-rei.md",
    "factory-agents/factory-bard.md",
    "factory-agents/factory-jack.md",
    "factory-agents/factory-developer.md",
    "factory-agents/factory-planner.md",
    "factory-agents/factory-impl-reviewer.md",
    "factory-agents/factory-test-engineer.md",
    "factory-agents/factory-code-reviewer.md",
    "factory-agents/factory-security-auditor.md",
    "factory-references/factory-workflow.md",
    "factory-references/factory-stages.md",
    "factory-references/factory-harness.md",
    "factory-references/factory-discuss.md",
    "factory-references/factory-evidence.md",
    "factory-references/factory-sessions.md",
    "factory-references/factory-test-runs.md",
    "factory-references/factory-context-loading.md",
    "factory-references/factory-report-output.md",
    "factory-references/factory-testing.md",
    "factory-references/factory-security-checklist.md",
    "factory-references/factory-accessibility-checklist.md",
    "factory-references/factory-ui-method.md",
    "factory-references/factory-scenario-method.md",
    "factory-references/factory-methods.md",
    "factory-templates/factory-direction-template.md",
    "factory-templates/factory-order-template.md",
    "factory-templates/factory-ui-handover-template.md",
    "factory-templates/factory-scenario-template.md",
    "factory-skills/factory-direction/SKILL.md",
    "factory-skills/factory-create-orders/SKILL.md",
    "factory-skills/factory-progress/SKILL.md",
    "factory-skills/factory-handoff/SKILL.md",
    "factory-skills/factory-handoff/factory-assets/factory-stage-brief-template.txt",
    "factory-skills/factory-handoff/factory-references/factory-opencode-adapter.md",
    "factory-skills/factory-handoff/factory-scripts/factory-handoff.py",
    "factory-skills/factory-handoff/factory-scripts/factory-opencode-dispatch.py",
    "factory-skills/factory-handoff/factory-scripts/factory-prepare-stage-brief-data.py",
    "factory-skills/factory-handoff/factory-scripts/factory-render-stage-brief.py",
    "factory-skills/factory-verify-session/SKILL.md",
    "factory-skills/factory-check-manual-evidence/SKILL.md",
    "factory-skills/factory-discuss/SKILL.md",
    "factory-skills/factory-task-lifecycle/SKILL.md",
    "factory-skills/factory-re-verify-loop/SKILL.md",
    "factory-skills/factory-plan-custom/SKILL.md",
    "factory-skills/factory-plan-custom/plan-template.md",
    "factory-skills/factory-test-driven-development/SKILL.md",
    "factory-skills/factory-incremental-implementation/SKILL.md",
    "factory-skills/factory-code-review-and-quality/SKILL.md",
    "factory-scripts/factory-check.py",
    "factory-scripts/factory-evidence.py",
    "factory-scripts/factory-sessions.py",
    "factory-scripts/factory-test-runs.py",
    "factory-profiles/factory-opencode.jsonc",
    "factory-profiles/factory-opencode-min.jsonc",
    "factory-profiles/factory-profiles.md",
    "factory-profiles/factory-agents-install.md",
    "factory-scripts/factory-install-check.py",
    "factory-tests/test_factory_install_check.py",
]

ALLOWED_TOP = {
    "factory-readme.md",
    "factory-agents",
    "factory-references",
    "factory-templates",
    "factory-skills",
    "factory-scripts",
    "factory-tests",
    "factory-fixtures",
    "factory-profiles",
    "factory-walkthrough",
}

SKIP_SCAN_DIRS = {"factory-fixtures", "factory-tests", "factory-scripts", "__pycache__"}

OLD_AGENT_RE = re.compile(
    r"(?<!factory-)\b(ori|rei|bard|jack|developer|planner|impl-reviewer"
    r"|test-engineer|code-reviewer|security-auditor)\b"
)
OLD_SKILL_RE = re.compile(
    r"(?<!factory-)\b(task-lifecycle|re-verify-loop|plan-custom"
    r"|test-driven-development|incremental-implementation"
    r"|code-review-and-quality)\b"
)
TMS_RE = re.compile(
    r"\b(task_get|task_update|decision_record|decision_list|thread_create"
    r"|thread_get|thread_list|thread_update|comment_create|comment_set_status)\b"
)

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

APPROVAL_HEADING = "## Trạng thái duyệt"
BRIEF_KEYS = {
    "artifact_root",
    "order",
    "stage",
    "dispatch_ref",
    "route",
    "gate",
    "gate_owner",
    "agent",
    "workspace",
    "state",
    "direction",
    "order_file",
    "artifacts",
    "task_thread",
    "scope",
    "done_when",
    "context",
}
PLACEHOLDER_RE = re.compile(r"\{\{([A-Za-z_][A-Za-z0-9_]*)\}\}")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
ORDER_HEADINGS = (
    "## 2. Mục tiêu",
    "## 3. Phạm vi",
    "## 5. Kết quả / tiêu chí nghiệm thu",
    "## 6. Tham chiếu UI/scenario",
    "## 7. Repo",
)


# ---------------------------------------------------------------------------
# Fixture tree used by tests, `--self-test`, and the on-disk fixtures group.
# ---------------------------------------------------------------------------


def _agent(mode: str) -> str:
    return f"---\ndescription: fixture agent\nmode: {mode}\n---\n\n# Fixture agent\n"


def _skill(name: str) -> str:
    return f"---\nname: {name}\ndescription: fixture skill\n---\n\n# {name}\n"


def _stub(text: str = "Nội dung fixture.\n") -> str:
    return text


def write_fixture_tree(root: Path) -> None:
    """Create a minimal valid tree that satisfies every check group."""
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)

    def put(rel: str, text: str) -> None:
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    put("factory-readme.md", "# Factory fixture\n\nMô tả gói.\n")

    for name, mode in AGENT_MODES.items():
        put(f"factory-agents/{name}.md", _agent(mode))

    reference_text = {
        "factory-workflow.md": (
            "# Workflow\n\nCửa dùng `## Trạng thái duyệt`. Digest bằng sha256, sort path.\n"
        ),
        "factory-stages.md": "# Stages\n\nGĐ1 GĐ2 GĐ3 direct.\n",
        "factory-harness.md": "# Harness\n\nopen identify inspect.\n",
        "factory-discuss.md": "# Discuss\n\nChat trực tiếp.\n",
        "factory-evidence.md": (
            "factory-evidence/v1 — chỉ gates, history, references. "
            "Không có runs, không nested.\n"
        ),
        "factory-sessions.md": "factory-sessions/v1 — chỉ subagents.\n",
        "factory-test-runs.md": (
            "factory-test-runs/v1 — config, check, write, fingerprint, scope.\n"
        ),
        "factory-context-loading.md": "# Context\n\nĐọc index của repo.\n",
        "factory-report-output.md": "# Report\n\nGhi theo artifact_root.\n",
        "factory-testing.md": "# Testing\n\nLayer, Classicist.\n",
        "factory-security-checklist.md": "# Security\n\nOWASP.\n",
        "factory-accessibility-checklist.md": "# Accessibility\n\nWCAG.\n",
        "factory-ui-method.md": "# UI\n\nComponent, layout.\n",
        "factory-scenario-method.md": "# Scenario\n\nGiven When Then.\n",
        "factory-methods.md": "# Methods\n\nDebug, API design.\n",
    }
    for name, text in reference_text.items():
        put(f"factory-references/{name}", text)

    put(
        "factory-templates/factory-direction-template.md",
        "# Direction\n\n"
        + "\n\n".join(f"## {n}." for n in range(1, 10))
        + "\n\n## 6. Route đề xuất\n\ngates:\n"
        + "\n\n## 7. Quyết định của người dùng\n\n"
        "approved_by: người làm\napproval_source: direct-session\n",
    )
    put(
        "factory-templates/factory-order-template.md",
        "# Order\n\n" + "\n\n".join(ORDER_HEADINGS) + "\n",
    )
    put(
        "factory-templates/factory-ui-handover-template.md",
        f"# Handover\n\n{APPROVAL_HEADING}\n\nstatus: awaiting-approval\n",
    )
    put(
        "factory-templates/factory-scenario-template.md",
        f"# Scenario\n\n{APPROVAL_HEADING}\n\nstatus: awaiting-approval\n",
    )

    for name in SKILL_DIRS:
        put(f"factory-skills/{name}/SKILL.md", _skill(name))

    put(
        "factory-skills/factory-plan-custom/plan-template.md",
        "# Plan template\n",
    )
    put(
        "factory-skills/factory-handoff/factory-assets/factory-stage-brief-template.txt",
        "".join(f"{key}: {{{{{key}}}}}\n" for key in sorted(BRIEF_KEYS)),
    )
    put(
        "factory-skills/factory-handoff/SKILL.md",
        _skill("factory-handoff")
        + "\nfactory-skills/factory-handoff/factory-assets/factory-stage-brief-template.txt\n",
    )
    put(
        "factory-skills/factory-handoff/factory-references/factory-opencode-adapter.md",
        "# Adapter\n\nopen identify inspect.\n"
        "factory-skills/factory-handoff/factory-scripts/factory-opencode-dispatch.py\n",
    )
    put(
        "factory-skills/factory-handoff/factory-scripts/factory-handoff.py",
        'ORDER_RE = re.compile(r"^order-([0-9]{2})-[a-z0-9-]+$")\n'
        'REF_RE = re.compile(r"^d-([0-9]{2})-(gd1|gd2|gd3|direct)-([a-z0-9]{8})$")\n'
        "MAX_BYTES = 2 * 1024\n"
        'STAGE_TOKENS = {"GĐ1": "gd1"}\n',
    )
    put(
        "factory-skills/factory-handoff/factory-scripts/factory-opencode-dispatch.py",
        'SESSION_RE = re.compile(r"^ses_[A-Za-z0-9]+$")\n',
    )
    put(
        "factory-skills/factory-handoff/factory-scripts/factory-prepare-stage-brief-data.py",
        'STAGES = {"GĐ1": "gd1", "GĐ2": "gd2", "GĐ3": "gd3", "direct": "direct"}\n'
        'DISPATCH_RE = re.compile(r"^d-([0-9]{2})-(gd1|gd2|gd3|direct)-([a-z0-9]{8})$")\n'
        'ORDER_RE = re.compile(r"^order-([0-9]{2})-[a-z0-9-]+$")\n'
        'gate_owner = ""\n',
    )
    put(
        "factory-skills/factory-handoff/factory-scripts/factory-render-stage-brief.py",
        'PLACEHOLDER_RE = re.compile(r"\\{\\{([A-Za-z_][A-Za-z0-9_]*)\\}\\}")\n',
    )

    put("factory-scripts/factory-check.py", '"""Factory validator fixture."""\n')
    put(
        "factory-scripts/factory-evidence.py",
        'SCHEMA = "factory-evidence/v1"\n',
    )
    put(
        "factory-scripts/factory-sessions.py",
        'SCHEMA = "factory-sessions/v1"\n',
    )
    put(
        "factory-scripts/factory-test-runs.py",
        'SCHEMA = "factory-test-runs/v1"\n',
    )

    put("factory-profiles/factory-opencode.jsonc", '{"default_agent": "factory-ori"}\n')
    put("factory-profiles/factory-opencode-min.jsonc", '{"default_agent": "factory-ori"}\n')
    put("factory-profiles/factory-profiles.md", "# Profiles\n\nChỉ nạp cây Factory.\n")
    put("factory-profiles/factory-agents-install.md", "# Install\n\nCài agent Markdown.\n")
    put("factory-scripts/factory-install-check.py", '"""Install check fixture."""\n')
    put("factory-tests/test_factory_install_check.py", "# fixture test\n")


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


def check_tree(root: Path):
    errors = []
    for rel in REQUIRED_FILES:
        if not (root / rel).is_file():
            errors.append(f"[factory-check] tree: thiếu file bắt buộc: {rel}")
    allowed = set(REQUIRED_FILES)
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        if "__pycache__" in rel.parts or path.suffix == ".pyc":
            continue
        if rel.parts[0] not in ALLOWED_TOP:
            errors.append(f"[factory-check] tree: file lạ ngoài allowlist: {rel.as_posix()}")
            continue
        if rel.as_posix() in allowed:
            continue
        if rel.parts[0] in ("factory-tests", "factory-fixtures", "factory-walkthrough"):
            continue
        if "factory-tests" in rel.parts or rel.name == ".gitkeep":
            continue
        errors.append(f"[factory-check] tree: file không có trong allowlist: {rel.as_posix()}")
    return errors


def check_agents(root: Path):
    errors = []
    agent_dir = root / "factory-agents"
    if not agent_dir.is_dir():
        return ["[factory-check] agents: thiếu thư mục factory-agents"]
    found = sorted(p.stem for p in agent_dir.glob("*.md"))
    if found != sorted(AGENT_MODES):
        errors.append(
            f"[factory-check] agents: cần đúng 10 agent {sorted(AGENT_MODES)}, "
            f"đang có {found}"
        )
    for path in sorted(agent_dir.glob("*.md")):
        if not path.stem.startswith("factory-"):
            errors.append(f"[factory-check] agents: tên file phải bắt đầu factory-: {path.name}")
        meta = parse_frontmatter(read(path))
        if meta is None:
            errors.append(f"[factory-check] agents: {path.name} thiếu frontmatter")
            continue
        if not meta.get("description"):
            errors.append(f"[factory-check] agents: {path.name} thiếu 'description'")
        if "mode" not in meta:
            errors.append(f"[factory-check] agents: {path.name} thiếu 'mode'")
        expected = AGENT_MODES.get(path.stem)
        if expected and meta.get("mode") != expected:
            errors.append(
                f"[factory-check] agents: mode của {path.name} phải là '{expected}', "
                f"đang là '{meta.get('mode')}'"
            )
        for field in ("model", "temperature", "tools", "prompt", "maxSteps"):
            if field in meta:
                errors.append(
                    f"[factory-check] agents: {path.name} không được khai '{field}'"
                )
    return errors


def check_skills(root: Path):
    errors = []
    base = root / "factory-skills"
    if not base.is_dir():
        return ["[factory-check] skills: thiếu thư mục factory-skills"]
    names = []
    dirs = sorted(p for p in base.iterdir() if p.is_dir())
    for directory in dirs:
        skill = directory / "SKILL.md"
        if not skill.is_file():
            errors.append(f"[factory-check] skills: {directory.name} thiếu SKILL.md")
            continue
        meta = parse_frontmatter(read(skill))
        if meta is None:
            errors.append(f"[factory-check] skills: {directory.name}/SKILL.md thiếu frontmatter")
            continue
        name = meta.get("name", "").strip()
        if not name:
            errors.append(f"[factory-check] skills: {directory.name}/SKILL.md thiếu 'name'")
            continue
        if name != directory.name:
            errors.append(
                f"[factory-check] skills: name '{name}' không khớp thư mục '{directory.name}'"
            )
        if not name.startswith("factory-"):
            errors.append(f"[factory-check] skills: ID phải bắt đầu factory-: {name}")
        if name in ("task-lifecycle", "re-verify-loop", "plan-custom",
                    "test-driven-development", "incremental-implementation",
                    "code-review-and-quality"):
            errors.append(f"[factory-check] skills: còn ID cũ: {name}")
        names.append(name)
    duplicates = sorted({name for name in names if names.count(name) > 1})
    if duplicates:
        errors.append(f"[factory-check] skills: trùng ID trong gói: {duplicates}")
    expected = set(SKILL_DIRS)
    if set(p.name for p in dirs) != expected:
        missing = sorted(expected - set(p.name for p in dirs))
        extra = sorted(set(p.name for p in dirs) - expected)
        errors.append(f"[factory-check] skills: thiếu {missing} / thừa {extra}")
    return errors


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


def check_ids(root: Path):
    errors = []
    for path, rel in iter_operational(root):
        text = read(path)
        if "jack-gpt" in text:
            errors.append(f"[factory-check] ids: {rel} còn 'jack-gpt'")
        for match in OLD_AGENT_RE.finditer(text):
            errors.append(
                f"[factory-check] ids: {rel} còn ID agent cũ: '{match.group(1)}'"
            )
        for match in OLD_SKILL_RE.finditer(text):
            errors.append(
                f"[factory-check] ids: {rel} còn ID skill cũ: '{match.group(1)}'"
            )
        for match in TMS_RE.finditer(text):
            errors.append(
                f"[factory-check] ids: {rel} còn phụ thuộc TMS: '{match.group(1)}'"
            )
    return errors


def check_brief(root: Path):
    errors = []
    order = root / "factory-templates" / "factory-order-template.md"
    if order.is_file():
        text = read(order)
        for heading in ORDER_HEADINGS:
            if heading not in text:
                errors.append(f"[factory-check] brief: order template thiếu heading '{heading}'")
    else:
        errors.append("[factory-check] brief: thiếu order template")

    template = (
        root
        / "factory-skills"
        / "factory-handoff"
        / "factory-assets"
        / "factory-stage-brief-template.txt"
    )
    if template.is_file():
        found = set(PLACEHOLDER_RE.findall(read(template)))
        if found != BRIEF_KEYS:
            errors.append(
                f"[factory-check] brief: placeholder Stage Brief lệch output key; "
                f"thiếu {sorted(BRIEF_KEYS - found)}, thừa {sorted(found - BRIEF_KEYS)}"
            )
    else:
        errors.append("[factory-check] brief: thiếu stage brief template")

    prepare = (
        root
        / "factory-skills"
        / "factory-handoff"
        / "factory-scripts"
        / "factory-prepare-stage-brief-data.py"
    )
    if prepare.is_file():
        text = read(prepare)
        for token in ("STAGES", "DISPATCH_RE", "ORDER_RE", "gate_owner"):
            if token not in text:
                errors.append(f"[factory-check] brief: prepare script thiếu '{token}'")
    else:
        errors.append("[factory-check] brief: thiếu prepare script")

    handoff = (
        root
        / "factory-skills"
        / "factory-handoff"
        / "factory-scripts"
        / "factory-handoff.py"
    )
    if handoff.is_file():
        text = read(handoff)
        for token in ("ORDER_RE", "REF_RE", "MAX_BYTES", "STAGE_TOKENS"):
            if token not in text:
                errors.append(f"[factory-check] brief: handoff script thiếu '{token}'")
    else:
        errors.append("[factory-check] brief: thiếu handoff script")

    handoff_skill = root / "factory-skills" / "factory-handoff" / "SKILL.md"
    if handoff_skill.is_file():
        text = read(handoff_skill)
        brief_at = text.find("Ghi Stage Brief chính thức")
        adapter_at = text.find("Kiểm Adapter")
        if brief_at != -1 and adapter_at != -1 and brief_at > adapter_at:
            errors.append(
                "[factory-check] brief: phải tạo Stage Brief trước khi kiểm Adapter"
            )
        template_rel = "factory-skills/factory-handoff/factory-assets/factory-stage-brief-template.txt"
        if template_rel not in text:
            errors.append("[factory-check] brief: SKILL thiếu đường dẫn template đúng")
        elif not (root / template_rel).is_file():
            errors.append("[factory-check] brief: template trong SKILL không tồn tại")
        adapter_rel = "factory-skills/factory-handoff/factory-scripts/factory-opencode-dispatch.py"
        adapter_doc = root / "factory-skills/factory-handoff/factory-references/factory-opencode-adapter.md"
        if adapter_doc.is_file() and adapter_rel not in read(adapter_doc):
            errors.append("[factory-check] brief: Adapter doc thiếu đường dẫn script đúng")

    direction = root / "factory-templates" / "factory-direction-template.md"
    if direction.is_file():
        text = read(direction)
        for number in range(1, 10):
            heading = f"## {number}."
            if heading not in text:
                errors.append(f"[factory-check] brief: direction template thiếu '{heading}'")
        if "Route đề xuất" not in text:
            errors.append("[factory-check] brief: direction template thiếu route")
        if "gates:" not in text:
            errors.append("[factory-check] brief: direction template thiếu gates")
    else:
        errors.append("[factory-check] brief: thiếu direction template")
    return errors


def check_evidence(root: Path):
    errors = []
    for name, marker in (
        ("factory-evidence.md", "factory-evidence/v1"),
        ("factory-sessions.md", "factory-sessions/v1"),
        ("factory-test-runs.md", "factory-test-runs/v1"),
    ):
        path = root / "factory-references" / name
        if not path.is_file():
            errors.append(f"[factory-check] evidence: thiếu {name}")
            continue
        if marker not in read(path):
            errors.append(f"[factory-check] evidence: {name} thiếu schema '{marker}'")

    evidence_doc = root / "factory-references" / "factory-evidence.md"
    if evidence_doc.is_file():
        text = read(evidence_doc)
        for key in ("gates", "history", "references"):
            if key not in text:
                errors.append(f"[factory-check] evidence: factory-evidence.md thiếu '{key}'")
        if "nested" in text and "không nested" not in text.lower():
            errors.append("[factory-check] evidence: evidence không được có 'nested'")

    for name in ("factory-evidence.py", "factory-sessions.py", "factory-test-runs.py"):
        if not (root / "factory-scripts" / name).is_file():
            errors.append(f"[factory-check] evidence: thiếu script {name}")

    fixture = root / "factory-fixtures"
    samples = {
        "evidence-valid.json": ({"schema", "order", "revision", "gates", "history", "references"}, None),
        "sessions-valid.json": ({"schema", "order", "subagents"}, None),
        "test-runs-valid.json": ({"schema", "order", "config", "runs", "last"}, None),
    }
    for name, (keys, forbidden) in samples.items():
        path = fixture / name
        if not path.is_file():
            continue
        try:
            data = json.loads(read(path))
        except json.JSONDecodeError:
            errors.append(f"[factory-check] evidence: {name} không phải JSON")
            continue
        missing = keys - set(data)
        if missing:
            errors.append(f"[factory-check] evidence: {name} thiếu khoá {sorted(missing)}")
        if forbidden:
            extra = forbidden & set(data)
            if extra:
                errors.append(f"[factory-check] evidence: {name} có khoá cấm {sorted(extra)}")
        if name == "test-runs-valid.json":
            required_config = {"fingerprint_paths", "exclude", "full_suite", "scope_rule"}
            config = data.get("config", {})
            if not isinstance(config, dict) or required_config - set(config):
                errors.append(
                    "[factory-check] evidence: test-runs-valid.config thiếu khoá "
                    f"{sorted(required_config)}"
                )

    state = fixture / "state-valid.md"
    if state.is_file():
        text = read(state)
        match = re.search(r"agent_map:\s*\{([^}]*)\}", text)
        if not match:
            errors.append("[factory-check] evidence: state-valid thiếu agent_map")
        else:
            for item in match.group(1).split(","):
                _, _, value = item.partition(":")
                value = value.strip()
                if value and not value.startswith("factory-"):
                    errors.append(
                        f"[factory-check] evidence: state-valid agent_map dùng ID cũ: {value}"
                    )
        gate_match = re.search(r"tech:\s*([^,}\n]+)", text)
        if gate_match and gate_match.group(1).strip() != "factory-ori":
            errors.append(
                "[factory-check] evidence: state-valid gates.tech phải là factory-ori"
            )
        expected_assurance = {
            "ui": "self-attested",
            "scenario": "self-attested",
            "tech": "lifecycle-gates",
            "direct": "human-direct",
        }
        for line in text.splitlines():
            if not line.strip().startswith("|"):
                continue
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if len(cells) < 4:
                continue
            gate = cells[0]
            if gate in expected_assurance and cells[3] != expected_assurance[gate]:
                errors.append(
                    f"[factory-check] evidence: state-valid gate {gate} "
                    f"phải có assurance {expected_assurance[gate]}"
                )
    return errors


def h2_headings(text: str):
    headings = []
    in_fence = False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence and stripped.startswith("## "):
            headings.append(stripped)
    return headings


def check_digest(root: Path):
    errors = []
    for rel in (
        "factory-templates/factory-ui-handover-template.md",
        "factory-templates/factory-scenario-template.md",
    ):
        path = root / rel
        if not path.is_file():
            errors.append(f"[factory-check] digest: thiếu {rel}")
            continue
        lines = [line.strip() for line in read(path).splitlines()]
        count = sum(1 for line in lines if line == APPROVAL_HEADING)
        if count != 1:
            errors.append(
                f"[factory-check] digest: {rel} phải có đúng một heading "
                f"'{APPROVAL_HEADING}', đang có {count}"
            )
        if any(line.startswith("## ") and "Trạng thái duyệt" in line
               and line != APPROVAL_HEADING for line in lines):
            errors.append(f"[factory-check] digest: {rel} còn heading duyệt dạng khác")
        headings = h2_headings(read(path))
        if not headings or headings[-1] != APPROVAL_HEADING:
            errors.append(
                f"[factory-check] digest: {rel} phải đặt '{APPROVAL_HEADING}' "
                f"là H2 cuối, sau block chỉ còn whitespace"
            )

    workflow = root / "factory-references" / "factory-workflow.md"
    if workflow.is_file():
        text = read(workflow)
        for token in (APPROVAL_HEADING, "sha256", "sort"):
            if token not in text:
                errors.append(f"[factory-check] digest: workflow thiếu '{token}'")

    handoff_skill = root / "factory-skills" / "factory-handoff" / "SKILL.md"
    if handoff_skill.is_file():
        text = read(handoff_skill)
        brief_at = text.find("Ghi Stage Brief chính thức")
        adapter_at = text.find("Kiểm Adapter")
        if brief_at != -1 and adapter_at != -1 and brief_at > adapter_at:
            errors.append(
                "[factory-check] brief: phải tạo Stage Brief trước khi kiểm Adapter"
            )
        template_rel = "factory-skills/factory-handoff/factory-assets/factory-stage-brief-template.txt"
        if template_rel not in text:
            errors.append("[factory-check] brief: SKILL thiếu đường dẫn template đúng")
        elif not (root / template_rel).is_file():
            errors.append("[factory-check] brief: template trong SKILL không tồn tại")
        adapter_rel = "factory-skills/factory-handoff/factory-scripts/factory-opencode-dispatch.py"
        adapter_doc = root / "factory-skills/factory-handoff/factory-references/factory-opencode-adapter.md"
        if adapter_doc.is_file() and adapter_rel not in read(adapter_doc):
            errors.append("[factory-check] brief: Adapter doc thiếu đường dẫn script đúng")

    bundle = root / "factory-fixtures" / "scn-bundle"
    if bundle.is_dir():
        for path in sorted(bundle.glob("*.md")):
            count = sum(
                1 for line in read(path).splitlines() if line.strip() == APPROVAL_HEADING
            )
            if count != 1:
                errors.append(
                    f"[factory-check] digest: {path.name} phải có đúng một "
                    f"'{APPROVAL_HEADING}', đang có {count}"
                )
            headings = h2_headings(read(path))
            if not headings or headings[-1] != APPROVAL_HEADING:
                errors.append(
                    f"[factory-check] digest: {path.name} phải đặt "
                    f"'{APPROVAL_HEADING}' là H2 cuối"
                )

    direction = root / "factory-templates" / "factory-direction-template.md"
    if direction.is_file():
        for line in read(direction).splitlines():
            if line.strip().startswith("session:"):
                errors.append(
                    "[factory-check] digest: CỬA 1 approval record không được có 'session'"
                )
    return errors


def check_safety_code(root: Path):
    import ast

    errors = []
    targets = []
    for directory in (
        root / "factory-scripts",
        root / "factory-skills" / "factory-handoff" / "factory-scripts",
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


FIXTURE_FILES = (
    "order-valid.md",
    "state-valid.md",
    "direction-valid.md",
    "scn-bundle",
    "manual-brief",
    "evidence-valid.json",
    "sessions-valid.json",
    "test-runs-valid.json",
    "valid-tree",
)

BROKEN_CASES = {
    "broken-link": "links:",
    "duplicate-skill-id": "skills:",
    "missing-agent": "tree: thiếu file bắt buộc",
    "old-agent-id": "ids:",
    "jack-gpt": "ids:",
    "tms-ref": "ids:",
    "dangerous-command": "safety:",
    "forbidden-flag": "safety:",
}


def _check_without_fixtures(root: Path):
    errors = []
    for group in ALL_GROUPS:
        if group == "fixtures":
            continue
        errors.extend(GROUP_CHECKS[group](root))
    return errors


def check_fixtures(root: Path):
    errors = []
    fixture = root / "factory-fixtures"
    base = fixture / "valid-tree"
    if not base.is_dir():
        return ["[factory-check] fixtures: thiếu valid-tree"]
    for name in FIXTURE_FILES:
        if not (fixture / name).exists():
            errors.append(f"[factory-check] fixtures: thiếu {name}")
    errors.extend(f"[factory-check] fixtures: valid-tree lỗi: {e}" for e in _check_without_fixtures(base))
    for name, needle in BROKEN_CASES.items():
        broken = fixture / name
        if not broken.is_dir():
            errors.append(f"[factory-check] fixtures: thiếu {name}/")
            continue
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "factory"
            shutil.copytree(base, target)
            _overlay(broken, target)
            got = _check_without_fixtures(target)
        if not any(needle in error for error in got):
            errors.append(
                f"[factory-check] fixtures: {name} không bị bắt bởi '{needle}' (got {got})"
            )
    return errors


def _overlay(source: Path, target: Path) -> None:
    remove = source / "_remove.txt"
    if remove.is_file():
        for line in read(remove).splitlines():
            rel = line.strip()
            if rel and not rel.startswith("#"):
                victim = target / rel
                if victim.exists():
                    victim.unlink()
    for path in source.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(source)
        if rel.name in ("README.md", "_remove.txt"):
            continue
        destination = target / rel
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(read(path), encoding="utf-8")


GROUP_CHECKS = {
    "tree": check_tree,
    "agents": check_agents,
    "skills": check_skills,
    "links": check_links,
    "ids": check_ids,
    "brief": check_brief,
    "evidence": check_evidence,
    "digest": check_digest,
    "safety": check_safety,
    "safety-code": check_safety_code,
    "fixtures": check_fixtures,
}


def check(root: Path, group: str = "all"):
    root = Path(root)
    groups = ALL_GROUPS if group == "all" else (group,)
    errors = []
    for name in groups:
        errors.extend(GROUP_CHECKS[name](root))
    return errors


# ---------------------------------------------------------------------------
# Self-test
# ---------------------------------------------------------------------------


def self_test():
    problems = []
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / "factory"
        write_fixture_tree(base)
        for sibling in ("factoryX", "factory-other"):
            directory = base.parent / sibling
            directory.mkdir(exist_ok=True)
            (directory / "a.md").write_text("x\n", encoding="utf-8")
        errors = _check_without_fixtures(base)
        if errors:
            problems.append(f"cây mẫu tốt vẫn báo lỗi: {errors}")

        def mutate(label, rel, transform, needle):
            target = base / rel
            original = read(target)
            target.write_text(transform(original), encoding="utf-8")
            got = _check_without_fixtures(base)
            target.write_text(original, encoding="utf-8")
            if not any(needle in error for error in got):
                problems.append(f"{label}: không bắt '{needle}' (got {got})")

        (base / "factory-references/factory-harness.md").unlink()
        if not any("tree: thiếu file" in e for e in _check_without_fixtures(base)):
            problems.append("thiếu file: không bị bắt")
        write_fixture_tree(base)

        mutate(
            "link hỏng",
            "factory-readme.md",
            lambda text: text + "\n[x](factory-references/khong-co.md)\n",
            "links:",
        )
        mutate(
            "link thoát sang factory-other",
            "factory-readme.md",
            lambda text: text + "\n[x](../factory-other/a.md)\n",
            "trỏ ra ngoài",
        )
        mutate(
            "link thoát sang factoryX",
            "factory-readme.md",
            lambda text: text + "\n[x](../factoryX/a.md)\n",
            "trỏ ra ngoài",
        )
        mutate(
            "agent sai mode",
            "factory-agents/factory-ori.md",
            lambda text: text.replace("mode: primary", "mode: subagent"),
            "agents: mode",
        )
        mutate(
            "agent field cấm",
            "factory-agents/factory-ori.md",
            lambda text: text.replace("mode: primary", "mode: primary\ntemperature: 1"),
            "không được khai 'temperature'",
        )
        mutate(
            "ID agent cũ",
            "factory-references/factory-workflow.md",
            lambda text: text + "\napproved_by = ori\n",
            "ids:",
        )
        mutate(
            "jack-gpt",
            "factory-templates/factory-order-template.md",
            lambda text: text + "\njack-gpt\n",
            "ids:",
        )
        mutate(
            "TMS",
            "factory-references/factory-discuss.md",
            lambda text: text + "\nthread_create\n",
            "ids:",
        )
        mutate(
            "trùng skill",
            "factory-skills/factory-progress/SKILL.md",
            lambda text: text.replace("name: factory-progress", "name: factory-direction"),
            "skills: trùng ID",
        )
        mutate(
            "brief thiếu placeholder",
            "factory-skills/factory-handoff/factory-assets/factory-stage-brief-template.txt",
            lambda text: text.replace("scope: {{scope}}\n", ""),
            "brief:",
        )
        mutate(
            "heading duyệt numbered",
            "factory-templates/factory-ui-handover-template.md",
            lambda text: text.replace("## Trạng thái duyệt", "## 7. Trạng thái duyệt"),
            "digest:",
        )
        mutate(
            "heading duyệt không phải H2 cuối",
            "factory-templates/factory-scenario-template.md",
            lambda text: text + "\n## Naming\n\nnội dung\n",
            "H2 cuối",
        )
        mutate(
            "cụm nguy hiểm",
            "factory-skills/factory-handoff/SKILL.md",
            lambda text: text + "\nsleep 2\n",
            "safety:",
        )
        mutate(
            "cờ bị cấm trong script",
            "factory-scripts/factory-test-runs.py",
            lambda text: text + '\nCMD = ["opencode", "run", "--continue"]\n',
            "safety-code:",
        )
        mutate(
            "cờ opencode run bị cấm",
            "factory-references/factory-workflow.md",
            lambda text: text
            + '\n```bash\nopencode run --agent factory-jack --continue '
            '--title t --format json "x"\n```\n',
            "cờ bị cấm",
        )
    return (not problems), problems


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main(argv=None):
    parser = argparse.ArgumentParser(description="Kiểm gói factory/ tĩnh.")
    parser.add_argument("--root", default="factory", help="gốc gói factory/")
    parser.add_argument("--group", choices=ALL_GROUPS + ("all",), default="all")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()

    if args.self_test:
        ok, problems = self_test()
        if not ok:
            for problem in problems:
                print(f"[factory-check] self-test: {problem}", file=sys.stderr)
            return 1
        print("[factory-check] self-test pass")
        return 0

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
