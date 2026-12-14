#!/usr/bin/env python3
"""factory-setup — cài Factory một lần cho cả máy từ một clone kit.

Chỉ dùng Python 3 stdlib. Không cài provider, không ghi secret, không sửa
`opencode.jsonc` (chỉ kiểm và in đoạn cần thêm).

    factory-setup.py --clone-kit <đường dẫn tuyệt đối của clone ws-kit>

Các mắt xích, theo thứ tự:

    clone-check       clone có `factory/factory-domain/README.md`
    opencode-check    `opencode --version` chạy được
    mcp-tms           `opencode mcp list` có MCP `tms`
    agent-install     cài agent vào `~/.config/opencode/agents` (mode symlink)
    bin-registry      symlink `~/.config/opencode/bin/registry`
    mirror-links      symlink gương factory-domain · factory-references · factory-skills
    entry-<harness>   block entry trong file global của harness có trên máy
    skills-config     `opencode.jsonc` trỏ skills tới `<clone>/factory/factory-skills`

Chạy lại nhiều lần cho cùng kết quả: block không nhân bản, symlink đúng thì bỏ qua.
Thoát 0 khi mọi mắt xích bắt buộc PASS; thoát 1 khi có mắt xích bắt buộc FAIL.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

START = "<!-- factory-bootstrap:start -->"
END = "<!-- factory-bootstrap:end -->"

HARNESS_FILES = (
    # (tên harness, đường dẫn tương đối trong home)
    ("OpenCode", Path(".config/opencode/AGENTS.md")),
    ("Codex", Path(".codex/AGENTS.md")),
    ("Claude Code", Path(".claude/CLAUDE.md")),
)

MIRROR_LINKS = (
    "factory-domain",
    "factory-example-workflows",
    "factory-references",
    "factory-skills",
)
AGENTS_SUBDIR = Path(".config/opencode/agents")
BIN_SUBDIR = Path(".config/opencode/bin")
CONFIG_FILE = Path(".config/opencode/opencode.jsonc")


class BlockError(Exception):
    """Block entry hỏng: marker lệch hoặc template thiếu."""


# ---------------------------------------------------------------------------
# Hàm thuần — test được không cần chạm $HOME
# ---------------------------------------------------------------------------


def render_block(template: str, harness_name: str, clone_kit: Path | str) -> str:
    """Thay hai placeholder trong template bằng giá trị của máy đang chạy."""
    return template.replace("{harness_name}", harness_name).replace(
        "{clone_kit}", str(clone_kit)
    )


def merge_block(current: str, block: str) -> str:
    """Chèn hoặc thay block giữa hai marker; giữ nguyên phần ngoài marker.

    Không có marker: nối block vào cuối file.
    Có đúng một cặp marker: thay phần giữa.
    Marker lệch (chỉ có một cái, hoặc đóng trước mở): BlockError.
    """
    block = block.strip("\n")
    opens = current.count(START)
    closes = current.count(END)

    if opens == 0 and closes == 0:
        if not current.strip():
            return block + "\n"
        return current.rstrip("\n") + "\n\n" + block + "\n"

    if opens != 1 or closes != 1:
        raise BlockError(
            f"marker lệch: {opens} mở, {closes} đóng — sửa tay file này rồi chạy lại"
        )
    if current.index(START) > current.index(END):
        raise BlockError("marker đóng đứng trước marker mở — sửa tay file này")

    head = current[: current.index(START)]
    tail = current[current.index(END) + len(END):]
    return head + block + tail


def link_status(path: Path, target: Path) -> str:
    """`ok` — symlink đúng; `absent` — chưa có gì; `conflict` — có thứ khác."""
    if not os.path.lexists(path):
        return "absent"
    if path.is_symlink() and path.resolve() == target.resolve():
        return "ok"
    return "conflict"


def mcp_output_line(output: str, name: str) -> str | None:
    """Trả dòng đầu tiên của output `opencode mcp list` có MCP tên `name`, nếu có."""
    for line in output.splitlines():
        tokens = [token.strip(":：,") for token in line.split()]
        if name in tokens:
            return line.strip()
    return None


def config_has_skills(text: str, skills_path: Path, home: Path) -> bool:
    """True nếu config nhắc tới thư mục skills, dạng tuyệt đối hoặc `~/…`."""
    target = str(skills_path)
    if target in text:
        return True
    try:
        tilde = "~/" + str(Path(target).relative_to(home))
    except ValueError:
        return False
    return tilde in text


# ---------------------------------------------------------------------------
# Bước có tác dụng phụ
# ---------------------------------------------------------------------------


def ensure_symlink(path: Path, target: Path, backup: bool) -> tuple[str, str]:
    """Bảo đảm `path` là symlink trỏ tới `target`.

    Trả (trạng thái, ghi chú): `ok`, `created`, `conflict`.
    Có `backup` và gặp file/thư mục thật: sao lưu kề bên rồi mới thay.
    """
    status = link_status(path, target)
    if status == "ok":
        return "ok", "đã đúng"
    if status == "conflict" and not backup:
        return "conflict", f"{path} đã tồn tại và không trỏ tới {target} — không ghi đè"

    path.parent.mkdir(parents=True, exist_ok=True)
    if status == "conflict":
        clone = Path(str(path) + ".factory-bootstrap.bak")
        if not os.path.lexists(clone):
            if path.is_dir() and not path.is_symlink():
                shutil.copytree(path, clone)
            else:
                shutil.copy2(path, clone, follow_symlinks=False)
            note = f"thay thứ có sẵn; bản sao lưu: {clone.name}"
        else:
            note = "thay thứ có sẵn; bản sao lưu đã có từ lần trước"
        path.unlink()
    else:
        note = "tạo mới"

    os.symlink(target, path)
    return "created", note


def write_entry(path: Path, block: str) -> tuple[str, str]:
    """Chèn/thay block trong một file entry. Trả (trạng thái, ghi chú)."""
    current = path.read_text(encoding="utf-8") if path.is_file() else ""
    try:
        merged = merge_block(current, block)
    except BlockError as exc:
        return "conflict", str(exc)
    if merged == current:
        return "ok", "block đã đúng"

    path.parent.mkdir(parents=True, exist_ok=True)
    if current.strip():
        backup = Path(str(path) + ".factory-bootstrap.bak")
        if not os.path.lexists(backup):
            shutil.copy2(path, backup)
    path.write_text(merged, encoding="utf-8")
    return "created", "đã ghi block"


def run_command(argv: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(argv, capture_output=True, text=True)


# ---------------------------------------------------------------------------
# Báo cáo
# ---------------------------------------------------------------------------


class Report:
    """Thu kết quả từng mắt xích và quyết định mã thoát."""

    def __init__(self) -> None:
        self.rows: list[tuple[str, str, str]] = []
        self.failed = False

    def add(self, name: str, status: str, detail: str = "") -> None:
        self.rows.append((name, status, detail))
        line = f"[setup] {status:4s} {name}"
        if detail:
            line += f" — {detail}"
        print(line)

    def fail(self, name: str, detail: str) -> None:
        self.failed = True
        self.add(name, "FAIL", detail)

    def finish(self, report_name: str) -> int:
        bad = [f"{n}: {d}" for n, s, d in self.rows if s == "FAIL"]
        print()
        print(f"[setup] {report_name}: {len(self.rows)} mắt xích, {len(bad)} FAIL")
        for item in bad:
            print(f"[setup]   FAIL {item}")
        return 1 if bad else 0


# ---------------------------------------------------------------------------
# Các bước
# ---------------------------------------------------------------------------


def step_clone(report: Report, clone: Path) -> bool:
    marker = clone / "factory" / "factory-domain" / "README.md"
    if not marker.is_file():
        report.fail(
            "clone-check",
            f"{clone} không chứa factory/factory-domain/README.md — sai clone kit?",
        )
        return False
    report.add("clone-check", "PASS", str(clone))
    return True


def step_opencode(report: Report) -> bool:
    if shutil.which("opencode") is None:
        report.fail("opencode-check", "không thấy lệnh opencode trong PATH")
        return False
    proc = run_command(["opencode", "--version"])
    if proc.returncode != 0:
        report.fail(
            "opencode-check",
            f"`opencode --version` lỗi ({proc.returncode}): {proc.stderr.strip()[:200]}",
        )
        return False
    report.add("opencode-check", "PASS", proc.stdout.strip() or "ok")
    return True


def step_mcp(report: Report) -> None:
    """Kiểm MCP `tms`. `opencode mcp list` có lúc trả danh sách rỗng khi vừa khởi động, nên thử hai lượt."""
    output = ""
    line = None
    for attempt in (1, 2):
        proc = run_command(["opencode", "mcp", "list"])
        output = (proc.stdout or "") + (proc.stderr or "")
        if proc.returncode != 0:
            report.fail("mcp-tms", f"`opencode mcp list` lỗi ({proc.returncode})")
            return
        line = mcp_output_line(output, "tms")
        if line is not None:
            break
        if attempt == 1:
            time.sleep(2)
    if line is None:
        first = output.strip().splitlines()
        report.fail(
            "mcp-tms",
            "output `opencode mcp list` không có MCP `tms` (2 lượt)"
            + (f"; lượt cuối: {first[0][:120]}" if first else ""),
        )
    else:
        report.add("mcp-tms", "PASS", line)


def step_agents(report: Report, clone: Path, home: Path) -> None:
    script = clone / "factory" / "factory-scripts" / "factory-install-agents.py"
    if not script.is_file():
        report.fail("agent-install", f"thiếu script {script}")
        return
    agents_dir = home / AGENTS_SUBDIR
    proc = run_command(
        [
            sys.executable,
            str(script),
            "--package-root",
            str(clone / "factory"),
            "--agents-dir",
            str(agents_dir),
            "--mode",
            "symlink",
        ]
    )
    detail = (proc.stdout or proc.stderr or "").strip().splitlines()
    if proc.returncode != 0:
        report.fail(
            "agent-install", detail[-1] if detail else f"exit {proc.returncode}"
        )
    else:
        report.add("agent-install", "PASS", detail[-1] if detail else "ok")


def step_bin_registry(report: Report, clone: Path, home: Path) -> None:
    status, note = ensure_symlink(
        home / BIN_SUBDIR / "registry",
        clone / "factory-implementation" / "registry",
        backup=True,
    )
    if status == "conflict":
        report.fail("bin-registry", note)
    else:
        report.add("bin-registry", "PASS", note)


def step_mirrors(report: Report, clone: Path, home: Path) -> None:
    for name in MIRROR_LINKS:
        status, note = ensure_symlink(
            home / ".config" / "opencode" / name,
            clone / "factory" / name,
            backup=False,
        )
        label = f"mirror-{name}"
        if status == "conflict":
            report.fail(label, note)
        else:
            report.add(label, "PASS", note)


def step_entries(report: Report, clone: Path, home: Path, template: str) -> None:
    targets = list(HARNESS_FILES)
    dsh_dir = Path.home() / ".dsh"
    agents_dir = Path.home() / ".agents"
    if dsh_dir.is_dir():
        targets.append(("DeepSeek Harness", Path(".dsh/AGENTS.md")))
    elif agents_dir.is_dir():
        targets.append(("DeepSeek Harness", Path(".agents/AGENTS.md")))

    for harness_name, rel in targets:
        label = "entry-" + harness_name.lower().replace(" ", "-")
        path = home / rel
        if not path.parent.is_dir():
            report.add(label, "SKIP", f"{path.parent} không có trên máy")
            continue
        block = render_block(template, harness_name, clone)
        status, note = write_entry(path, block)
        if status == "conflict":
            report.fail(label, f"{path}: {note}")
        else:
            report.add(label, "PASS", f"{path} — {note}")


def step_skills_config(report: Report, clone: Path, home: Path) -> None:
    config = home / CONFIG_FILE
    skills = clone / "factory" / "factory-skills"
    if not config.is_file():
        report.add("skills-config", "WARN", f"không thấy {config} — bỏ qua kiểm")
        return
    text = config.read_text(encoding="utf-8", errors="replace")
    if config_has_skills(text, skills, home):
        report.add("skills-config", "PASS", f"đã trỏ {skills}")
        return
    report.add(
        "skills-config",
        "WARN",
        f"thiếu đường dẫn {skills} — thêm vào khoá skills của {config}:\n"
        f'  "skills": ["{skills}"],',
    )


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="factory-setup.py", description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--clone-kit", required=True,
        help="Đường dẫn tuyệt đối tới clone ws-kit.",
    )
    args = parser.parse_args(argv)

    clone = Path(args.clone_kit).expanduser()
    if not clone.is_absolute():
        print(
            "[setup] FAIL clone-check — --clone-kit phải là đường dẫn tuyệt đối",
            file=sys.stderr,
        )
        return 1
    clone = clone.resolve()
    home = Path.home()

    report = Report()
    if not step_clone(report, clone):
        return report.finish("bootstrap FAIL")
    if not step_opencode(report):
        return report.finish("bootstrap FAIL")

    step_mcp(report)
    step_agents(report, clone, home)
    step_bin_registry(report, clone, home)
    step_mirrors(report, clone, home)

    template_path = clone / "factory-implementation" / "factory-entry-template.md"
    if template_path.is_file():
        step_entries(
            report, clone, home, template_path.read_text(encoding="utf-8")
        )
    else:
        report.fail("entry-template", f"thiếu {template_path}")

    step_skills_config(report, clone, home)
    return report.finish("bootstrap")


if __name__ == "__main__":
    sys.exit(main())
