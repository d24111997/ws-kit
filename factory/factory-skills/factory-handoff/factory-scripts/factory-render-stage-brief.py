#!/usr/bin/env python3
"""Render the stage-brief template from a JSON object of strings on stdin.

Usage:
    python3 render-stage-brief.py --template assets/stage-brief-template.txt \
        --draft-dir <absolute artifact_root> < data.json

Placeholders are ``{{name}}``. Input must be a JSON object whose keys match
placeholders and whose values are strings. Values containing newlines are only
allowed when the placeholder is alone on its line; this keeps single-line
fields from being silently restructured. Substitution is single-pass: inserted
values are never re-scanned for placeholders.

On success, create a private, uniquely named draft inside ``--draft-dir`` and
print exactly one JSON object ``{"draft_path": "<absolute path>"}`` to stdout.
The draft path is the caller's handoff to ``handoff.py write``. On any error,
print a diagnostic to stderr, emit nothing on stdout, create no draft (and
remove any incomplete one), and exit non-zero.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
from pathlib import Path

PLACEHOLDER_RE = re.compile(r"\{\{([A-Za-z_][A-Za-z0-9_]*)\}\}")
KEY_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def fail(message: str) -> int:
    print(f"render-stage-brief: {message}", file=sys.stderr)
    return 2


def load_template(path: Path) -> str:
    if not path.is_file():
        raise ValueError(f"template không phải file thường: {path}")
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"không đọc được template UTF-8: {exc}") from exc


def load_data() -> dict[str, str]:
    try:
        raw = sys.stdin.buffer.read().decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"stdin không phải UTF-8: {exc}") from exc
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"stdin không phải JSON hợp lệ: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("stdin phải là JSON object")

    result: dict[str, str] = {}
    for key, value in data.items():
        if not isinstance(key, str) or not KEY_RE.match(key):
            raise ValueError(f"tên trường không hợp lệ: {key!r}")
        if not isinstance(value, str):
            raise ValueError(f"giá trị của '{key}' phải là string")
        if "\x00" in value:
            raise ValueError(f"giá trị của '{key}' chứa NUL")
        if "\r" in value:
            raise ValueError(f"giá trị của '{key}' chứa carriage return")
        result[key] = value
    return result


def validate(template: str, data: dict[str, str]) -> None:
    placeholders = set(PLACEHOLDER_RE.findall(template))
    missing = sorted(placeholders - set(data))
    if missing:
        raise ValueError(f"thiếu giá trị cho placeholder: {', '.join(missing)}")
    unknown = sorted(set(data) - placeholders)
    if unknown:
        raise ValueError(f"trường không có trong template: {', '.join(unknown)}")

    multiline = {key for key, value in data.items() if "\n" in value}
    if multiline:
        for line in template.splitlines():
            for key in multiline:
                marker = "{{" + key + "}}"
                if marker in line and line.strip() != marker:
                    raise ValueError(
                        f"newline chỉ được dùng khi '{marker}' đứng một mình trên dòng"
                    )


def render(template: str, data: dict[str, str]) -> str:
    rendered = PLACEHOLDER_RE.sub(lambda match: data[match.group(1)], template)
    if "{{" in rendered or "}}" in rendered:
        raise ValueError("còn placeholder/brace chưa xử lý trong template")
    return rendered


def create_draft(rendered: str, draft_dir_arg: str) -> Path:
    draft_dir = Path(draft_dir_arg)
    if not draft_dir.is_absolute():
        raise ValueError("draft-dir phải là đường dẫn tuyệt đối")
    if not draft_dir.is_dir():
        raise ValueError(f"draft-dir không phải directory: {draft_dir}")

    try:
        fd, name = tempfile.mkstemp(
            prefix="stage-brief-", suffix=".txt", dir=str(draft_dir)
        )
    except OSError as exc:
        raise ValueError(f"không tạo được draft: {exc}") from exc

    path = Path(name)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(rendered.encode("utf-8"))
            handle.flush()
            os.fsync(handle.fileno())
    except OSError as exc:
        try:
            path.unlink()
        except OSError:
            pass
        raise ValueError(f"không ghi được draft: {exc}") from exc
    return path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Render stage brief từ template và JSON object trên stdin."
    )
    parser.add_argument("--template", required=True, help="đường dẫn template")
    parser.add_argument(
        "--draft-dir",
        required=True,
        help="thư mục tuyệt đối đã tồn tại để tạo draft",
    )
    args = parser.parse_args(argv)

    try:
        template = load_template(Path(args.template))
        data = load_data()
        validate(template, data)
        rendered = render(template, data)
        draft = create_draft(rendered, args.draft_dir)
    except ValueError as exc:
        return fail(str(exc))

    print(json.dumps({"draft_path": str(draft)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
