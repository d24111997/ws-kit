#!/usr/bin/env python3
"""kit-check — kiểm cấu trúc và nội dung tối thiểu của kit.

Chỉ dùng Python 3 stdlib, không network, deterministic.
Lỗi in `[kit-check] ...` ra stderr và exit 1.

Sáu nhóm kiểm:

- `structure`: file bắt buộc tồn tại, mỗi `skills/*/` có `SKILL.md`.
- `frontmatter`: agent và skill khai đúng field, không khai field cấm.
- `refs`: link markdown phân giải được, không trỏ ra ngoài kit.
- `docs`: README liệt kê đủ `docs/NN-*.md`, không còn số lượng cứng.
- `legacy`: 29 đường dẫn cũ không tồn tại, không file nào còn trỏ đường dẫn cũ.
- `factory`: gọi `factory/factory-scripts/factory-check.py --root factory`.
"""

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# ---------------------------------------------------------------------------
# Rule registry
# ---------------------------------------------------------------------------

GROUPS = ("structure", "frontmatter", "refs", "docs", "legacy", "factory")

REQUIRED_FILES = [
    "README.md", "LICENSE",
    "docs/00-workspace-conventions.md", "docs/01-base-install.md",
    "docs/02-headroom.md", "docs/03-opencode-config.md",
    "docs/04-secrets.md", "docs/05-docs-repo-setup.md",
    "docs/06-troubleshooting.md", "docs/07-task-store.md",
    "docs/08-factory.md", "docs/09-new-machine.md",
    "docs/examples/opencode.jsonc", "docs/examples/opencode-factory.jsonc",
    "docs-template/AGENTS.md",
    "agents/anna.md", "agents/liuliu.md",
    "references/workflow-stages.md", "references/scenario-template.md",
    "references/testing-strategy.md", "references/test-registry.md",
    "references/context-loading.md", "references/subagent-registry.md",
    "factory/factory-readme.md", "factory/factory-scripts/factory-check.py",
]

FORBIDDEN_PATHS = [
    # Agent (10)
    "agents/ori.md", "agents/rei.md", "agents/bard.md", "agents/jack.md",
    "agents/developer.md", "agents/planner.md", "agents/impl-reviewer.md",
    "agents/test-engineer.md", "agents/code-reviewer.md",
    "agents/security-auditor.md",
    # Skill Factory lõi (6)
    "skills/factory-direction", "skills/factory-create-orders",
    "skills/factory-progress", "skills/factory-handoff",
    "skills/factory-verify-session", "skills/factory-check-manual-evidence",
    # Skill generic trùng (6)
    "skills/task-lifecycle", "skills/re-verify-loop", "skills/plan-custom",
    "skills/test-driven-development", "skills/incremental-implementation",
    "skills/code-review-and-quality",
    # Reference (6)
    "references/factory-workflow.md", "references/factory-harness.md",
    "references/direction-template.md", "references/order-template.md",
    "references/ui-handover-template.md", "references/testing-patterns.md",
    # Root (1)
    "factory-readme.md",
]

LEGACY_TEXT_PATTERNS = (
    r"(?<![\w\-])agents/(ori|rei|bard|jack|developer|planner|impl-reviewer"
    r"|test-engineer|code-reviewer|security-auditor)\.md",
    r"(?<![\w\-])skills/(factory-direction|factory-create-orders"
    r"|factory-progress|factory-handoff|factory-verify-session"
    r"|factory-check-manual-evidence|task-lifecycle|re-verify-loop|plan-custom"
    r"|test-driven-development|incremental-implementation"
    r"|code-review-and-quality)(?![\w-])",
    r"(?<![\w\-])references/(factory-workflow|factory-harness"
    r"|direction-template|order-template|ui-handover-template"
    r"|testing-patterns)\.md",
    r"(?<![\w\-])factory-readme\.md",
    r"`(task-lifecycle|re-verify-loop|plan-custom|test-driven-development"
    r"|incremental-implementation|code-review-and-quality)`",
)

LEGACY_SCAN_GLOBS = (
    "README.md",
    "docs/**/*.md",
    "docs-template/**/*.md",
    "agents/*.md",
    "references/*.md",
    "skills/*/SKILL.md",
    "commands/*.md",
    "snippets/*.zsh",
    "scripts/*.py",
)

