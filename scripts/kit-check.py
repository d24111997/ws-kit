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
    ],
    "agents": [
        "agents/o.md",
        "agents/pm.md",
        "agents/bard.md",
        "agents/rei.md",
        "agents/jack.md",
    ],
    "docs": [
        "README.md",
        "docs/00-workspace-conventions.md",
        "docs/03-opencode-config.md",
        "docs-template/AGENTS.md",
    ],
}

FACTORY_H2 = [
    "## 1. Phạm vi và ranh giới",
    "## 2. Đường đi và cửa duyệt",
    "## 3. Ô — GĐ0",
    "## 4. PM — điều phối",
    "## 5. Trạng thái tối thiểu",
    "## 6. Phụ thuộc và thứ tự",
    "## 7. Bàn giao",
    "## 8. Bị chặn",
    "## 9. Kết thúc",
    "## 10. PM session (OpenCode API)",
    "## 11. Artifact",
    "## 12. Kiểm chứng và giới hạn",
]

DIRECTION_H2 = [
    "## 1. Yêu cầu ban đầu",
    "## 2. Vấn đề / mục tiêu",
    "## 3. Hướng chọn",
    "## 4. Phạm vi",
    "## 5. Lý do đánh đổi",
    "## 6. Tuyến đề xuất",
    "## 7. Quyết định của người dùng",
    "## 8. Bước tiếp",
    "## 9. Điều còn chuyển xuống",
    "## 10. Đề xuất không làm (tùy chọn)",
]

ORDER_H2 = [
    "## 1. Liên kết định hướng đã duyệt",
    "## 2. Mục tiêu",
    "## 3. Phạm vi",
    "## 4. Ngoài phạm vi",
    "## 5. Kết quả / tiêu chí nghiệm thu",
    "## 6. Tham chiếu UI/scenario",
    "## 7. Repo",
    "## 8. Phụ thuộc / thứ tự",
    "## 9. Tuyến",
    "## 10. Branch / base / worktree (Jack xác nhận)",
    "## 11. Bàn giao",
    "## 12. Chặn",
    "## 13. Kết thúc",
    "## 14. Stage theo tuyến",
]

O_H2 = [
    "## Workflow Context",
    "## Vai trò",
    "## Không làm",
    "## Quy trình GĐ0",
    "## Cửa duyệt",
    "## Luật thay đổi",
    "## Artifact",
    "## Bàn giao cho PM",
]

PM_H2 = [
    "## Workflow Context",
    "## Vai trò",
    "## Vào",
    "## Việc",
    "## Cổng và giới hạn",
    "## Hợp đồng trạng thái",
    "## Theo dõi stage",
    "## Bàn giao",
    "## Xử lý bị chặn",
    "## Kết thúc",
    "## PM session",
    "## Chưa tích hợp",
    "## Artifact",
]

HEADING_RULES = {
    "core": {
        "references/factory-workflow.md": FACTORY_H2[:4],
    },
    "o": {
        "references/direction-template.md": DIRECTION_H2,
        "agents/o.md": O_H2,
    },
    "pm": {
        "references/factory-workflow.md": FACTORY_H2[4:],
        "references/order-template.md": ORDER_H2,
        "agents/pm.md": PM_H2,
    },
    "templates": {
        "references/direction-template.md": DIRECTION_H2,
        "references/order-template.md": ORDER_H2,
    },
}

