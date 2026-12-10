#!/usr/bin/env python3
"""Prepare render-stage-brief JSON data from approved order + factory state.

Usage:
    python3 prepare-stage-brief-data.py \
        --order-file <abs order-*.json> \
        --state-file <abs factory-state.json> \
        --order <order-id> --stage <GĐ1|GĐ2|GĐ3|direct> \
        --dispatch-ref <d-NN-token-xxxxxxxx> \
        --output-dir <abs existing dir>

Reads canonical JSON only (`factory-order/v1`, `factory-state/v3`,
`factory-ori-direction/v2`). Markdown files are never parsed. On success creates a
private unique JSON file and prints exactly ``{"brief_data_json": "<absolute
path>"}``. It never opens sessions, writes state/canonical briefs, summarises,
or invents values.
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
STAGE_APPROVAL = {"GĐ1": "ui", "GĐ2": "scenario", "GĐ3": "tech", "direct": "direct"}
DISPATCH_RE = re.compile(r"^d-([0-9]{2})-(gd1|gd2|gd3|direct)-([a-z0-9]{8})$")
ORDER_RE = re.compile(r"^order-([0-9]{2})-[a-z0-9-]+$")
APPROVAL_VALUES = {"ui", "scenario", "tech", "direct"}
PLACEHOLDER_RE = re.compile(r"<[^>]+>")
ORDER_SCHEMA = "factory-order/v1"
STATE_SCHEMA = "factory-state/v3"
DIRECTION_SCHEMA = "factory-ori-direction/v2"


def fail(message: str) -> int:
    print(f"prepare-stage-brief-data: {message}", file=sys.stderr)
    return 2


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


def read_json(path: Path, label: str, schema: str) -> dict:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"không đọc được {label}: {exc}") from exc
    if "\x00" in text:
        raise ValueError(f"{label} chứa NUL")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{label} không phải JSON hợp lệ: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"{label} phải là JSON object")
    if data.get("schema") != schema:
        raise ValueError(f"{label} sai schema: {data.get('schema')!r}, cần {schema}")
    return data


def contained(path: Path, roots) -> bool:
    resolved = Path(os.path.realpath(path))
    return any(resolved == root or root in resolved.parents for root in roots)


def require(cond: bool, message: str) -> None:
    if not cond:
        raise ValueError(message)


def text(value, label: str) -> str:
    require(isinstance(value, str) and value.strip() != "", f"{label} không được rỗng")
    require(not PLACEHOLDER_RE.search(value), f"{label} còn placeholder")
    return value


def channel_value(state: dict, key: str) -> str:
    channels = state.get("channels")
    require(isinstance(channels, dict), "state.channels phải là object")
    value = channels.get(key)
    require(isinstance(value, str) and value.strip() != "",
            f"state.channels.{key} không được rỗng")
    require(not PLACEHOLDER_RE.search(value), f"state.channels.{key} còn placeholder")
    return value.strip()


def route_stages(value, label: str) -> list:
    require(isinstance(value, str) and value.strip() != "", f"{label} không được rỗng")
    parts = [item.strip() for item in value.split("→")]
    require(all(parts), f"{label} có stage rỗng")
    for stage in parts:
        require(stage in STAGES, f"{label} có stage lạ: {stage}")
    require(len(set(parts)) == len(parts), f"{label} bị trùng stage")
    if "direct" in parts:
        require(parts == ["direct"], f"{label}: direct phải đứng một mình")
    return parts


def select_stage(state: dict, order: str, stage: str) -> dict:
    require(isinstance(state.get("stages"), list), "state.stages phải là mảng")
    rows = [
        row for row in state["stages"]
        if isinstance(row, dict) and row.get("order") == order and row.get("stage") == stage
    ]
    require(bool(rows), f"Stages: không thấy order={order} stage={stage}")
    require(len(rows) == 1, f"Stages: order={order} stage={stage} bị trùng")
    return rows[0]


def validate_direction(direction: dict) -> None:
    require(direction.get("status") == "approved-do", "direction chưa approved-do")
    approval = direction.get("approval")
    require(isinstance(approval, dict), "direction thiếu approval")
    require(approval.get("source") == "direct-session", "direction approval sai nguồn")
    require(not PLACEHOLDER_RE.search(str(approval.get("quote", ""))),
            "direction approval thiếu lời duyệt")


def build_data(args) -> dict[str, str]:
    order_path = lstat_regular(args.order_file, "order")
    state_path = lstat_regular(args.state_file, "state")
    order = read_json(order_path, "order", ORDER_SCHEMA)
    state = read_json(state_path, "state", STATE_SCHEMA)
    exchange_channel = channel_value(state, "exchange")
    approval_channel = channel_value(state, "approval")

    require(order.get("order") == args.order, "order JSON không khớp --order")
    require(order_path.stem == args.order, "tên file order không khớp order id")
    order_rows = [
        row for row in state.get("orders", [])
        if isinstance(row, dict) and row.get("order") == args.order
    ]
    require(len(order_rows) == 1, "State: cần đúng một hàng order khớp --order")
    require(
        Path(os.path.realpath(str(order_rows[0].get("file", "")))) == order_path,
        "order file không khớp state.orders[].file",
    )
    order_match = ORDER_RE.match(args.order)
    require(order_match is not None, f"order id không hợp lệ: {args.order}")

    stage_token = STAGES.get(args.stage)
    require(stage_token is not None, f"stage không hợp lệ: {args.stage}")
    match = DISPATCH_RE.match(args.dispatch_ref)
    require(match is not None, "dispatch_ref sai format")
    require(match.group(1) == order_match.group(1), "dispatch_ref không khớp order token")
    require(match.group(2) == stage_token, "dispatch_ref không khớp stage token")

    route_list = route_stages(order.get("route"), "order.route")
    require(args.stage in route_list, f"stage {args.stage} không thuộc route {order.get('route')}")

    artifact_root = lstat_dir(state.get("artifact_root"), "artifact_root")
    require(contained(order_path, [artifact_root]), "order phải nằm dưới artifact_root")
    require(contained(state_path, [artifact_root]), "state phải nằm dưới artifact_root")

    direction_path = lstat_regular(state.get("direction_metadata"), "direction")
    require(contained(direction_path, [artifact_root]), "direction phải nằm dưới artifact_root")
    direction = read_json(direction_path, "direction", DIRECTION_SCHEMA)
    validate_direction(direction)

    stage_row = select_stage(state, args.order, args.stage)

    state_ref = stage_row.get("dispatch_ref", "")
    require(not state_ref or state_ref == args.dispatch_ref,
            "Stages: dispatch_ref state không khớp")

    agent_map = state.get("agent_map")
    require(isinstance(agent_map, dict), "state thiếu agent_map")
    agent = agent_map.get(args.stage)
    require(isinstance(agent, str) and agent.startswith("factory-"),
            f"agent phải là ID Factory (factory-*): {agent!r}")
    require(not PLACEHOLDER_RE.search(agent), "agent còn placeholder chưa điền")
    owner = stage_row.get("owner", "")
    require(not owner or owner == agent, "Stages.owner không khớp agent_map")

    approval = stage_row.get("approval") or STAGE_APPROVAL[args.stage]
    require(approval in APPROVAL_VALUES, f"approval không hợp lệ: {approval}")
    require(approval == STAGE_APPROVAL[args.stage], f"approval {approval} không khớp stage {args.stage}")
    approvers = state.get("approvers") if isinstance(state.get("approvers"), dict) else {}
    stage_approver = text(stage_row.get("approver", ""), "Stages.approver") \
        if stage_row.get("approver") else ""
    state_approver = approvers.get(approval, "")
    if stage_approver and state_approver:
        require(stage_approver == state_approver, "Stages.approver không khớp state.approvers")
    approver = stage_approver or state_approver
    require(bool(approver), f"thiếu approver cho approval {approval}")
    text(approver, "approver")

    repo_map = order.get("repo_map")
    require(isinstance(repo_map, list), "order.repo_map phải là mảng")
    repo_rows = [row for row in repo_map if row.get("stage") == args.stage]
    require(len(repo_rows) == 1, f"repo_map thiếu hàng cho stage {args.stage}")
    repo_root = lstat_dir(repo_rows[0].get("repo_root"), "Repo root")
    expected_workspace = repo_rows[0].get("expected_workspace", "")

    state_workspace = stage_row.get("workspace", "")
    if state_workspace:
        require(Path(state_workspace).is_absolute(), "workspace phải là đường dẫn tuyệt đối")
    if expected_workspace:
        require(Path(expected_workspace).is_absolute(), "workspace phải là đường dẫn tuyệt đối")
    if state_workspace and expected_workspace:
        require(Path(os.path.realpath(state_workspace)) == Path(os.path.realpath(expected_workspace)),
                "workspace state/order không khớp")
    workspace = state_workspace or expected_workspace
    require(bool(workspace), "workspace phải là đường dẫn tuyệt đối từ state/order")
    require(not PLACEHOLDER_RE.search(workspace), "workspace còn placeholder chưa điền")
    workspace_path = lstat_dir(workspace, "workspace")
    require(contained(workspace_path, [repo_root]),
            "workspace phải nằm dưới Repo root của stage")

    references = order.get("references")
    require(isinstance(references, dict), "order.references phải là object")
    buckets = {
        "ui_handover": references.get("ui_handover", []),
        "scenario": references.get("scenario", []),
        "other": references.get("other", []),
    }
    for key, values in buckets.items():
        require(isinstance(values, list), f"order.references.{key} phải là mảng")
    if args.stage == "GĐ1":
        chosen = buckets["ui_handover"] + buckets["other"]
    elif args.stage == "GĐ2":
        chosen = buckets["scenario"] + buckets["other"]
    else:
        chosen = buckets["ui_handover"] + buckets["scenario"] + buckets["other"]
    artifacts = []
    for value in chosen:
        require(isinstance(value, str) and Path(value).is_absolute(),
                f"artifact phải là đường dẫn tuyệt đối: {value}")
        require(not PLACEHOLDER_RE.search(value), f"artifact còn placeholder: {value}")
        resolved = Path(os.path.realpath(value))
        require(contained(resolved, [artifact_root, repo_root]),
                f"artifact nằm ngoài trusted root: {resolved}")
        artifacts.append(str(resolved))

    objective = order.get("objective")
    scope = order.get("scope")
    criteria = order.get("acceptance_criteria")
    require(isinstance(objective, list) and objective, "order.objective không được rỗng")
    require(isinstance(scope, list) and scope, "order.scope không được rỗng")
    require(isinstance(criteria, list) and criteria, "order.acceptance_criteria không được rỗng")
    for value in objective:
        text(value, "order.objective")
    for value in scope:
        text(value, "order.scope")
    for item in criteria:
        require(isinstance(item, dict), "acceptance_criteria phải là object")
        text(item.get("id"), "AC id")
        text(item.get("text"), f"{item.get('id')}.text")

    task_thread = direction.get("task_thread", "")
    require(isinstance(task_thread, str), "direction.task_thread phải là string")

    return {
        "artifact_root": str(artifact_root),
        "order": args.order,
        "stage": args.stage,
        "dispatch_ref": args.dispatch_ref,
        "route": order["route"],
        "approval": approval,
        "approver": approver,
        "exchange_channel": exchange_channel,
        "approval_channel": approval_channel,
        "agent": agent,
        "workspace": str(workspace_path),
        "state": str(state_path),
        "direction": str(direction_path),
        "order_file": str(order_path),
        "artifacts": ", ".join(artifacts),
        "task_thread": task_thread,
        "scope": "; ".join(scope),
        "done_when": "; ".join(f"{item['id']}: {item['text']}" for item in criteria),
        "context": "\n".join(f"- {value}" for value in objective),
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
