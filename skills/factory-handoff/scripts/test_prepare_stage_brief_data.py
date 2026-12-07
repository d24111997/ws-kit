#!/usr/bin/env python3
"""Behavioral tests for prepare-stage-brief-data.py (canonical docs -> JSON data)."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
PREPARE = SCRIPTS / "prepare-stage-brief-data.py"
RENDER = SCRIPTS / "render-stage-brief.py"
TEMPLATE = SCRIPTS.parent / "assets" / "stage-brief-template.txt"

ORDER_HEADERS = [
    "order", "file", "route", "status", "depends_on", "stage_summary",
    "owner", "session", "workspace", "dispatch_ref", "dispatch_mode",
    "session_verified", "gate_owner", "waiting_on", "next", "evidence",
    "payload_digest", "blocked_reason", "updated_at",
]
STAGE_HEADERS = [
    "order", "stage", "status", "owner", "session", "workspace",
    "dispatch_ref", "session_verified", "gate", "gate_owner", "waiting_on",
    "evidence", "evidence_realpath", "payload_digest", "digest_at",
    "assurance", "approved_by", "approval_source", "verified_by", "at",
]


def table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for row in rows:
        lines.append("| " + " | ".join(row.get(h, "") for h in headers) + " |")
    return "\n".join(lines)


def write_fixture(tmp):
    root = Path(tmp)
    artifacts = root / "artifacts"
    artifacts.mkdir()
    direction = root / "direction.md"
    order = root / "order-07-ui-shell.md"
    state = root / "factory-state.md"

    direction.write_text(
        "# Direction\n\n- Task/Thread: T-237 / TH-82\n", encoding="utf-8"
    )
    order.write_text(
        "---\n"
        "order: order-07-ui-shell\n"
        f"direction: {direction}\n"
        "route: GĐ1→GĐ2→GĐ3\n"
        "status: draft\n"
        "depends_on: []\n"
        "gates:\n"
        "  ui: người làm\n"
        "---\n\n"
        "## 2. Mục tiêu\n\n"
        "- Dựng UI shell cho màn hình chính\n"
        "- Hiển thị trạng thái tải và lỗi\n\n"
        "## 3. Phạm vi\n\n"
        "- Chỉ màn hình chính\n"
        "- Không đổi API\n\n"
        "## 5. Kết quả / tiêu chí nghiệm thu\n\n"
        "- AC1: màn hình chính render\n"
        "- AC2: trạng thái lỗi hiển thị\n\n"
        "## 6. Tham chiếu UI/scenario\n\n"
        f"- UI handover: {root}/ui-handover-main.md\n"
        f"- Scenario: {root}/scenario/SCN-main.md\n"
        f"- Khác: {root}/design.md\n\n"
        "## 7. Repo\n\n"
        "| Stage | Repo | Repo root | Workspace dự kiến |\n"
        "|---|---|---|---|\n"
        f"| GĐ1 | fe | {root}/fe | {root}/fe |\n"
        f"| GĐ2 | docs | {root}/docs | {root}/docs |\n"
        f"| GĐ3 | fe | {root}/fe | {root}/fe |\n",
        encoding="utf-8",
    )
    order_row = {
        "order": "order-07-ui-shell",
        "file": str(order),
        "route": "GĐ1→GĐ2→GĐ3",
        "status": "queued",
        "dispatch_ref": "",
        "gate_owner": "người làm",
    }
    stage_row = {
        "order": "order-07-ui-shell",
        "stage": "GĐ1",
        "status": "pending",
        "owner": "rei",
        "workspace": f"{root}/fe",
        "dispatch_ref": "",
        "session_verified": "false",
        "gate": "ui",
        "gate_owner": "người làm",
    }
    state.write_text(
        "---\n"
        f"artifact_root: {artifacts}\n"
        f"direction: {direction}\n"
        "status: ordered\n"
        "agent_map: {GĐ1: rei, GĐ2: bard, GĐ3: jack, direct: jack}\n"
        "gates: {ui: người làm, scenario: người làm, tech: ori, direct: người làm}\n"
        "revision: 1\n"
        "updated_at: 2026-12-06T00:00:00+07:00\n"
        "---\n\n"
        "## Orders\n\n"
        + table(ORDER_HEADERS, [order_row])
        + "\n\n## Stages\n\n"
        + table(STAGE_HEADERS, [stage_row])
        + "\n",
        encoding="utf-8",
    )
    return {
        "root": root,
        "artifacts": artifacts,
        "direction": direction,
        "order": order,
        "state": state,
    }


def run_prepare(paths, stage="GĐ1", dispatch_ref="d-07-gd1-abcd1234", output_dir=None):
    return subprocess.run(
        [
            sys.executable,
            str(PREPARE),
            "--order-file",
            str(paths["order"]),
            "--state-file",
            str(paths["state"]),
            "--order",
            "order-07-ui-shell",
            "--stage",
            stage,
            "--dispatch-ref",
            dispatch_ref,
            "--output-dir",
            str(output_dir or paths["artifacts"]),
        ],
        capture_output=True,
    )


class PrepareStageBriefDataTest(unittest.TestCase):
    def test_builds_renderer_data_from_canonical_order_and_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            proc = run_prepare(paths)
            self.assertEqual(proc.returncode, 0, proc.stderr.decode())
            payload = json.loads(proc.stdout.decode())
            self.assertEqual(set(payload), {"brief_data_json"})
            data_path = Path(payload["brief_data_json"])
            self.assertTrue(data_path.is_absolute())
            self.assertEqual(data_path.stat().st_mode & 0o077, 0)
            data = json.loads(data_path.read_text(encoding="utf-8"))

            self.assertEqual(data["artifact_root"], str(paths["artifacts"]))
            self.assertEqual(data["order"], "order-07-ui-shell")
            self.assertEqual(data["stage"], "GĐ1")
            self.assertEqual(data["dispatch_ref"], "d-07-gd1-abcd1234")
            self.assertEqual(data["route"], "GĐ1→GĐ2→GĐ3")
            self.assertEqual(data["gate"], "ui")
            self.assertEqual(data["gate_owner"], "người làm")
            self.assertEqual(data["agent"], "rei")
            self.assertEqual(data["workspace"], f"{paths['root']}/fe")
            self.assertEqual(data["state"], str(paths["state"].resolve()))
            self.assertEqual(data["direction"], str(paths["direction"].resolve()))
            self.assertEqual(data["order_file"], str(paths["order"].resolve()))
            self.assertEqual(
                data["artifacts"],
                f"{paths['root']}/ui-handover-main.md, {paths['root']}/design.md",
            )
            self.assertEqual(data["task_thread"], "T-237 / TH-82")
            self.assertEqual(data["scope"], "Chỉ màn hình chính; Không đổi API")
            self.assertEqual(
                data["done_when"],
                "AC1: màn hình chính render; AC2: trạng thái lỗi hiển thị",
            )
            self.assertEqual(
                data["context"],
                "- Dựng UI shell cho màn hình chính\n- Hiển thị trạng thái tải và lỗi",
            )

    def test_duplicate_order_row_fails_without_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            text = paths["state"].read_text(encoding="utf-8")
            row = next(line for line in text.splitlines() if line.startswith("| order-07-ui-shell |"))
            paths["state"].write_text(text.replace(row, row + "\n" + row), encoding="utf-8")
            proc = run_prepare(paths)
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(proc.stdout, b"")
            self.assertIn("Orders", proc.stderr.decode("utf-8"))
            self.assertEqual(os.listdir(paths["artifacts"]), [])

    def test_duplicate_stage_row_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            text = paths["state"].read_text(encoding="utf-8")
            row = next(
                line
                for line in text.splitlines()
                if line.startswith("| order-07-ui-shell | GĐ1 |")
            )
            paths["state"].write_text(text.replace(row, row + "\n" + row), encoding="utf-8")
            proc = run_prepare(paths)
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(proc.stdout, b"")
            self.assertIn("Stages", proc.stderr.decode("utf-8"))

    def test_gd2_uses_scenario_artifact_and_stage_workspace(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            text = paths["state"].read_text(encoding="utf-8")
            gd1_row = next(
                line
                for line in text.splitlines()
                if line.startswith("| order-07-ui-shell | GĐ1 |")
            )
            gd2_row = table(
                STAGE_HEADERS,
                [
                    {
                        "order": "order-07-ui-shell",
                        "stage": "GĐ2",
                        "status": "pending",
                        "owner": "bard",
                        "workspace": f"{paths['root']}/docs",
                        "dispatch_ref": "",
                        "session_verified": "false",
                        "gate": "scenario",
                        "gate_owner": "người làm",
                    }
                ],
            ).splitlines()[2]
            paths["state"].write_text(
                text.replace(gd1_row, gd1_row + "\n" + gd2_row, 1), encoding="utf-8"
            )
            proc = run_prepare(
                paths, stage="GĐ2", dispatch_ref="d-07-gd2-abcd1234"
            )
            self.assertEqual(proc.returncode, 0, proc.stderr.decode())
            data = json.loads(
                Path(json.loads(proc.stdout.decode())["brief_data_json"]).read_text(
                    encoding="utf-8"
                )
            )
            self.assertEqual(data["agent"], "bard")
            self.assertEqual(data["gate"], "scenario")
            self.assertEqual(data["workspace"], f"{paths['root']}/docs")
            self.assertEqual(
                data["artifacts"],
                f"{paths['root']}/scenario/SCN-main.md, {paths['root']}/design.md",
            )

    def test_gd3_uses_jack_and_ori_gate_owner(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            text = paths["state"].read_text(encoding="utf-8")
            gd1_row = next(
                line
                for line in text.splitlines()
                if line.startswith("| order-07-ui-shell | GĐ1 |")
            )
            gd3_row = table(
                STAGE_HEADERS,
                [
                    {
                        "order": "order-07-ui-shell",
                        "stage": "GĐ3",
                        "status": "pending",
                        "owner": "jack",
                        "workspace": f"{paths['root']}/fe",
                        "dispatch_ref": "",
                        "session_verified": "false",
                        "gate": "tech",
                        "gate_owner": "ori",
                    }
                ],
            ).splitlines()[2]
            paths["state"].write_text(
                text.replace(gd1_row, gd1_row + "\n" + gd3_row, 1), encoding="utf-8"
            )
            proc = run_prepare(
                paths, stage="GĐ3", dispatch_ref="d-07-gd3-abcd1234"
            )
            self.assertEqual(proc.returncode, 0, proc.stderr.decode())
            data = json.loads(
                Path(json.loads(proc.stdout.decode())["brief_data_json"]).read_text(
                    encoding="utf-8"
                )
            )
            self.assertEqual(data["agent"], "jack")
            self.assertEqual(data["gate"], "tech")
            self.assertEqual(data["gate_owner"], "ori")
            self.assertEqual(data["workspace"], f"{paths['root']}/fe")
            self.assertEqual(data["artifacts"], f"{paths['root']}/design.md")

    def test_missing_scope_section_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            text = paths["order"].read_text(encoding="utf-8")
            paths["order"].write_text(
                text.replace(
                    "## 3. Phạm vi\n\n- Chỉ màn hình chính\n- Không đổi API\n\n",
                    "## 3. Phạm vi\n\n",
                ),
                encoding="utf-8",
            )
            proc = run_prepare(paths)
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(proc.stdout, b"")
            self.assertIn("Phạm vi", proc.stderr.decode("utf-8"))
            self.assertEqual(os.listdir(paths["artifacts"]), [])

    def test_malformed_order_frontmatter_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            text = paths["order"].read_text(encoding="utf-8")
            paths["order"].write_text(
                text.replace("  ui: người làm\n---\n", "  ui: người làm\n", 1),
                encoding="utf-8",
            )
            proc = run_prepare(paths)
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(proc.stdout, b"")
            self.assertIn("frontmatter", proc.stderr.decode("utf-8"))
            self.assertEqual(os.listdir(paths["artifacts"]), [])

    def test_missing_stage_row_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            proc = run_prepare(
                paths, stage="GĐ2", dispatch_ref="d-07-gd2-abcd1234"
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(proc.stdout, b"")
            self.assertIn("Stages", proc.stderr.decode("utf-8"))
            self.assertEqual(os.listdir(paths["artifacts"]), [])

    def test_dispatch_ref_mismatch_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            text = paths["state"].read_text(encoding="utf-8")
            paths["state"].write_text(
                text.replace(
                    "|  | false | ui |", "| d-07-gd1-deadbeef | false | ui |", 1
                ),
                encoding="utf-8",
            )
            proc = run_prepare(paths)
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(proc.stdout, b"")
            self.assertIn("dispatch_ref", proc.stderr.decode("utf-8"))

    def test_optional_task_thread_and_stage_artifacts_can_be_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            paths["direction"].write_text("# Direction\n", encoding="utf-8")
            text = paths["order"].read_text(encoding="utf-8")
            paths["order"].write_text(
                text.replace(
                    f"- UI handover: {paths['root']}/ui-handover-main.md\n", ""
                ).replace(
                    f"- Khác: {paths['root']}/design.md\n", ""
                ),
                encoding="utf-8",
            )
            proc = run_prepare(paths)
            self.assertEqual(proc.returncode, 0, proc.stderr.decode())
            data = json.loads(
                Path(json.loads(proc.stdout.decode())["brief_data_json"]).read_text(
                    encoding="utf-8"
                )
            )
            self.assertEqual(data["task_thread"], "")
            self.assertEqual(data["artifacts"], "")

    def test_prepared_data_feeds_existing_renderer(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_fixture(tmp)
            prepare = run_prepare(paths)
            self.assertEqual(prepare.returncode, 0, prepare.stderr.decode())
            data_path = json.loads(prepare.stdout.decode())["brief_data_json"]

            render = subprocess.run(
                [
                    sys.executable,
                    str(RENDER),
                    "--template",
                    str(TEMPLATE),
                    "--draft-dir",
                    tmp,
                ],
                input=Path(data_path).read_bytes(),
                capture_output=True,
            )
            self.assertEqual(render.returncode, 0, render.stderr.decode())
            draft = Path(json.loads(render.stdout.decode())["draft_path"])
            text = draft.read_text(encoding="utf-8")
            self.assertIn(f"artifact_root: {paths['artifacts']}", text)
            self.assertIn("task_thread: T-237 / TH-82", text)
            self.assertIn("scope: Chỉ màn hình chính; Không đổi API", text)


if __name__ == "__main__":
    unittest.main()
