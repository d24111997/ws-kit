#!/usr/bin/env python3
"""Prepare render-stage-brief JSON data from approved order + factory state.

Usage:
    python3 prepare-stage-brief-data.py \
        --order-file <abs order-*.md> \
        --state-file <abs factory-state.md> \
        --order <order-id> --stage <GĐ1|GĐ2|GĐ3|direct> \
        --dispatch-ref <d-NN-token-xxxxxxxx> \
        --output-dir <abs existing dir>

Reads the canonical Markdown subset only (YAML-style frontmatter, H2 sections,
Markdown tables). On success creates a private unique JSON file and prints
exactly ``{"brief_data_json": "<absolute path>"}``. It never opens sessions,
writes state/canonical briefs, summarises, or invents values.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import stat
import sys
import tempfile
from pathlib import Path

STAGES = {"GĐ1": "gd1", "GĐ2": "gd2", "GĐ3": "gd3", "direct": "direct"}
STAGE_GATE = {"GĐ1": "ui", "GĐ2": "scenario", "GĐ3": "tech", "direct": "direct"}
DISPATCH_RE = re.compile(r"^d-([0-9]{2})-(gd1|gd2|gd3|direct)-([a-z0-9]{8})$")
ORDER_RE = re.compile(r"^order-([0-9]{2})-[a-z0-9-]+$")
GATE_VALUES = {"ui", "scenario", "tech", "direct"}
PLACEHOLDER_RE = re.compile(r"<[^>]+>")


def fail(message: str) -> int:
    print(f"prepare-stage-brief-data: {message}", file=sys.stderr)
    return 2


def read_text(path: Path, label: str) -> str:
    if not path.is_file():
        raise ValueError(f"{label} không phải file thường: {path}")
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"không đọc được {label}: {exc}") from exc


def parse_frontmatter(text: str, label: str) -> dict[str, str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError(f"{label}: thiếu frontmatter")
    data: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return data
        if not line.strip() or line[0] in " \t":
            continue
        key, sep, value = line.partition(":")
        if not sep:
            raise ValueError(f"{label}: frontmatter hỏng: {line}")
        key = key.strip()
        if key in data:
            raise ValueError(f"{label}: frontmatter trùng khóa '{key}'")
        data[key] = value.strip()
    raise ValueError(f"{label}: frontmatter không đóng")


def parse_inline_map(value: str, label: str) -> dict[str, str]:
    value = value.strip()
    if not value.startswith("{") or not value.endswith("}"):
        raise ValueError(f"{label}: map không hợp lệ: {value}")
    result: dict[str, str] = {}
    body = value[1:-1].strip()
    if not body:
        return result
    for item in body.split(","):
        key, sep, val = item.partition(":")
        if not sep:
            raise ValueError(f"{label}: map hỏng: {item}")
        key, val = key.strip().strip("'\""), val.strip().strip("'\"")
        if not key or key in result:
            raise ValueError(f"{label}: map key trùng/rỗng: {key!r}")
        result[key] = val
    return result


def split_row(line: str) -> list[str]:
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|"):
        body = body[:-1]
    return [cell.strip().strip("`").strip() for cell in body.split("|")]


def parse_tables(text: str) -> list[tuple[list[str], list[dict[str, str]]]]:
    lines = text.splitlines()
    tables = []
    i = 0
    while i < len(lines):
        if lines[i].strip().startswith("|") and i + 1 < len(lines):
            sep = lines[i + 1].strip()
            if re.match(r"^\|?[\s:|-]+\|?$", sep) and "-" in sep:
                headers = split_row(lines[i])
                rows = []
                j = i + 2
                while j < len(lines) and lines[j].strip().startswith("|"):
                    cells = split_row(lines[j])
                    if len(cells) != len(headers):
                        raise ValueError("bảng Markdown có số cột không khớp header")
                    rows.append(dict(zip(headers, cells)))
                    j += 1
                tables.append((headers, rows))
                i = j
                continue
        i += 1
    return tables


def find_table(tables, required: set[str], label: str):
    matches = [(headers, rows) for headers, rows in tables if required <= set(headers)]
    if len(matches) != 1:
        raise ValueError(f"{label}: cần đúng một bảng có cột {sorted(required)}")
    return matches[0]


def section_table(text: str, title: str, required: set[str], label: str):
    sections = split_sections(text)
    titles = [name for name in sections if name.strip() == title]
    if len(titles) != 1:
        raise ValueError(f"{label}: cần đúng một section '## {title}'")
    tables = parse_tables("\n".join(sections[titles[0]]))
    return find_table(tables, required, label)


def select_row(rows, key: str, value: str, label: str) -> dict[str, str]:
    found = [row for row in rows if row.get(key) == value]
    if not found:
        raise ValueError(f"{label}: không thấy {key}={value}")
    if len(found) > 1:
        raise ValueError(f"{label}: {key}={value} bị trùng")
    return found[0]


def split_sections(text: str) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {}
    current = None
    for line in text.splitlines():
        match = re.match(r"^##\s+(.+?)\s*$", line)
        if match:
            current = match.group(1)
            if current in sections:
                raise ValueError(f"section H2 bị trùng: {current}")
            sections[current] = []
        elif current is not None:
            sections[current].append(line)
    return sections


def section_values(sections: dict[str, list[str]], prefix: str) -> list[str]:
    titles = [title for title in sections if title.startswith(prefix)]
    if len(titles) != 1:
        raise ValueError(f"cần đúng một section '{prefix}'")
    values = []
    for raw in sections[titles[0]]:
        line = raw.strip()
        if not line or line.startswith(">"):
            continue
        line = re.sub(r"^[-*]\s+", "", line).strip()
        if line:
            values.append(line)
    return values


def inline_text(values: list[str], label: str) -> str:
    if not values:
        raise ValueError(f"{label}: không có nội dung đã duyệt")
    for value in values:
        if PLACEHOLDER_RE.search(value):
            raise ValueError(f"{label}: còn placeholder chưa điền: {value}")
    return "; ".join(values)


def parse_repo_row(text: str, stage: str) -> dict:
    sections = split_sections(text)
    titles = [t for t in sections if t.startswith("7. Repo")]
    if len(titles) != 1:
        raise ValueError("cần đúng một section '7. Repo'")
    tables = parse_tables("\n".join(sections[titles[0]]))
    headers, rows = find_table(
        tables, {"Stage", "Repo", "Repo root", "Workspace dự kiến"}, "Repo"
    )
    return select_row(rows, "Stage", stage, "Repo")


def parse_repo_workspace(text: str, stage: str) -> str:
    value = parse_repo_row(text, stage).get("Workspace dự kiến", "").strip()
    if PLACEHOLDER_RE.search(value):
        return ""
    return value


def lstat_regular(value: str, label: str) -> Path:
    path = Path(value)
    if not path.is_absolute():
        raise ValueError(f"{label} phải là đường dẫn tuyệt đối: {value}")
    try:
        info = path.lstat()
    except OSError as exc:
        raise ValueError(f"không lstat được {label}: {exc}") from exc
    if stat.S_ISLNK(info.st_mode):
        raise ValueError(f"{label} không được là symlink: {path}")
    if not stat.S_ISREG(info.st_mode):
        raise ValueError(f"{label} phải là regular file: {path}")
    return Path(os.path.realpath(path))


def lstat_dir(value: str, label: str) -> Path:
    path = Path(value)
    if not path.is_absolute():
        raise ValueError(f"{label} phải là đường dẫn tuyệt đối: {value}")
    try:
        info = path.lstat()
    except OSError as exc:
        raise ValueError(f"không lstat được {label}: {exc}") from exc
    if stat.S_ISLNK(info.st_mode):
        raise ValueError(f"{label} không được là symlink: {path}")
    if not stat.S_ISDIR(info.st_mode):
        raise ValueError(f"{label} phải là directory: {path}")
    return Path(os.path.realpath(path))


def contained(path: Path, roots) -> bool:
    resolved = Path(os.path.realpath(path))
    return any(resolved == root or root in resolved.parents for root in roots)


def parse_artifacts(text: str, stage: str, roots=None) -> str:
    sections = split_sections(text)
    titles = [t for t in sections if t.startswith("6. Tham chiếu UI/scenario")]
    if len(titles) != 1:
        raise ValueError("cần đúng một section '6. Tham chiếu UI/scenario'")
    buckets = {"UI handover": [], "Scenario": [], "Khác": []}
    for raw in sections[titles[0]]:
        line = re.sub(r"^[-*]\s+", "", raw.strip())
        match = re.match(r"^(UI handover|Scenario|Khác)\s*:\s*(.+)$", line)
        if not match:
            continue
        key, value = match.group(1), match.group(2).strip()
        if not value or PLACEHOLDER_RE.search(value):
            continue
        buckets[key].append(value)

    chosen = list(buckets["Khác"])
    if stage == "GĐ1":
        chosen = buckets["UI handover"] + chosen
    elif stage == "GĐ2":
        chosen = buckets["Scenario"] + chosen
    else:
        chosen = buckets["UI handover"] + buckets["Scenario"] + chosen
    resolved = []
    for value in chosen:
        if not Path(value).is_absolute():
            raise ValueError(f"artifact phải là đường dẫn tuyệt đối: {value}")
        path = Path(os.path.realpath(value))
        if roots is not None and not contained(path, roots):
            raise ValueError(f"artifact nằm ngoài trusted root: {path}")
        resolved.append(str(path))
    return ", ".join(resolved)


def parse_task_thread(direction_text: str) -> str:
    values = []
    for line in direction_text.splitlines():
        match = re.match(r"^\s*[-*]?\s*Task/Thread:\s*(.+?)\s*$", line)
        if match:
            value = match.group(1).strip()
            if value and not PLACEHOLDER_RE.search(value):
                values.append(value)
    unique = sorted(set(values))
    if len(unique) > 1:
        raise ValueError("direction có nhiều Task/Thread khác nhau")
    return unique[0] if unique else ""


def absolute_file(value: str, label: str) -> str:
    path = Path(value)
    if not path.is_absolute():
        raise ValueError(f"{label} phải là đường dẫn tuyệt đối: {value}")
    path = path.resolve()
    if not path.is_file():
        raise ValueError(f"{label} không phải file thường: {path}")
    return str(path)


def build_data(args) -> dict[str, str]:
    order_path = lstat_regular(args.order_file, "order")
    state_path = lstat_regular(args.state_file, "state")
    order_text = read_text(order_path, "order")
    state_text = read_text(state_path, "state")

    order_fm = parse_frontmatter(order_text, "order")
    state_fm = parse_frontmatter(state_text, "state")

    if order_fm.get("order") != args.order:
        raise ValueError("order frontmatter không khớp --order")
    if not ORDER_RE.match(args.order):
        raise ValueError(f"order id không hợp lệ: {args.order}")

    stage_token = STAGES.get(args.stage)
    if not stage_token:
        raise ValueError(f"stage không hợp lệ: {args.stage}")
    match = DISPATCH_RE.match(args.dispatch_ref)
    if not match:
        raise ValueError("dispatch_ref sai format")
    if match.group(1) != ORDER_RE.match(args.order).group(1):
        raise ValueError("dispatch_ref không khớp order token")
    if match.group(2) != stage_token:
        raise ValueError("dispatch_ref không khớp stage token")

    _, order_rows = section_table(state_text, "Orders", {"order", "file", "route"}, "Orders")
    order_row = select_row(order_rows, "order", args.order, "Orders")
    _, stage_rows = section_table(
        state_text, "Stages", {"order", "stage", "dispatch_ref"}, "Stages"
    )
    stage_matches = [r for r in stage_rows if r.get("order") == args.order and r.get("stage") == args.stage]
    if not stage_matches:
        raise ValueError(f"Stages: không thấy order={args.order} stage={args.stage}")
    if len(stage_matches) > 1:
        raise ValueError(f"Stages: order={args.order} stage={args.stage} bị trùng")
    stage_row = stage_matches[0]

    for row_label, row in (("Orders", order_row), ("Stages", stage_row)):
        state_ref = row.get("dispatch_ref", "").strip()
        if state_ref and state_ref != args.dispatch_ref:
            raise ValueError(f"{row_label}: dispatch_ref state không khớp")

    if order_row.get("file", "").strip():
        if Path(order_row["file"]).resolve() != order_path:
            raise ValueError("Orders.file không khớp --order-file")

    order_route = order_fm.get("route", "").strip()
    state_route = order_row.get("route", "").strip()
    if order_route and state_route and order_route != state_route:
        raise ValueError("route order/state không khớp")
    route = state_route or order_route
    if not route:
        raise ValueError("thiếu route")
    route_stages = [
        "direct" if item.strip() == "đi thẳng" else item.strip()
        for item in route.split("→")
    ]
    if args.stage not in route_stages:
        raise ValueError(f"stage {args.stage} không thuộc route {route}")

    artifact_root = state_fm.get("artifact_root", "").strip()
    if not artifact_root:
        raise ValueError("state thiếu artifact_root")
    artifact_root_path = lstat_dir(artifact_root, "artifact_root")
    if not contained(order_path, [artifact_root_path]):
        raise ValueError("order phải nằm dưới artifact_root")
    if not contained(state_path, [artifact_root_path]):
        raise ValueError("state phải nằm dưới artifact_root")

    state_direction = state_fm.get("direction", "").strip()
    order_direction = order_fm.get("direction", "").strip()
    if state_direction and order_direction and Path(state_direction).resolve() != Path(order_direction).resolve():
        raise ValueError("direction order/state không khớp")
    direction_path = lstat_regular(state_direction or order_direction, "direction")
    if not contained(direction_path, [artifact_root_path]):
        raise ValueError("direction phải nằm dưới artifact_root")
    direction = str(direction_path)
    direction_text = read_text(direction_path, "direction")

    try:
        agent_map = parse_inline_map(state_fm["agent_map"], "agent_map")
        gates = parse_inline_map(state_fm["gates"], "gates")
    except KeyError as exc:
        raise ValueError(f"state thiếu {exc.args[0]}") from exc
    agent = agent_map.get(args.stage, "").strip()
    if not agent:
        raise ValueError(f"agent_map thiếu stage {args.stage}")
    if PLACEHOLDER_RE.search(agent):
        raise ValueError("agent_map còn placeholder chưa điền")
    if not agent.startswith("factory-"):
        raise ValueError(f"agent phải là ID Factory (factory-*): {agent}")
    row_owner = stage_row.get("owner", "").strip()
    if row_owner and row_owner != agent:
        raise ValueError("Stages.owner không khớp agent_map")

    gate = stage_row.get("gate", "").strip() or STAGE_GATE[args.stage]
    if gate not in GATE_VALUES:
        raise ValueError(f"gate không hợp lệ: {gate}")
    gate_owner = stage_row.get("gate_owner", "").strip()
    state_gate_owner = gates.get(gate, "").strip()
    if gate_owner and state_gate_owner and gate_owner != state_gate_owner:
        raise ValueError("Stages.gate_owner không khớp state.gates")
    gate_owner = gate_owner or state_gate_owner
    if not gate_owner:
        raise ValueError(f"thiếu gate_owner cho gate {gate}")
    if PLACEHOLDER_RE.search(gate_owner):
        raise ValueError("gate_owner còn placeholder chưa điền")

    repo_root_value = parse_repo_row(order_text, args.stage).get("Repo root", "").strip()
    if not repo_root_value or PLACEHOLDER_RE.search(repo_root_value):
        raise ValueError(f"order §7 thiếu Repo root cho stage {args.stage}")
    repo_root = lstat_dir(repo_root_value, "Repo root")
    state_workspace = stage_row.get("workspace", "").strip()
    order_workspace = parse_repo_workspace(order_text, args.stage)
    if state_workspace and order_workspace:
        if Path(os.path.realpath(state_workspace)) != Path(os.path.realpath(order_workspace)):
            raise ValueError("workspace state/order không khớp")
    workspace = state_workspace or order_workspace
    if not workspace or not Path(workspace).is_absolute():
        raise ValueError("workspace phải là đường dẫn tuyệt đối từ state/order")
    if PLACEHOLDER_RE.search(workspace):
        raise ValueError("workspace còn placeholder chưa điền")
    workspace_path = lstat_dir(workspace, "workspace")
    if not contained(workspace_path, [repo_root]):
        raise ValueError("workspace phải nằm dưới Repo root của stage")

    scope = inline_text(section_values(split_sections(order_text), "3. Phạm vi"), "Phạm vi")
    done_when = inline_text(
        section_values(split_sections(order_text), "5. Kết quả / tiêu chí nghiệm thu"),
        "Kết quả / tiêu chí nghiệm thu",
    )
    objective = section_values(split_sections(order_text), "2. Mục tiêu")
    if not objective:
        raise ValueError("Mục tiêu: không có nội dung đã duyệt")
    if any(PLACEHOLDER_RE.search(value) for value in objective):
        raise ValueError("Mục tiêu: còn placeholder chưa điền")
    context = "\n".join(f"- {value}" for value in objective)

    return {
        "artifact_root": str(artifact_root_path),
        "order": args.order,
        "stage": args.stage,
        "dispatch_ref": args.dispatch_ref,
        "route": route,
        "gate": gate,
        "gate_owner": gate_owner,
        "agent": agent,
        "workspace": str(workspace_path),
        "state": str(state_path),
        "direction": direction,
        "order_file": str(order_path),
        "artifacts": parse_artifacts(order_text, args.stage, [artifact_root_path, repo_root]),
        "task_thread": parse_task_thread(direction_text),
        "scope": scope,
        "done_when": done_when,
        "context": context,
    }


def write_data(data: dict[str, str], output_dir_arg: str) -> Path:
    output_dir = Path(output_dir_arg)
    if not output_dir.is_absolute():
        raise ValueError("output-dir phải là đường dẫn tuyệt đối")
    if not output_dir.is_dir():
        raise ValueError(f"output-dir không phải directory: {output_dir}")
    try:
        fd, name = tempfile.mkstemp(
            prefix="stage-brief-data-", suffix=".json", dir=str(output_dir)
        )
    except OSError as exc:
        raise ValueError(f"không tạo được file dữ liệu: {exc}") from exc
    path = Path(name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
    except OSError as exc:
        try:
            path.unlink()
        except OSError:
            pass
        raise ValueError(f"không ghi được file dữ liệu: {exc}") from exc
    return path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Chuẩn bị JSON cho render-stage-brief từ order + factory state."
    )
    parser.add_argument("--order-file", required=True)
    parser.add_argument("--state-file", required=True)
    parser.add_argument("--order", required=True)
    parser.add_argument("--stage", required=True, choices=sorted(STAGES))
    parser.add_argument("--dispatch-ref", required=True)
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args(argv)

    try:
        data = build_data(args)
        path = write_data(data, args.output_dir)
    except ValueError as exc:
        return fail(str(exc))

    print(json.dumps({"brief_data_json": str(path)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
