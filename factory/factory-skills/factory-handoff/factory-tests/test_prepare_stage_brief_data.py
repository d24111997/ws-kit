#!/usr/bin/env python3
"""Behavioral tests for prepare-stage-brief-data.py (JSON canonical inputs)."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "factory-scripts"
PREPARE = SCRIPTS / "factory-prepare-stage-brief-data.py"
RENDER = SCRIPTS / "factory-render-stage-brief.py"
TEMPLATE = SCRIPTS.parent / "factory-assets" / "factory-stage-brief-template.txt"
AT = "2026-12-06T00:00:00+07:00"
DISPATCH = {"GĐ1": "d-07-gd1-abcd1234", "GĐ2": "d-07-gd2-abcd1234",
            "GĐ3": "d-07-gd3-abcd1234", "direct": "d-07-direct-abcd1234"}


def dump(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_fixture(tmp):
    root = Path(tmp)
    artifacts = root / "artifacts"
    artifacts.mkdir()
    fe = root / "fe"
    fe.mkdir()
    docs = root / "docs"
    docs.mkdir()
    direction_json = artifacts / "direction.json"
    direction_md = artifacts / "direction.md"
    order = artifacts / "order-07-ui-shell.json"
    state = artifacts / "factory-state.json"

    direction_md.write_text(
        "# Direction\n\n## 3. Phạm vi\n\n- KHÔNG được đọc\n", encoding="utf-8"
    )
    dump(direction_json, {
        "schema": "factory-direction/v2",
        "name": "ui-shell",
        "status": "approved-do",
        "created_by": "factory-ori",
        "route": "GĐ1→GĐ2→GĐ3",
        "approvers": {"ui": "người làm", "scenario": "người làm",
                        "tech": "factory-ori", "direct": "người làm"},
        "task_thread": "T-237 / TH-82",
        "approval": {
            "decision": "approved-do", "quote": "Duyệt", "source": "direct-session",
            "channel": "factory-chat", "assurance": "self-attested",
            "approved_by": "người làm", "at": AT,
        },
        "updated_at": AT,
    })
    dump(order, {
        "schema": "factory-order/v1",
        "order": "order-07-ui-shell",
        "direction": str(direction_md),
        "direction_metadata": str(direction_json),
        "route": "GĐ1→GĐ2→GĐ3",
        "objective": ["Dựng UI shell cho màn hình chính", "Hiển thị trạng thái tải và lỗi"],
        "scope": ["Chỉ màn hình chính", "Không đổi API"],
        "out_of_scope": [],
        "acceptance_criteria": [
            {"id": "AC1", "text": "màn hình chính render"},
            {"id": "AC2", "text": "trạng thái lỗi hiển thị"},
        ],
        "references": {
            "ui_handover": [str(artifacts / "ui-handover-main.md")],
            "scenario": [str(artifacts / "scenario" / "SCN-main.md")],
            "other": [str(artifacts / "design.md")],
        },
        "repo_map": [
            {"stage": "GĐ1", "repo": "fe", "repo_root": str(fe), "expected_workspace": str(fe)},
            {"stage": "GĐ2", "repo": "docs", "repo_root": str(docs), "expected_workspace": str(docs)},
            {"stage": "GĐ3", "repo": "fe", "repo_root": str(fe), "expected_workspace": str(fe)},
        ],
        "depends_on": [],
        "supersedes": [],
        "created_at": AT,
    })
    dump(state, {
        "schema": "factory-state/v3",
        "artifact_root": str(artifacts),
        "direction": str(direction_md),
        "direction_metadata": str(direction_json),
        "direction_status": "ordered",
        "agent_map": {"GĐ1": "factory-rei", "GĐ2": "factory-bard",
                      "GĐ3": "factory-jack", "direct": "factory-jack"},
        "approvers": {"ui": "người làm", "scenario": "người làm",
                        "tech": "factory-ori", "direct": "người làm"},
        "channels": {"exchange": "session-chat", "approval": "session-chat"},
        "revision": 1,
        "updated_at": AT,
        "orders": [{
            "order": "order-07-ui-shell", "file": str(order), "status": "queued",
            "owner": "factory-ori", "waiting_on": "", "next": "",
            "blocked_reason": None, "updated_at": AT,
        }],
        "stages": [
            {"order": "order-07-ui-shell", "stage": "GĐ1", "status": "pending",
             "owner": "factory-rei", "session": "", "workspace": str(fe),
             "dispatch_ref": "", "dispatch_mode": "", "session_verified": False,
             "approval": "ui", "approver": "người làm", "waiting_on": "", "updated_at": AT},
            {"order": "order-07-ui-shell", "stage": "GĐ2", "status": "pending",
             "owner": "factory-bard", "session": "", "workspace": str(docs),
             "dispatch_ref": "", "dispatch_mode": "", "session_verified": False,
             "approval": "scenario", "approver": "người làm", "waiting_on": "", "updated_at": AT},
            {"order": "order-07-ui-shell", "stage": "GĐ3", "status": "pending",
             "owner": "factory-jack", "session": "", "workspace": str(fe),
             "dispatch_ref": "", "dispatch_mode": "", "session_verified": False,
             "approval": "tech", "approver": "factory-ori", "waiting_on": "", "updated_at": AT},
        ],
        "handover": [],
        "blocked": [],
        "approvals": [],
        "changes": [],
    })
    return {"root": root, "artifacts": artifacts, "fe": fe, "docs": docs,
            "direction_json": direction_json, "direction_md": direction_md,
            "order": order, "state": state}


def run_prepare(paths, stage="GĐ1", dispatch_ref=None, output_dir=None, order_file=None):
    return subprocess.run(
        [
            sys.executable, str(PREPARE),
            "--order-file", str(order_file or paths["order"]),
            "--state-file", str(paths["state"]),
            "--order", "order-07-ui-shell",
            "--stage", stage,
            "--dispatch-ref", dispatch_ref or DISPATCH[stage],
            "--output-dir", str(output_dir or paths["artifacts"]),
        ],
        capture_output=True,
    )


class PrepareStageBriefDataTest(unittest.TestCase):
    def build(self, paths, stage="GĐ1", dispatch_ref=None):
        proc = run_prepare(paths, stage, dispatch_ref)
        self.assertEqual(proc.returncode, 0, proc.stderr.decode())
        payload = json.loads(proc.stdout.decode())
        return payload, load(Path(payload["brief_data_json"]))

    def test_builds_data_from_json_and_ignores_markdown(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            payload, data = self.build(paths)
            self.assertEqual(set(payload), {"brief_data_json"})
            data_path = Path(payload["brief_data_json"])
            self.assertTrue(data_path.is_absolute())
            self.assertEqual(data_path.stat().st_mode & 0o077, 0)
            self.assertEqual(data["artifact_root"], str(paths["artifacts"].resolve()))
            self.assertEqual(data["order"], "order-07-ui-shell")
            self.assertEqual(data["stage"], "GĐ1")
            self.assertEqual(data["dispatch_ref"], "d-07-gd1-abcd1234")
            self.assertEqual(data["route"], "GĐ1→GĐ2→GĐ3")
            self.assertEqual(data["approval"], "ui")
            self.assertEqual(data["approver"], "người làm")
            self.assertEqual(data["exchange_channel"], "session-chat")
            self.assertEqual(data["approval_channel"], "session-chat")
            self.assertEqual(data["agent"], "factory-rei")
            self.assertEqual(data["workspace"], str(paths["fe"].resolve()))
            self.assertEqual(data["state"], str(paths["state"].resolve()))
            self.assertEqual(data["task_thread"], "T-237 / TH-82")
            self.assertEqual(data["scope"], "Chỉ màn hình chính; Không đổi API")
            self.assertEqual(data["done_when"],
                             "AC1: màn hình chính render; AC2: trạng thái lỗi hiển thị")
            self.assertEqual(
                data["context"],
                "- Dựng UI shell cho màn hình chính\n- Hiển thị trạng thái tải và lỗi",
            )
            self.assertEqual(
                data["artifacts"],
                f"{paths['artifacts'].resolve()}/ui-handover-main.md, "
                f"{paths['artifacts'].resolve()}/design.md",
            )
            self.assertNotIn("KHÔNG được đọc", json.dumps(data, ensure_ascii=False))

    def test_refuses_state_without_channels(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            state = load(paths["state"])
            del state["channels"]
            dump(paths["state"], state)
            proc = run_prepare(paths)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("channels", proc.stderr.decode())
            self.assertEqual(
                [p.name for p in paths["artifacts"].glob("stage-brief-data-*")], []
            )

    def test_refuses_channels_missing_a_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            state = load(paths["state"])
            del state["channels"]["approval"]
            dump(paths["state"], state)
            proc = run_prepare(paths)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("channels", proc.stderr.decode())

    def test_refuses_empty_channel_value(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            state = load(paths["state"])
            state["channels"]["exchange"] = "   "
            dump(paths["state"], state)
            proc = run_prepare(paths)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("channels", proc.stderr.decode())

    def test_refuses_placeholder_channel_value(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            state = load(paths["state"])
            state["channels"]["approval"] = "<kênh duyệt>"
            dump(paths["state"], state)
            proc = run_prepare(paths)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("channels", proc.stderr.decode())

    def test_refuses_direction_not_approved_do(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            direction = load(paths["direction_json"])
            direction["status"] = "awaiting-user"
            dump(paths["direction_json"], direction)
            proc = run_prepare(paths)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("approved-do", proc.stderr.decode())
            self.assertEqual(
                [p.name for p in paths["artifacts"].glob("stage-brief-data-*")], []
            )

    def test_refuses_direction_without_approval_record(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            direction = load(paths["direction_json"])
            direction["approval"] = None
            dump(paths["direction_json"], direction)
            proc = run_prepare(paths)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("approval", proc.stderr.decode())
            self.assertEqual(
                [p.name for p in paths["artifacts"].glob("stage-brief-data-*")], []
            )

    def test_markdown_state_and_order_views_do_not_feed_brief(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            (paths["artifacts"] / "factory-state.md").write_text(
                "# State\n\nagent: factory-bard\nworkspace: /tmp\n", encoding="utf-8"
            )
            (paths["artifacts"] / "order-07-ui-shell.md").write_text(
                "# Order\n\nscope: PHẠM VI GIẢ\n", encoding="utf-8"
            )
            _, data = self.build(paths)
            self.assertEqual(data["agent"], "factory-rei")
            self.assertEqual(data["scope"], "Chỉ màn hình chính; Không đổi API")
            self.assertNotIn("PHẠM VI GIẢ", json.dumps(data, ensure_ascii=False))

    def test_gd2_uses_scenario_artifact_and_stage_workspace(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            _, data = self.build(paths, stage="GĐ2")
            self.assertEqual(data["agent"], "factory-bard")
            self.assertEqual(data["approval"], "scenario")
            self.assertEqual(data["workspace"], str(paths["docs"].resolve()))
            self.assertEqual(
                data["artifacts"],
                f"{paths['artifacts'].resolve()}/scenario/SCN-main.md, "
                f"{paths['artifacts'].resolve()}/design.md",
            )

    def test_gd3_uses_jack_ori_approval_and_all_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            _, data = self.build(paths, stage="GĐ3")
            self.assertEqual(data["agent"], "factory-jack")
            self.assertEqual(data["approval"], "tech")
            self.assertEqual(data["approver"], "factory-ori")
            self.assertEqual(
                data["artifacts"],
                f"{paths['artifacts'].resolve()}/ui-handover-main.md, "
                f"{paths['artifacts'].resolve()}/scenario/SCN-main.md, "
                f"{paths['artifacts'].resolve()}/design.md",
            )

    def test_direct_stage_uses_direct_approval(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            state = load(paths["state"])
            state["stages"] = [{
                "order": "order-07-ui-shell", "stage": "direct", "status": "pending",
                "owner": "factory-jack", "session": "", "workspace": str(paths["fe"]),
                "dispatch_ref": "", "dispatch_mode": "", "session_verified": False,
                "approval": "direct", "approver": "người làm", "waiting_on": "", "updated_at": AT,
            }]
            order = load(paths["order"])
            order["route"] = "direct"
            order["repo_map"] = [{"stage": "direct", "repo": "fe", "repo_root": str(paths["fe"]),
                                  "expected_workspace": str(paths["fe"])}]
            dump(paths["order"], order)
            dump(paths["state"], state)
            _, data = self.build(paths, stage="direct")
            self.assertEqual(data["approval"], "direct")
            self.assertEqual(data["agent"], "factory-jack")
            self.assertEqual(
                data["artifacts"],
                f"{paths['artifacts'].resolve()}/ui-handover-main.md, "
                f"{paths['artifacts'].resolve()}/scenario/SCN-main.md, "
                f"{paths['artifacts'].resolve()}/design.md",
            )

    def test_order_file_must_match_state_orders_pointer(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            alt = paths["artifacts"] / "alt"
            alt.mkdir()
            copy = alt / "order-07-ui-shell.json"
            copy.write_bytes(paths["order"].read_bytes())
            state = load(paths["state"])
            state["orders"][0]["file"] = str(copy)
            dump(paths["state"], state)
            proc = run_prepare(paths)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("state.orders", proc.stderr.decode())

    def test_order_file_stem_must_match_order_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            alt = paths["artifacts"] / "alt"
            alt.mkdir()
            renamed = alt / "order-07-other.json"
            renamed.write_bytes(paths["order"].read_bytes())
            state = load(paths["state"])
            state["orders"][0]["file"] = str(renamed)
            dump(paths["state"], state)
            proc = run_prepare(paths, order_file=renamed)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("tên file", proc.stderr.decode())

    def test_duplicate_stage_row_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            state = load(paths["state"])
            state["stages"].append(dict(state["stages"][0]))
            dump(paths["state"], state)
            proc = run_prepare(paths)
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(proc.stdout, b"")
            self.assertIn("Stages", proc.stderr.decode())
            self.assertEqual([p.name for p in paths["artifacts"].glob("stage-brief-data-*")], [])

    def test_missing_stage_row_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            state = load(paths["state"])
            state["stages"] = [row for row in state["stages"] if row["stage"] != "GĐ2"]
            dump(paths["state"], state)
            proc = run_prepare(paths, stage="GĐ2")
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("stage", proc.stderr.decode())

    def test_order_route_not_containing_stage_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            order = load(paths["order"])
            order["route"] = "GĐ1"
            dump(paths["order"], order)
            proc = run_prepare(paths, stage="GĐ2")
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("route", proc.stderr.decode())

    def test_workspace_outside_repo_root_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            state = load(paths["state"])
            state["stages"][0]["workspace"] = str(paths["docs"])
            dump(paths["state"], state)
            proc = run_prepare(paths)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("workspace", proc.stderr.decode())

    def test_artifact_outside_roots_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            order = load(paths["order"])
            order["references"]["other"] = ["/etc/hosts"]
            dump(paths["order"], order)
            proc = run_prepare(paths)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("artifact", proc.stderr.decode())

    def test_symlink_state_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            link = paths["root"] / "state-link.json"
            link.symlink_to(paths["state"])
            proc = run_prepare(paths)  # baseline
            self.assertEqual(proc.returncode, 0, proc.stderr.decode())
            proc = subprocess.run(
                [
                    sys.executable, str(PREPARE),
                    "--order-file", str(paths["order"]),
                    "--state-file", str(link),
                    "--order", "order-07-ui-shell",
                    "--stage", "GĐ1",
                    "--dispatch-ref", DISPATCH["GĐ1"],
                    "--output-dir", str(paths["artifacts"].resolve()),
                ],
                capture_output=True,
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("symlink", proc.stderr.decode())

    def test_broken_state_json_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            paths["state"].write_text("{not json", encoding="utf-8")
            proc = run_prepare(paths)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("JSON", proc.stderr.decode())

    def test_dispatch_ref_mismatch_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            state = load(paths["state"])
            state["stages"][0]["dispatch_ref"] = "d-07-gd1-deadbeef"
            dump(paths["state"], state)
            proc = run_prepare(paths)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("dispatch_ref", proc.stderr.decode())

    def test_agent_map_value_must_use_factory_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            state = load(paths["state"])
            state["agent_map"]["GĐ1"] = "rei"
            dump(paths["state"], state)
            proc = run_prepare(paths)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("agent", proc.stderr.decode())

    def test_optional_task_thread_and_artifacts_can_be_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            direction = load(paths["direction_json"])
            direction["task_thread"] = ""
            dump(paths["direction_json"], direction)
            order = load(paths["order"])
            order["references"] = {"ui_handover": [], "scenario": [], "other": []}
            dump(paths["order"], order)
            _, data = self.build(paths)
            self.assertEqual(data["task_thread"], "")
            self.assertEqual(data["artifacts"], "")

    def test_prepared_data_feeds_existing_renderer(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            payload, _ = self.build(paths)
            render = subprocess.run(
                [sys.executable, str(RENDER), "--template", str(TEMPLATE), "--draft-dir", tmp],
                input=Path(payload["brief_data_json"]).read_bytes(),
                capture_output=True,
            )
            self.assertEqual(render.returncode, 0, render.stderr.decode())
            draft = Path(json.loads(render.stdout.decode())["draft_path"])
            text = draft.read_text(encoding="utf-8")
            self.assertIn("task_thread: T-237 / TH-82", text)
            self.assertIn("scope: Chỉ màn hình chính; Không đổi API", text)
            self.assertIn("exchange_channel: session-chat", text)
            self.assertIn("approval_channel: session-chat", text)


if __name__ == "__main__":
    unittest.main()
