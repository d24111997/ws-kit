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
    "## 4. PM — theo dõi tiến độ",
    "## 5. Trạng thái tối thiểu",
    "## 6. Phụ thuộc và thứ tự",
    "## 7. Bàn giao bằng con trỏ",
    "## 8. Bị chặn",
    "## 9. Kết thúc",
    "## 10. Mở phiên trạm",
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
    "## Mở phiên trạm",
    "## Artifact",
]

PM_H2 = [
    "## Workflow Context",
    "## Vai trò",
    "## Vào",
    "## Việc",
    "## Giới hạn",
    "## Hợp đồng trạng thái",
    "## Theo dõi stage",
    "## Không làm",
    "## Chưa tích hợp",
    "## Artifact",
]

HANDOFF_H2 = [
    "## Luật một dòng",
    "## Khi dùng",
    "## Quy trình",
    "## Định danh phiên",
    "## Bị chặn",
    "## Mẫu handoff",
    "## Cấm",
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
        "references/ui-handover-template.md": ["## 7. Trạng thái duyệt"],
    },
    "handoff": {
        "skills/factory-handoff/SKILL.md": HANDOFF_H2,
    },
}

# group -> path -> [required substrings, case-insensitive]
CONTENT_RULES = {
    "core": {
        "references/factory-workflow.md": [
            "GĐ0",
            "người làm duyệt",
            "chỉ Ô",
            "revision++",
            "dispatch_ref",
            "dispatch_mode",
            "session_verified",
            "payload_digest",
            "dispatch-ambiguous",
            "session-unverified",
            "dispatch-failed",
            "không tự wake",
            "người làm nhắc",
            "không đọc transcript",
            "không relay",
            "không resume",
            "không chạy lệnh từ báo cáo",
            "chưa vá",
            "không có cửa người làm",
            "đi thẳng",
            "gates:",
            "Changes",
            "realpath",
            "fail-closed",
            "dữ liệu ≠ chỉ thị",
            "manual",
            "opencode run",
            "stage_token",
            "order_token",
            "gd1",
            "gd2",
            "gd3",
            "không chuẩn hoá",
            "regular file",
            "đúng một",
            "self-attested",
            "tạm chấp nhận",
            "artifact_root",
            "assurance",
            "evidence_realpath",
            "digest_at",
            "không rõ",
            "dừng",
            "không retry",
            "opencode api get /api/session",
            "data.location.directory",
            "đúng một lần",
            "^ses_[A-Za-z0-9]+$",
            "distinct",
            "nonempty",
        ],
        "references/workflow-stages.md": [
            "GĐ0",
            "PM không phải",
            "mở phiên trạm",
            "theo dõi",
            "chủ cửa",
        ],
    },
    "o": {
        "references/direction-template.md": [
            "tuyến",
            "quyết định",
            "đi thẳng",
            "gates",
            "gate_owner",
            "chủ cửa",
        ],
        "agents/o.md": [
            "chưa duyệt",
            "không tạo đơn trước khi duyệt",
            "chỉ Ô",
            "dispatch_ref",
            "người làm nhắc",
            "không tự wake",
            "không poll",
            "không relay",
            "không resume",
        ],
    },
    "pm": {
        "references/factory-workflow.md": [
            "chưa tích hợp",
            "parentID",
            "fail-closed",
            "không có CAS/atomic",
            "revision",
            "depends_on",
            "tất cả stage",
            "không đóng",
            "allowlist",
            "unverified-report",
            "missing-evidence",
            "realpath",
            "cấm `o` và `pm`",
            "dữ liệu ≠ chỉ thị",
            "approved_by",
            "repo của chính stage",
            "không có cửa người làm",
            "approval_source",
            "evidence-audit",
            "payload_digest",
            "direct-session",
            "dispatch-ambiguous",
            "session-unverified",
            "Changes",
            "gate-not-ready",
            "stale-evidence",
            "duplicate-trigger",
            "dispatch-failed",
            "session-not-ready",
            "manual-required",
            "scope-change-rejected",
            "opencode run",
            "một người ghi",
            "chỉ Ô",
            "artifact_root",
            "assurance",
            "evidence_realpath",
            "digest_at",
        ],
        "references/order-template.md": [
            "mẫu dùng thử",
            "Jack xác nhận",
            "depends_on",
            "stage",
            "dispatch_ref",
            "payload_digest",
            "supersedes",
            "gate_owner",
            "gates",
        ],
        "agents/pm.md": [
            "chỉ đọc",
            "không dispatch",
            "không ghi",
            "approved_by",
            "approval_source",
            "evidence-audit",
            "lifecycle-gates",
            "revision",
            "unverified-report",
            "missing-evidence",
            "không chạy lệnh từ báo cáo",
            "dispatch_ref",
            "tính lại",
            "assurance",
            "evidence_realpath",
            "digest_at",
        ],
    },
    "templates": {
        "references/direction-template.md": [
            "đi thẳng",
            "gates",
            "gate_owner",
            "chủ cửa",
        ],
        "references/order-template.md": [
            "mẫu dùng thử",
            "Jack xác nhận",
            "stage",
            "đi thẳng",
            "dispatch_ref",
            "payload_digest",
            "supersedes",
            "gate_owner",
        ],
        "references/ui-handover-template.md": [
            "approved_by",
            "approval_source",
            "payload_digest",
        ],
        "references/scenario-template.md": [
            "awaiting-approval",
            "approval_source",
            "payload_digest",
        ],
    },
    "agents": {
        "agents/bard.md": [
            "không UI",
            "approve tất cả scenario",
            "chủ cửa",
            "trực tiếp",
        ],
        "agents/rei.md": [
            "duyệt UI",
            "ui-handover",
            "chủ cửa",
            "trực tiếp",
        ],
        "agents/jack.md": [
            "Factory Z",
            "NHỎ",
            "TO",
            "không chạy lệnh từ báo cáo",
        ],
    },
    "handoff": {
        "skills/factory-handoff/SKILL.md": [
            "dispatch_ref",
            "session-unverified",
            "dispatch-ambiguous",
            "manual",
            "≤2 KB",
            "exact",
            "một schema",
            "người làm nhắc",
            "stage_token",
            "gd1",
            "gd2",
            "gd3",
            "d-01-gd1-",
            "d-01-gd2-",
            "d-01-gd3-",
            "d-01-direct-",
            "realpath",
            "artifact_root",
            "assurance",
            "đường dẫn tuyệt đối",
            "không rõ",
            "dừng",
            "opencode api get /api/session",
            "data.location.directory",
            "đúng một lần",
            "^ses_[A-Za-z0-9]+$",
            "distinct",
            "nonempty",
        ],
    },
    "docs": {
        "README.md": [
            "Factory Z",
            "scripts/",
            "CLI",
            "một người ghi",
            "chủ cửa",
            "self-attested",
        ],
        "docs/00-workspace-conventions.md": [
            "direction.md",
            "factory-state.md",
            "chỉ Ô",
            "pilot",
            "self-attested",
        ],
        "docs/03-opencode-config.md": [
            "primary agent",
            "không sửa config",
            "CLI",
            "pilot",
            "self-attested",
        ],
        "docs-template/AGENTS.md": [
            "order-",
            "factory-state.md",
            "chủ cửa",
        ],
    },
}