FRONTMATTER_FORBIDDEN_FIELDS = (
    "model", "temperature", "tools", "prompt", "maxSteps",
)
AGENT_MODES = {"primary", "subagent", "all"}

REF_SCAN_GLOBS = (
    "README.md",
    "docs/**/*.md",
    "docs-template/**/*.md",
    "agents/*.md",
    "references/*.md",
    "skills/*/SKILL.md",
    "commands/*.md",
)

COUNT_PATTERN = re.compile(r"`(agents|commands|references)/`\s*\((\d+)\)")
DOC_LINK_PATTERN = re.compile(r"`?(docs/\d\d-[A-Za-z0-9._-]+\.md)`?")
LINK_PATTERN = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def read_text(path):
    return path.read_text(encoding="utf-8", errors="replace")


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


def iter_scan(root, globs):
    """Sinh (path, rel) cho file khớp glob, bỏ trùng."""
    seen = set()
    for pattern in globs:
        for path in sorted(root.glob(pattern)):
            if not path.is_file():
                continue
            resolved = path.resolve()
            if resolved in seen:
                continue
            seen.add(resolved)
            yield path, path.relative_to(root).as_posix()


# ---------------------------------------------------------------------------
# Group checks
# ---------------------------------------------------------------------------


def check_structure(root):
    """File bắt buộc và SKILL.md cho mỗi thư mục skill."""
    errors = []
    for rel in REQUIRED_FILES:
        if not (root / rel).exists():
            errors.append(f"[kit-check] thiếu file bắt buộc: {rel}")
    skills_dir = root / "skills"
    if skills_dir.is_dir():
        for child in sorted(skills_dir.iterdir()):
            if child.is_dir() and not (child / "SKILL.md").exists():
                errors.append(
                    f"[kit-check] thiếu file bắt buộc: skills/{child.name}/SKILL.md"
                )
    return errors


def _check_agent_frontmatter(root, path, rel):
    errors = []
    meta = parse_frontmatter(read_text(path))
    if meta is None:
        return [f"[kit-check] {rel} thiếu frontmatter"]
    if not meta.get("description"):
        errors.append(f"[kit-check] {rel} thiếu 'description'")
    if meta.get("mode") not in AGENT_MODES:
        errors.append(
            f"[kit-check] {rel} mode phải thuộc {{primary, subagent, all}}"
        )
    for field in FRONTMATTER_FORBIDDEN_FIELDS:
        if field in meta:
            errors.append(f"[kit-check] {rel} không được khai '{field}'")
    return errors


def _check_skill_frontmatter(root, path, rel):
    errors = []
    meta = parse_frontmatter(read_text(path))
    if meta is None:
        return [f"[kit-check] {rel} thiếu frontmatter"]
    if meta.get("name") != path.parent.name:
        errors.append(f"[kit-check] {rel} name phải là '{path.parent.name}'")
    if not meta.get("description"):
        errors.append(f"[kit-check] {rel} thiếu 'description'")
    return errors


def check_frontmatter(root):
    """Frontmatter agent và skill đúng field."""
    errors = []
    agents_dir = root / "agents"
    if agents_dir.is_dir():
        for path in sorted(agents_dir.glob("*.md")):
            errors.extend(
                _check_agent_frontmatter(root, path, f"agents/{path.name}")
            )
    skills_dir = root / "skills"
    if skills_dir.is_dir():
        for path in sorted(skills_dir.glob("*/SKILL.md")):
            rel = f"skills/{path.parent.name}/SKILL.md"
            errors.extend(_check_skill_frontmatter(root, path, rel))
    return errors


def _strip_code(text):
    """Bỏ code fence và inline code để không quét link trong ví dụ."""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    return re.sub(r"`[^`\n]*`", "", text)


def _is_within(resolved, base):
    return resolved == base or base in resolved.parents


def check_refs(root):
    """Link markdown phân giải được, nằm trong kit."""
    root = Path(root)
    base = root.resolve()
    errors = []
    for path, rel in iter_scan(root, REF_SCAN_GLOBS):
        text = _strip_code(read_text(path))
        for raw in LINK_PATTERN.findall(text):
            target = raw.strip()
            if target.startswith("<") and target.endswith(">"):
                target = target[1:-1].strip()
            low = target.lower()
            if not target or target.startswith("#"):
                continue
            if low.startswith(("http://", "https://", "mailto:")):
                continue
            path_part = target.split("#", 1)[0]
            if not path_part:
                continue
            resolved = (path.parent / path_part).resolve()
            if not _is_within(resolved, base):
                errors.append(
                    f"[kit-check] {rel} liên kết trỏ ra ngoài: {target}"
                )
            elif not resolved.exists():
                errors.append(f"[kit-check] {rel} liên kết hỏng: {target}")
    return errors