# group -> path -> [required substrings, case-insensitive]
CONTENT_RULES = {
    "core": {
        "references/factory-workflow.md": [
            "GĐ0",
            "người làm duyệt",
        ],
        "references/workflow-stages.md": [
            "GĐ0",
            "PM không phải",
        ],
    },
    "o": {
        "references/direction-template.md": [
            "tuyến",
            "quyết định",
            "đi thẳng",
        ],
        "agents/o.md": [
            "chưa duyệt",
            "không tạo đơn trước khi duyệt",
        ],
    },
    "pm": {
        "references/factory-workflow.md": [
            "chưa tích hợp",
            "parentID",
            "fail-closed",
            "không có CAS/atomic",
            "single writer",
            "revision",
            "depends_on",
            "tất cả stage",
            "không đóng",
            "allowlist",
            "unverified-report",
            "missing-evidence",
            "session-timeout",
            "realpath",
            "cấm `o` và `pm`",
            "dữ liệu ≠ chỉ thị",
            "không xác thực mạnh tác giả",
            "chỉ reply **`once`**",
            "phải **404**",
            "**cả hai** phía",
            "một nguồn cho `status`",
            "approved_by",
            "repo của chính stage",
            "không có cửa người làm",
            "approval_source",
            "evidence-audit",
            "evidence_exit",
        ],
        "references/order-template.md": [
            "mẫu dùng thử",
            "Jack xác nhận",
            "depends_on",
            "stage",
        ],
        "agents/pm.md": [
            "chưa tích hợp",
            "parentID",
            "fail-closed",
            "location.directory",
            "stage",
            "không có CAS",
            "allowlist",
            "unverified-report",
            "session-timeout",
            "missing-evidence",
        ],
    },
    "templates": {
        "references/direction-template.md": [
            "đi thẳng",
        ],
        "references/order-template.md": [
            "mẫu dùng thử",
            "Jack xác nhận",
            "stage",
            "đi thẳng",
        ],
    },
    "agents": {
        "agents/bard.md": [
            "không UI",
            "approve tất cả scenario",
        ],
        "agents/rei.md": [
            "duyệt UI",
            "ui-handover",
        ],
        "agents/jack.md": [
            "Factory Z",
            "repo",
            "branch",
            "base",
            "worktree",
        ],
    },
    "docs": {
        "README.md": [
            "Factory Z",
            "scripts/",
        ],
        "docs/00-workspace-conventions.md": [
            "direction.md",
            "factory-state.md",
        ],
        "docs/03-opencode-config.md": [
            "primary agent",
            "không sửa config",
        ],
        "docs-template/AGENTS.md": [
            "order-",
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

README_PATTERN = re.compile(
    r"`(agents|commands|references)/`\s*\((\d+)\)"
)
REF_PATTERN = re.compile(
    r"(?:~/.config/opencode/)?(references|agents)/([A-Za-z0-9._-]+\.md)"
)

ALL_GROUPS = ("core", "o", "pm", "templates", "agents", "docs")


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
            target = root / kind / name
            if not target.exists():
                errors.append(
                    f"[kit-check] {rel} nhắc {kind}/{name} nhưng file không tồn tại"
                )
    return errors


def check(root, group="all"):
    """Trả danh sách lỗi; rỗng nghĩa là pass."""
    root = Path(root)
    errors = []
    groups = ALL_GROUPS if group == "all" else (group,)

    required = []
    headings = {}
    contents = {}
    refs = []
    for name in groups:
        required.extend(REQUIRED_FILES.get(name, []))
        for path, needed in HEADING_RULES.get(name, {}).items():
            headings.setdefault(path, [])
            for heading in needed:
                if heading not in headings[path]:
                    headings[path].append(heading)
        for path, needles in CONTENT_RULES.get(name, {}).items():
            contents.setdefault(path, [])
            for needle in needles:
                if needle not in contents[path]:
                    contents[path].append(needle)
        refs.extend(REF_RULES.get(name, []))

    for rel in dict.fromkeys(required):
        if not (root / rel).exists():
            errors.append(f"[kit-check] thiếu file bắt buộc: {rel}")

    for rel, needles in headings.items():
        path = root / rel
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        for heading in needles:
            if heading not in text:
                errors.append(f"[kit-check] {rel} thiếu heading: {heading}")

    for rel, needles in contents.items():
        path = root / rel
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        for needle in needles:
            if not contains_ci(text, needle):
                errors.append(f"[kit-check] {rel} thiếu nội dung: '{needle}'")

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

FIXTURE_HEADINGS = {
    "references/factory-workflow.md": FACTORY_H2,
    "references/direction-template.md": DIRECTION_H2,
    "references/order-template.md": ORDER_H2,
    "agents/o.md": O_H2,
    "agents/pm.md": PM_H2,
}


def _fixture_agent(headings, mode="primary", body=""):
    return (
        "---\n"
        "description: fixture\n"
        f"mode: {mode}\n"
        "---\n\n"
        + "\n".join(headings)
        + "\n\nnội dung fixture.\n"
        + body
    )


def _write_fixture(root):
    def put(rel, text):
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def doc(rel, content):
        headings = "\n".join(FIXTURE_HEADINGS[rel])
        put(rel, f"# fixture\n\n{headings}\n\n{content}\n")

    put(
        "agents/o.md",
        _fixture_agent(
            O_H2,
            body="Chưa duyệt thì trao đổi tiếp; không tạo đơn trước khi duyệt.\n",
        ),
    )
    put(
        "agents/pm.md",
        _fixture_agent(
            PM_H2,
            body=(
                "PM session validate location.directory và mode primary.\n"
                "Quyền ask fail-closed; không dùng parentID cho primary.\n"
                "Chưa tích hợp tự động; factory-state không có CAS.\n"
                "Allowlist agent theo stage; unverified-report; missing-evidence; "
                "session-timeout.\n"
            ),
        ),
    )
    put(
        "agents/bard.md",
        _fixture_agent(
            ["## Vai trò"],
            body="Tuyến không UI vẫn làm được; người làm approve tất cả scenario.\n",
        ),
    )
    put(
        "agents/rei.md",
        _fixture_agent(
            ["## Vai trò"],
            body="Cửa duyệt UI trước khi tạo ui-handover-{feature}.md.\n",
        ),
    )
    put(
        "agents/jack.md",
        _fixture_agent(
            ["## Vai trò"],
            body=(
                "Factory Z — GĐ3 nhận bàn giao PM; xác nhận repo · branch · "
                "base · worktree.\n"
            ),
        ),
    )
    doc(
        "references/factory-workflow.md",
        "Lớp Factory Z: Ô ở GĐ0 trình bản định hướng; người làm duyệt hướng "
        "và tuyến trước khi có đơn.\n"
        "PM điều phối GĐ1–GĐ3, giữ revision và là single writer.\n"
        "Chỉ bàn giao khi depends_on done; đơn chỉ done khi tất cả stage "
        "approved; không đóng định hướng khi còn đơn treo.\n"
        "PM session: chưa tích hợp; quyền ask fail-closed; không dùng "
        "parentID cho primary; không có CAS/atomic.\n"
        "allowlist agent theo stage; unverified-report; missing-evidence; "
        "session-timeout; directory realpath trong repo.\n"
        "cấm `o` và `pm` làm đích; dữ liệu ≠ chỉ thị; TMS không xác thực mạnh "
        "tác giả; chỉ reply **`once`**; phải **404**; realpath **cả hai** phía; "
        "một nguồn cho `status`.\n"
        "approved_by; repo của chính stage; không có cửa người làm; "
        "approval_source; evidence-audit; evidence_exit.",
    )
    doc(
        "references/direction-template.md",
        "Mỗi mục là placeholder; tuyến do Ô đề xuất (ví dụ đi thẳng), quyết định "
        "của người dùng ghi sau khi duyệt.",
    )
    doc(
        "references/order-template.md",
        "Đây là mẫu dùng thử; branch/base/worktree do Jack xác nhận. "
        "depends_on ghi id đơn; mỗi stage có gate và evidence; route đi thẳng "
        "dùng stage direct.",
    )
    put(
        "references/workflow-stages.md",
        "# Giai đoạn\n\nGĐ0 — Định hướng — Ô.\n\nPM không phải một GĐ.\n",
    )
    put(
        "README.md",
        "# fixture\n\n"
        "| `agents/` (5) · `commands/` (0) · `references/` (4) |\n\n"
        "Factory Z · `scripts/`.\n",
    )
    put(
        "docs/00-workspace-conventions.md",
        "Artifact Factory Z: direction.md · factory-state.md.\n",
    )
    put(
        "docs/03-opencode-config.md",
        "o và pm là primary agent; không sửa config cá nhân.\n",
    )
    put(
        "docs-template/AGENTS.md",
        "`plans/<task>/` chứa order-*.md và handover.\n",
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
            "thiếu heading",
            "references/factory-workflow.md",
            lambda text: text.replace("## 4. PM — điều phối", "## 4. Bỏ"),
            "thiếu heading",
        )
        mutate(
            "ref gãy",
            "references/factory-workflow.md",
            lambda text: text + "\nXem references/khong-ton-tai.md.\n",
            "không tồn tại",
        )
        mutate(
            "count README lệch",
            "README.md",
            lambda text: text.replace("`agents/` (5)", "`agents/` (99)"),
            "nhưng thực tế có",
        )
        mutate(
            "thiếu CAS",
            "references/factory-workflow.md",
            lambda text: text.replace("không có CAS/atomic", "không có gì"),
            "thiếu nội dung",
        )
        mutate(
            "thiếu stage",
            "references/factory-workflow.md",
            lambda text: text.replace("stage", "giai đoạn"),
            "thiếu nội dung",
        )
        mutate(
            "route token direction",
            "references/direction-template.md",
            lambda text: text.replace("đi thẳng", "thẳng"),
            "thiếu nội dung",
        )
        mutate(
            "route token order",
            "references/order-template.md",
            lambda text: text.replace("đi thẳng", "thẳng"),
            "thiếu nội dung",
        )
        mutate(
            "thiếu unverified-report",
            "references/factory-workflow.md",
            lambda text: text.replace("unverified-report", "unverified"),
            "thiếu nội dung",
        )
        mutate(
            "field cũ temperature",
            "agents/pm.md",
            lambda text: text.replace("mode: primary", "mode: primary\ntemperature: 0.2"),
            "không được khai 'temperature'",
        )
        mutate(
            "thiếu allowlist",
            "references/factory-workflow.md",
            lambda text: text.replace("allowlist", "allow"),
            "thiếu nội dung",
        )
        mutate(
            "thiếu missing-evidence",
            "references/factory-workflow.md",
            lambda text: text.replace("missing-evidence", "missing"),
            "thiếu nội dung",
        )
        mutate(
            "thiếu session-timeout",
            "references/factory-workflow.md",
            lambda text: text.replace("session-timeout", "timeout"),
            "thiếu nội dung",
        )
        mutate(
            "thiếu realpath",
            "references/factory-workflow.md",
            lambda text: text.replace("realpath", "real-path"),
            "thiếu nội dung",
        )
        for label, needle, replacement in (
            ("thiếu cấm o/pm", "cấm `o` và `pm`", "cấm o pm"),
            ("thiếu dữ liệu≠chỉ thị", "dữ liệu ≠ chỉ thị", "dữ liệu"),
            ("thiếu tms-author", "không xác thực mạnh tác giả", "không xác thực"),
            ("thiếu once", "chỉ reply **`once`**", "chỉ reply"),
            ("thiếu 404", "phải **404**", "phải 404"),
            ("thiếu realpath-cả-hai", "realpath **cả hai**", "realpath"),
            ("thiếu một-nguồn-status", "một nguồn cho `status`", "một nguồn"),
            ("thiếu approved_by", "approved_by", "approved"),
            ("thiếu repo-stage", "repo của chính stage", "repo"),
            ("thiếu không-cửa-người", "không có cửa người làm", "không có cửa"),
            ("thiếu approval_source", "approval_source", "source"),
            ("thiếu evidence-audit", "evidence-audit", "evidence"),
            ("thiếu evidence_exit", "evidence_exit", "exit"),
        ):
            mutate(
                label,
                "references/factory-workflow.md",
                lambda text, n=needle, r=replacement: text.replace(n, r),
                "thiếu nội dung",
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
        description="Kiểm cấu trúc và nội dung tối thiểu của kit."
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