# group -> path -> [forbidden substrings, case-insensitive]
FORBIDDEN_RULES = {
    "core": {
        "references/factory-workflow.md": [
            "PM điều phối",
            "single writer",
            "sleep 2",
            "session list | head",
            "dòng đầu là session",
            "đúng 4 dòng",
            "resume feedback",
            "bàn giao PM",
            "Dispatches",
            "reconcile",
            "2 MB",
            "evidence_size",
            "manual-unbound",
            "manual-bound",
            "human_accepts_posthoc",
            "dispatch-unreconciled",
            "dispatch-preflight-failed",
            "orphan_session",
            "failed-pre-send",
            "trạng thái mới nhất",
            "2>&1 &",
        ],
        "references/workflow-stages.md": [
            "PM điều phối",
            "bàn giao PM",
        ],
    },
    "o": {
        "agents/o.md": [
            "bàn giao PM",
            "PM tiếp quản",
            "PM là single writer",
            "Dispatches",
            "reconcile",
            "manual-unbound",
            "human_accepts_posthoc",
        ],
        "references/direction-template.md": [
            "PM điều phối",
        ],
    },
    "pm": {
        "agents/pm.md": [
            "Dispatches",
            "reconcile",
            "evidence_size",
            "2 MB",
        ],
        "references/factory-workflow.md": [
            "PM điều phối",
            "single writer",
            "sleep 2",
            "session list | head",
            "dòng đầu là session",
            "resume feedback",
            "bàn giao PM",
            "Dispatches",
            "reconcile",
            "2 MB",
            "evidence_size",
            "manual-unbound",
            "manual-bound",
            "human_accepts_posthoc",
            "dispatch-unreconciled",
            "dispatch-preflight-failed",
            "orphan_session",
            "failed-pre-send",
            "trạng thái mới nhất",
        ],
    },
    "templates": {
        "references/order-template.md": [
            "handoff 4 dòng",
            "artifact: plans/",
            "Dispatches",
            "2 MB",
            "evidence_size",
        ],
        "references/direction-template.md": [
            "PM điều phối",
        ],
    },
    "agents": {
        "agents/bard.md": [
            "qua PM",
            "nhờ PM",
            "PM ghi evidence",
        ],
        "agents/rei.md": [
            "qua PM",
            "nhờ PM",
            "PM ghi evidence",
        ],
        "agents/jack.md": [
            "qua PM",
            "nhờ PM",
            "PM ghi evidence",
        ],
    },
    "handoff": {
        "skills/factory-handoff/SKILL.md": [
            "sleep 2",
            "sleep 5",
            "head -3",
            "| head",
            "dòng đầu là session",
            "tail -5",
            "resume để trả feedback",
            "resume session cũ",
            "--session <id> --agent",
            "Dispatches",
            "reconcile",
            "2 MB",
            "evidence_size",
            "manual-unbound",
            "manual-bound",
            "human_accepts_posthoc",
            "dispatch-unreconciled",
            "dispatch-preflight-failed",
            "orphan_session",
            "failed-pre-send",
            "trạng thái mới nhất",
            "2>&1 &",
        ],
    },
    "docs": {
        "README.md": [
            "PM — điều phối",
            "PM điều phối",
            "bàn giao từng stage",
            "Dispatches",
            "2 MB",
            "evidence_size",
        ],
        "docs/00-workspace-conventions.md": [
            "PM là single writer",
            "PM điều phối",
            "Dispatches",
            "2 MB",
            "evidence_size",
            "reconcile",
        ],
        "docs/03-opencode-config.md": [
            "PM (điều phối",
            "Dispatches",
            "2 MB",
            "evidence_size",
            "human_accepts_posthoc",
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
    "handoff": ["skills/factory-handoff/SKILL.md"],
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

STAGE_TOKENS = ("gd1", "gd2", "gd3", "direct")
DISPATCH_EXAMPLE_FILES = (
    "references/factory-workflow.md",
    "skills/factory-handoff/SKILL.md",
)
DISPATCH_EXAMPLE_PATTERN = re.compile(
    r"d-[0-9]{2}-(gd1|gd2|gd3|direct)-[a-z0-9]{8}"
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
            target = root / kind / name
            if not target.exists():
                errors.append(
                    f"[kit-check] {rel} nhắc {kind}/{name} nhưng file không tồn tại"
                )
    return errors


def check_dispatch_examples(root):
    """Bắt buộc factory-workflow + skill có ví dụ dispatch_ref đúng cho cả 4 stage token."""
    errors = []
    for rel in DISPATCH_EXAMPLE_FILES:
        path = root / rel
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        found = {match.group(1) for match in DISPATCH_EXAMPLE_PATTERN.finditer(text)}
        for token in STAGE_TOKENS:
            if token not in found:
                errors.append(
                    f"[kit-check] {rel} thiếu ví dụ dispatch_ref cho stage "
                    f"'{token}' (dạng d-NN-{token}-xxxxxxxx)"
                )
    return errors


API_LOOKUP_REQUIRED = "opencode api get /api/session/<validated-session-id>"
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
    """Đúng một executable GET example; prose refs vẫn phải đúng path."""
    errors = []
    for rel in DISPATCH_EXAMPLE_FILES:
        path = root / rel
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        executable = 0
        for line in text.splitlines():
            if "opencode api" not in line:
                continue
            if API_EXAMPLE_CANDIDATE.match(line):
                if not API_EXAMPLE_OK.match(line):
                    errors.append(
                        f"[kit-check] {rel} executable API GET sai path/flags"
                    )
                else:
                    executable += 1
            elif API_LOOKUP_REQUIRED not in line:
                errors.append(
                    f"[kit-check] {rel} API lookup phải là GET "
                    f"`/api/session/<validated-session-id>`"
                )
            for bad in API_LOOKUP_FORBIDDEN:
                if bad in line:
                    errors.append(
                        f"[kit-check] {rel} API lookup chứa cụm bị cấm: {bad}"
                    )
        if executable != 1:
            errors.append(
                f"[kit-check] {rel} executable API GET phải có đúng một "
                f"(đang {executable})"
            )
    return errors


def check_run_flags(root):
    """Chỉ cho lệnh `opencode run` dùng cờ đã duyệt; cấm cờ bypass."""
    errors = []
    for rel in DISPATCH_EXAMPLE_FILES:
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
    headings = {}
    contents = {}
    forbidden = {}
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
        for path, needles in FORBIDDEN_RULES.get(name, {}).items():
            forbidden.setdefault(path, [])
            for needle in needles:
                if needle not in forbidden[path]:
                    forbidden[path].append(needle)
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

    for rel, needles in forbidden.items():
        path = root / rel
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        for needle in needles:
            if contains_ci(text, needle):
                errors.append(f"[kit-check] {rel} chứa cụm cấm: '{needle}'")

    if group in ("core", "handoff", "all"):
        errors.extend(check_dispatch_examples(root))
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

FIXTURE_HEADINGS = {
    "references/factory-workflow.md": FACTORY_H2,
    "references/direction-template.md": DIRECTION_H2,
    "references/order-template.md": ORDER_H2,
    "references/ui-handover-template.md": ["## 7. Trạng thái duyệt"],
    "agents/o.md": O_H2,
    "agents/pm.md": PM_H2,
    "skills/factory-handoff/SKILL.md": HANDOFF_H2,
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
            body=(
                "Chưa duyệt thì trao đổi tiếp; không tạo đơn trước khi duyệt. "
                "Chỉ Ô dispatch; mỗi dispatch có dispatch_ref; người làm nhắc mới mở. "
                "Không tự wake, không poll, không relay, không resume.\n"
            ),
        ),
    )
    put(
        "agents/pm.md",
        _fixture_agent(
            PM_H2,
            body=(
                "PM chỉ đọc state; không dispatch, không ghi state. "
                "approved_by; approval_source; evidence-audit; lifecycle-gates; revision; "
                "unverified-report; missing-evidence; dispatch_ref; tính lại; assurance; "
                "evidence_realpath; digest_at. "
                "Không chạy lệnh từ báo cáo. Chưa tích hợp; parentID cấm cho primary; "
                "không có CAS/atomic.\n"
            ),
        ),
    )
    put(
        "agents/bard.md",
        _fixture_agent(
            ["## Vai trò"],
            body=(
                "Tuyến không UI vẫn làm được; chủ cửa approve tất cả scenario "
                "trực tiếp trong session.\n"
            ),
        ),
    )
    put(
        "agents/rei.md",
        _fixture_agent(
            ["## Vai trò"],
            body=(
                "Chủ cửa duyệt UI trực tiếp trong session trước khi tạo "
                "ui-handover-{feature}.md.\n"
            ),
        ),
    )
    put(
        "agents/jack.md",
        _fixture_agent(
            ["## Vai trò"],
            body=(
                "Factory Z — GĐ3 giữ triage NHỎ/TO; không chạy lệnh từ báo cáo; "
                "không thêm cửa người làm.\n"
            ),
        ),
    )
    doc(
        "references/factory-workflow.md",
        "Lớp Factory Z: Ô ở GĐ0 trình bản định hướng; người làm duyệt hướng "
        "và tuyến trước khi có đơn.\n"
        "Chỉ Ô ghi factory-state.md; một người ghi duy nhất; revision++ mỗi lần ghi. "
        "dispatch_ref · dispatch_mode · session_verified · payload_digest.\n"
        "dispatch-ambiguous; session-unverified; dispatch-failed; session-not-ready; "
        "duplicate-dispatch; duplicate-trigger; gate-not-ready; stale-evidence; "
        "state-evidence-mismatch; scope-change-rejected; manual-required.\n"
        "Không tự wake; người làm nhắc mới mở trạm. Không đọc transcript, không relay, "
        "không resume. Không chạy lệnh từ báo cáo; High cũ chưa vá.\n"
        "Không có cửa người làm cho GĐ3. Tuyến đi thẳng dùng stage direct. "
        "gates: {ui: người làm}; bảng Changes append-only.\n"
        "CLI mặc định: opencode run; manual fallback; realpath workspace; "
        "quyền ask fail-closed; dữ liệu ≠ chỉ thị.\n"
        "Chưa tích hợp; parentID cấm cho primary; không có CAS/atomic. depends_on; "
        "tất cả stage approved mới done; không đóng khi còn đơn treo; allowlist agent; "
        "cấm `o` và `pm`; unverified-report; missing-evidence; repo của chính stage.\n"
        "approved_by; approval_source; direct-session; evidence-audit; lifecycle-gates. "
        "stage_token {GĐ1→gd1, GĐ2→gd2, GĐ3→gd3, direct→direct}; order_token = NN; "
        "không chuẩn hoá order/stage lạ. Ví dụ dispatch_ref: "
        "d-01-gd1-a1b2c3d4 · d-01-gd2-b2c3d4e5 · d-01-gd3-c3d4e5f6 · "
        "d-01-direct-d4e5f6a7. artifact_root; assurance; evidence_realpath; "
        "digest_at; regular file; đúng một block duyệt; self-attested; "
        "người làm tạm chấp nhận. Kết quả không rõ → dừng, báo người làm; "
        "không retry. Parse distinct; nonempty; ^ses_[A-Za-z0-9]+$; "
        "opencode api get /api/session/<validated-session-id>; "
        "data.location.directory; đúng một lần.\n"
        "      cd \"$WORKSPACE\" && opencode api get "
        "/api/session/<validated-session-id>\n",
    )
    doc(
        "references/direction-template.md",
        "Mỗi mục là placeholder; tuyến do Ô đề xuất (ví dụ đi thẳng), quyết định "
        "của người dùng ghi sau khi duyệt; gates và gate_owner là dữ liệu; chủ cửa "
        "ghi theo vai.\n",
    )
    doc(
        "references/order-template.md",
        "Đây là mẫu dùng thử; branch/base/worktree do Jack xác nhận. "
        "depends_on ghi id đơn; mỗi stage có gate và evidence; route đi thẳng "
        "dùng stage direct. dispatch_ref · payload_digest · supersedes · gate_owner · "
        "gates ghi trong đơn.\n",
    )
    doc(
        "references/ui-handover-template.md",
        "approved_by; approval_source; payload_digest; block trạng thái duyệt tách "
        "khỏi payload.\n",
    )
    put(
        "references/scenario-template.md",
        "---\nstatus: draft\n---\n\n"
        "Bộ SCN: draft → awaiting-approval → approved. approval_source; "
        "payload_digest bỏ approval fields.\n",
    )
    doc(
        "skills/factory-handoff/SKILL.md",
        "dispatch_ref; exact id; session-unverified; dispatch-ambiguous; manual; "
        "≤2 KB; một schema; người làm nhắc mới mở trạm; stage_token gd1 gd2 gd3; "
        "đường dẫn tuyệt đối. Ví dụ d-01-gd1-a1b2c3d4 · d-01-gd2-b2c3d4e5 · "
        "d-01-gd3-c3d4e5f6 · d-01-direct-d4e5f6a7. realpath; artifact_root; "
        "assurance; kết quả không rõ → dừng; distinct; nonempty; "
        "^ses_[A-Za-z0-9]+$; opencode api get /api/session/<validated-session-id>; "
        "data.location.directory; đúng một lần.\n"
        "   `cd \"$WORKSPACE\" && opencode api get "
        "/api/session/<validated-session-id>`\n"
        "```bash\n"
        "opencode run --agent rei --title t "
        "--format json \"x\"\n"
        "```\n",
    )
    put(
        "references/workflow-stages.md",
        "# Giai đoạn\n\nGĐ0 — Định hướng — Ô.\n\nPM không phải một GĐ.\n\n"
        "GĐ0 mở phiên trạm đầu khi người làm nhắc. PM theo dõi tiến độ. "
        "Chủ cửa là dữ liệu.\n",
    )
    put(
        "README.md",
        "# fixture\n\n"
        "| `agents/` (5) · `commands/` (0) · `references/` (6) |\n\n"
        "Factory Z · `scripts/` · CLI · một người ghi · chủ cửa · self-attested.\n",
    )
    put(
        "docs/00-workspace-conventions.md",
        "Artifact Factory Z: direction.md · factory-state.md; chỉ Ô ghi; pilot; "
        "self-attested.\n",
    )
    put(
        "docs/03-opencode-config.md",
        "o và pm là primary agent; không sửa config cá nhân; CLI; pilot; "
        "self-attested.\n",
    )
    put(
        "docs-template/AGENTS.md",
        "`plans/<task>/` chứa order-*.md; factory-state.md; chủ cửa.\n",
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
            lambda text: text.replace("## 4. PM — theo dõi tiến độ", "## 4. Bỏ"),
            "thiếu heading",
        )
        mutate(
            "thiếu heading handoff",
            "skills/factory-handoff/SKILL.md",
            lambda text: text.replace("## Định danh phiên", "## Bỏ"),
            "thiếu heading",
        )
        mutate(
            "cấm PM điều phối",
            "references/factory-workflow.md",
            lambda text: text + "\nPM điều phối GĐ1.\n",
            "cụm cấm",
        )
        mutate(
            "cấm sleep trong handoff",
            "skills/factory-handoff/SKILL.md",
            lambda text: text.replace("manual", "sleep 2; manual", 1),
            "cụm cấm",
        )
        for rel in DISPATCH_EXAMPLE_FILES:
            for token in STAGE_TOKENS:
                mutate(
                    f"thiếu ví dụ dispatch {token} ({rel})",
                    rel,
                    lambda text, t=token: text.replace(f"d-01-{t}-", "d-01-xx-"),
                    "thiếu ví dụ dispatch_ref",
                )
        mutate(
            "cờ bypass trong handoff",
            "skills/factory-handoff/SKILL.md",
            lambda text: text.replace(
                "opencode run --agent",
                "opencode run --auto --agent",
                1,
            ),
            "cờ bị cấm",
        )
        mutate(
            "cờ -c trong handoff",
            "skills/factory-handoff/SKILL.md",
            lambda text: text.replace(
                "opencode run --agent",
                "opencode run -c --agent",
                1,
            ),
            "cờ bị cấm",
        )
        mutate(
            "cờ --file trong handoff",
            "skills/factory-handoff/SKILL.md",
            lambda text: text.replace(
                "opencode run --agent",
                "opencode run --file x --agent",
                1,
            ),
            "cờ bị cấm",
        )
        mutate(
            "cờ --session trong handoff",
            "skills/factory-handoff/SKILL.md",
            lambda text: text.replace(
                "opencode run --agent",
                "opencode run --session x --agent",
                1,
            ),
            "cờ bị cấm",
        )
        mutate(
            "handoff background redirect",
            "skills/factory-handoff/SKILL.md",
            lambda text: text + "\n> \"<log-path>\" 2>&1 &\n",
            "cụm cấm",
        )
        mutate(
            "ref gãy trong handoff",
            "skills/factory-handoff/SKILL.md",
            lambda text: text + "\nXem references/khong-ton-tai.md.\n",
            "không tồn tại",
        )
        mutate(
            "thiếu dispatch_ref",
            "references/factory-workflow.md",
            lambda text: text.replace("dispatch_ref", "dispatch"),
            "thiếu nội dung",
        )
        mutate(
            "thiếu chỉ Ô",
            "references/factory-workflow.md",
            lambda text: text.replace("Chỉ Ô ghi", "Ô ghi"),
            "thiếu nội dung",
        )
        mutate(
            "thiếu docs CLI",
            "README.md",
            lambda text: text.replace("CLI", "cl"),
            "thiếu nội dung",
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
            "thiếu realpath",
            "references/factory-workflow.md",
            lambda text: text.replace("realpath", "real-path"),
            "thiếu nội dung",
        )
        for label, needle, replacement in (
            ("thiếu artifact_root", "artifact_root", "root"),
            ("thiếu assurance", "assurance", "assure"),
            ("thiếu evidence_realpath", "evidence_realpath", "realpath"),
            ("thiếu digest_at", "digest_at", "digest"),
            ("thiếu không-rõ", "không rõ", "rõ ràng"),
            ("thiếu dừng", "dừng", "tiếp"),
        ):
            mutate(
                label,
                "references/factory-workflow.md",
                lambda text, n=needle, r=replacement: text.replace(n, r),
                "thiếu nội dung",
            )
        mutate(
            "thiếu API exact lookup",
            "references/factory-workflow.md",
            lambda text: text.replace("opencode api get /api/session", "opencode api"),
            "thiếu nội dung",
        )
        mutate(
            "API lookup POST",
            "skills/factory-handoff/SKILL.md",
            lambda text: text.replace(
                "opencode api get /api/session/<validated-session-id>",
                "opencode api post /api/session/<validated-session-id>",
            ),
            "API lookup phải là GET",
        )
        mutate(
            "API lookup extra flag",
            "skills/factory-handoff/SKILL.md",
            lambda text: text.replace(
                "opencode api get /api/session/<validated-session-id>",
                "opencode api get /api/session/<validated-session-id> --server",
                1,
            ),
            "API lookup chứa cụm bị cấm",
        )
        mutate(
            "thiếu one-time lookup",
            "references/factory-workflow.md",
            lambda text: text.replace("đúng một lần", "nhiều lần"),
            "thiếu nội dung",
        )
        mutate(
            "thiếu ses regex (factory)",
            "references/factory-workflow.md",
            lambda text: text.replace("^ses_[A-Za-z0-9]+$", "ses-id"),
            "thiếu nội dung",
        )
        mutate(
            "API GET trùng (factory)",
            "references/factory-workflow.md",
            lambda text: text
            + '\n      cd "$WORKSPACE" && opencode api get '
            "/api/session/<validated-session-id>\n",
            "executable API GET phải có đúng một",
        )
        mutate(
            "API suffix (factory)",
            "references/factory-workflow.md",
            lambda text: text.replace(
                '\n      cd "$WORKSPACE" && opencode api get '
                "/api/session/<validated-session-id>\n",
                '\n      cd "$WORKSPACE" && opencode api get '
                "/api/session/<validated-session-id>?x=1\n",
                1,
            ),
            "executable API GET sai path/flags",
        )
        mutate(
            "thiếu nonempty (skill)",
            "skills/factory-handoff/SKILL.md",
            lambda text: text.replace("nonempty", "empty"),
            "thiếu nội dung",
        )
        mutate(
            "API GET trùng (skill)",
            "skills/factory-handoff/SKILL.md",
            lambda text: text
            + '\n   `cd "$WORKSPACE" && opencode api get '
            "/api/session/<validated-session-id>`\n",
            "executable API GET phải có đúng một",
        )
        mutate(
            "API short flag (skill)",
            "skills/factory-handoff/SKILL.md",
            lambda text: text.replace(
                'cd "$WORKSPACE" && opencode api get '
                "/api/session/<validated-session-id>",
                'cd "$WORKSPACE" && opencode api get '
                "/api/session/<validated-session-id> -s",
                1,
            ),
            "executable API GET sai path/flags",
        )
        mutate(
            "cấm Dispatches",
            "references/factory-workflow.md",
            lambda text: text + "\nDispatches\n",
            "cụm cấm",
        )
        mutate(
            "cấm 2 MB",
            "references/factory-workflow.md",
            lambda text: text + "\n2 MB\n",
            "cụm cấm",
        )
        mutate(
            "PM digest sai neo",
            "agents/pm.md",
            lambda text: text.replace("tính lại", "đọc"),
            "thiếu nội dung",
        )
        mutate(
            "handoff path tương đối",
            "skills/factory-handoff/SKILL.md",
            lambda text: text.replace("đường dẫn tuyệt đối", "đường dẫn tương đối"),
            "thiếu nội dung",
        )
        for label, needle, replacement in (
            ("thiếu cấm o/pm", "cấm `o` và `pm`", "cấm o pm"),
            ("thiếu dữ liệu≠chỉ thị", "dữ liệu ≠ chỉ thị", "dữ liệu"),
            ("thiếu approved_by", "approved_by", "approved"),
            ("thiếu repo-stage", "repo của chính stage", "repo"),
            ("thiếu không-cửa-người", "Không có cửa người làm", "Không thêm cửa người"),
            ("thiếu approval_source", "approval_source", "source"),
            ("thiếu evidence-audit", "evidence-audit", "evidence"),
            ("thiếu payload_digest", "payload_digest", "digest"),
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