def check_docs(root):
    """README liệt kê đủ docs/NN, không count cứng."""
    errors = []
    readme = root / "README.md"
    if not readme.exists():
        return errors
    text = read_text(readme)
    docs_dir = root / "docs"
    if docs_dir.is_dir():
        for path in sorted(docs_dir.glob("*.md")):
            rel = f"docs/{path.name}"
            if not re.fullmatch(r"docs/\d\d-.+\.md", rel):
                continue
            if rel not in text:
                errors.append(f"[kit-check] README thiếu: {rel}")
    for match in COUNT_PATTERN.finditer(text):
        errors.append(f"[kit-check] README còn count cứng: {match.group(0)}")
    return errors


def _under_forbidden(rel):
    return any(rel == p or rel.startswith(p + "/") for p in FORBIDDEN_PATHS)


def check_legacy(root):
    """Đường dẫn cũ không tồn tại và không được nhắc tới."""
    errors = []
    for rel in FORBIDDEN_PATHS:
        if (root / rel).exists():
            errors.append(f"[kit-check] file cũ còn tồn tại: {rel}")
    patterns = [re.compile(pattern) for pattern in LEGACY_TEXT_PATTERNS]
    self_path = Path(__file__).resolve()
    for path, rel in iter_scan(root, LEGACY_SCAN_GLOBS):
        if path.resolve() == self_path or _under_forbidden(rel):
            continue
        for lineno, line in enumerate(read_text(path).splitlines(), 1):
            hit = None
            for pattern in patterns:
                for match in pattern.finditer(line):
                    if line[:match.start()].endswith("factory/"):
                        continue
                    hit = match.group(0)
                    break
                if hit:
                    break
            if hit:
                errors.append(
                    f"[kit-check] {rel}:{lineno} còn trỏ '{hit}'"
                )
    return errors


def run_factory_check(root):
    """Gọi factory-check cho gói factory/."""
    script = root / "factory/factory-scripts/factory-check.py"
    if not script.exists():
        return [
            "[kit-check] thiếu file bắt buộc: "
            "factory/factory-scripts/factory-check.py"
        ]
    result = subprocess.run(
        [sys.executable, str(script), "--root", str(root / "factory")],
        cwd=str(root),
        capture_output=True,
        text=True,
    )
    if result.returncode == 0:
        return []
    errors = [
        line for line in result.stderr.splitlines()
        if line.startswith("[factory-check]")
    ]
    if not errors:
        errors = [f"[kit-check] factory-check lỗi: {result.stderr.strip()}"]
    return errors


GROUP_CHECKS = {
    "structure": check_structure,
    "frontmatter": check_frontmatter,
    "refs": check_refs,
    "docs": check_docs,
    "legacy": check_legacy,
    "factory": run_factory_check,
}


def check(root, group="all"):
    """Trả danh sách lỗi; rỗng nghĩa là pass."""
    root = Path(root)
    names = GROUPS if group == "all" else (group,)
    errors = []
    for name in names:
        errors.extend(GROUP_CHECKS[name](root))
    return errors


# ---------------------------------------------------------------------------
# Self-test — fixture tổng hợp, không đụng file thật
# ---------------------------------------------------------------------------

DOC_FILES = [
    rel for rel in REQUIRED_FILES
    if re.fullmatch(r"docs/\d\d-[A-Za-z0-9._-]+\.md", rel)
]


def _fixture_agent(mode):
    return (
        "---\n"
        "description: fixture agent\n"
        f"mode: {mode}\n"
        "---\n\n"
        "Thân agent fixture.\n"
    )


def _fixture_skill(name):
    return (
        "---\n"
        f"name: {name}\n"
        "description: fixture skill\n"
        "---\n\n"
        "Thân skill fixture.\n"
    )


def _write_fixture(root):
    """Dựng cây fixture tối thiểu, đủ REQUIRED_FILES."""
    def put(rel, text):
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    for rel in REQUIRED_FILES:
        put(rel, "nội dung fixture.\n")

    put("LICENSE", "MIT\n")
    put("agents/anna.md", _fixture_agent("primary"))
    put("agents/liuliu.md", _fixture_agent("subagent"))
    put("skills/demo/SKILL.md", _fixture_skill("demo"))
    put("factory/factory-readme.md", "Thân gói fixture, không link.\n")

    real_factory = (
        Path(__file__).resolve().parent.parent
        / "factory/factory-scripts/factory-check.py"
    )
    if real_factory.exists():
        shutil.copyfile(real_factory, root / "factory/factory-scripts/factory-check.py")

    readme = ["# Fixture kit", ""]
    for rel in DOC_FILES:
        readme.append(f"- {rel}")
    readme += ["", "Văn xuôi mô tả kit fixture.", ""]
    put("README.md", "\n".join(readme))


def self_test():
    """Tự kiểm checker bằng fixture xấu/tốt. Trả danh sách vấn đề (list); rỗng nghĩa là pass."""
    problems = []
    base = Path(tempfile.mkdtemp(prefix="kit-check-selftest-"))
    try:
        _write_fixture(base)

        if check(base, "all"):
            problems.append("ca 0 fixture tốt vẫn báo lỗi")

        def case_edit(n, rel, transform, expected, label):
            target = base / rel
            original = read_text(target)
            target.write_text(transform(original), encoding="utf-8")
            got = check(base, "all")
            target.write_text(original, encoding="utf-8")
            if not any(expected in err for err in got):
                problems.append(f"ca {n} {label}")

        def case_delete(n, rel, expected, label):
            target = base / rel
            original = read_text(target)
            target.unlink()
            got = check(base, "all")
            target.write_text(original, encoding="utf-8")
            if not any(expected in err for err in got):
                problems.append(f"ca {n} {label}")

        def case_write(n, rel, text, expected, label):
            target = base / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
            got = check(base, "all")
            target.unlink()
            if not any(expected in err for err in got):
                problems.append(f"ca {n} {label}")

        def case_pass(n, rel, transform, label):
            target = base / rel
            original = read_text(target)
            target.write_text(transform(original), encoding="utf-8")
            got = check(base, "all")
            target.write_text(original, encoding="utf-8")
            if got:
                problems.append(f"ca pass {n} {label}")

        case_delete(
            1, "docs/09-new-machine.md", "thiếu file bắt buộc",
            "xoá docs/09 không báo thiếu file",
        )
        case_edit(
            2, "agents/anna.md",
            lambda t: t.replace("description: fixture agent\n", ""),
            "thiếu 'description'", "xoá description không báo thiếu",
        )
        case_edit(
            3, "agents/anna.md",
            lambda t: t.replace("mode: primary\n", "mode: primary\nmodel: x\n"),
            "không được khai 'model'", "thêm model không báo cấm",
        )
        case_edit(
            4, "skills/demo/SKILL.md",
            lambda t: t.replace("name: demo\n", "name: khac\n"),
            "name phải là 'demo'", "đổi name skill không báo",
        )
        case_edit(
            5, "README.md",
            lambda t: t + "\n[x](docs/khong-co.md)\n",
            "liên kết hỏng", "link hỏng trong README không báo",
        )
        case_edit(
            6, "docs/00-workspace-conventions.md",
            lambda t: t + "\n[x](../../etc/passwd)\n",
            "trỏ ra ngoài", "link thoát root không báo",
        )
        case_write(
            7, "agents/jack.md", _fixture_agent("subagent"),
            "file cũ còn tồn tại", "tạo lại agents/jack.md không báo",
        )
        case_edit(
            8, "README.md",
            lambda t: t + "\nNạp `skills/plan-custom/SKILL.md` khi cần.\n",
            "còn trỏ", "README trỏ skills/plan-custom không báo",
        )
        case_edit(
            9, "docs/00-workspace-conventions.md",
            lambda t: t + "\nXem `references/testing-patterns.md`.\n",
            "còn trỏ", "docs/00 trỏ references/testing-patterns.md không báo",
        )
        case_edit(
            10, "README.md",
            lambda t: t + "\n`agents/` (3)\n",
            "count cứng", "count cứng trong README không báo",
        )
        case_edit(
            11, "README.md",
            lambda t: "\n".join(
                line for line in t.splitlines()
                if line.strip() != "- docs/08-factory.md"
            ),
            "README thiếu", "bỏ docs/08 khỏi README không báo",
        )
        case_edit(
            12, "factory/factory-readme.md",
            lambda t: t + "\n[x](../agents/ori.md)\n",
            "[factory-check]", "link ra ngoài factory/ không báo",
        )
        case_edit(
            13, "factory/factory-readme.md",
            lambda t: t + "\nChạy sleep 2 rồi kiểm.\n",
            "[factory-check]", "cụm cấm trong factory/ không báo",
        )
        case_edit(
            14, "agents/anna.md",
            lambda t: t.replace("mode: primary\n", "mode: wizard\n"),
            "agents/anna.md mode phải thuộc", "mode agent sai không báo",
        )
        case_edit(
            15, "skills/demo/SKILL.md",
            lambda t: t.replace("description: fixture skill\n", ""),
            "skills/demo/SKILL.md thiếu 'description'",
            "xoá description của skill không báo",
        )

        orphan_skill = base / "skills" / "khong-co-skill"
        orphan_skill.mkdir()
        try:
            got = check(base, "all")
        finally:
            orphan_skill.rmdir()
        if not any(
            "skills/khong-co-skill/SKILL.md" in err for err in got
        ):
            problems.append(
                "ca 16 thư mục skill thiếu SKILL.md không báo"
            )

        case_edit(
            17, "README.md",
            lambda t: t + "\n`\n\n[x](docs/khong-co.md)\n\n`\n",
            "liên kết hỏng",
            "backtick lẻ nuốt link thật",
        )
        case_edit(
            18, "docs/00-workspace-conventions.md",
            lambda t: t + "\nXem ./agents/jack.md.\n",
            "còn trỏ", "đường dẫn ./agents/... không báo",
        )
        case_edit(
            19, "docs/00-workspace-conventions.md",
            lambda t: t + "\nXem <clone-kit>/agents/ori.md.\n",
            "còn trỏ", "đường dẫn <clone-kit>/agents/... không báo",
        )
        case_edit(
            20, "README.md",
            lambda t: t + "\nNạp `skills/plan-custom` khi cần.\n",
            "còn trỏ", "`skills/plan-custom` không có / cuối không báo",
        )

        case_pass(
            1, "README.md",
            lambda t: t + "\nThêm một câu văn xuôi bình thường.\n",
            "đổi văn xuôi README bị báo lỗi",
        )
        case_pass(
            2, "docs/02-headroom.md",
            lambda t: "Nội dung mới, không link.\n",
            "đổi docs/02 bị báo lỗi",
        )
        case_pass(
            3, "references/testing-strategy.md",
            lambda t: "```bash\npytest -q\n```\n",
            "đổi code block testing-strategy bị báo lỗi",
        )
        case_pass(
            4, "skills/demo/SKILL.md",
            lambda t: t + "\nĐoạn thân mới, không link.\n",
            "đổi thân skill demo bị báo lỗi",
        )
        case_pass(
            5, "README.md",
            lambda t: t
            + "\nNạp `factory/factory-skills/factory-handoff/` khi chạy Factory.\n",
            "factory/factory-skills bị báo nhầm là skill cũ",
        )
        case_pass(
            6, "README.md",
            lambda t: t
            + "\nNạp `factory/factory-references/factory-workflow.md` khi cần.\n",
            "factory/factory-references bị báo nhầm là reference cũ",
        )
        case_pass(
            7, "README.md",
            lambda t: t + "\nTài liệu: `factory/agents/ori.md`.\n",
            "factory/agents/... bị báo nhầm dù có hậu lọc factory/",
        )
    finally:
        shutil.rmtree(base, ignore_errors=True)

    return problems


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Kiểm cấu trúc và nội dung tối thiểu của kit."
    )
    parser.add_argument("--root", default=".", help="Gốc repo (mặc định: hiện tại).")
    parser.add_argument(
        "--only", choices=GROUPS + ("all",), help="Chỉ kiểm một nhóm (hoặc 'all')."
    )
    parser.add_argument(
        "--self-test", action="store_true", help="Tự kiểm checker bằng fixture."
    )
    args = parser.parse_args(argv)

    if args.self_test:
        problems = self_test()
        if problems:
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
