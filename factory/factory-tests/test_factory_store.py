#!/usr/bin/env python3
"""Behavioral tests for factory-store.py (JSON canonical store)."""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "factory-scripts"
STORE = SCRIPTS / "factory-store.py"
AT = "2026-12-01T10:00:00+07:00"
AT2 = "2026-12-01T11:00:00+07:00"


def run(*args):
    return subprocess.run(
        [sys.executable, str(STORE), *map(str, args)],
        capture_output=True,
        text=True,
    )


class StoreCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.root = self.base / "artifacts"
        self.root.mkdir()
        self.fe = self.base / "fe"
        self.fe.mkdir()
        self.docs = self.base / "docs"
        self.docs.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    # -- fixtures ---------------------------------------------------------

    def init_direction(self, route="GĐ1→GĐ2→GĐ3", **extra):
        args = [
            "direction", "init",
            "--artifact-root", self.root,
            "--name", "persistent-json",
            "--route", route,
            "--task-thread", "T-237 / TH-82",
        ]
        proc = run(*args, *extra)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads((self.root / "direction.json").read_text())

    def approve(self, decision="approved-do", quote="Duyệt hướng này",
                channel="phiên-chat-hiện-tại", **extra):
        return run(
            "direction", "approve",
            "--artifact-root", self.root,
            "--decision", decision,
            "--approved-by", "người làm",
            "--quote", quote,
            "--at", AT,
            "--channel", channel,
            *extra,
        )

    def direction(self):
        return json.loads((self.root / "direction.json").read_text())

    def write_approved_direction(self, **approval_over):
        self.init_direction()
        data = self.direction()
        approval = {
            "decision": "approved-do",
            "quote": "Duyệt hướng này",
            "source": "direct-session",
            "channel": "factory-chat",
            "assurance": "self-attested",
            "approved_by": "người làm",
            "at": AT,
        }
        approval.update(approval_over)
        for key in [key for key, value in approval.items() if value is None]:
            del approval[key]
        data["status"] = "approved-do"
        data["approval"] = approval
        (self.root / "direction.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        return data

    def order_doc(self, **over):
        doc = {
            "schema": "factory-order/v1",
            "order": "order-01-khoi-tao",
            "direction": str(self.root / "direction.md"),
            "direction_metadata": str(self.root / "direction.json"),
            "route": "GĐ1→GĐ2→GĐ3",
            "objective": ["Dựng màn hình danh sách đơn hàng"],
            "scope": ["Màn hình danh sách", "Bộ lọc trạng thái"],
            "out_of_scope": [],
            "acceptance_criteria": [
                {"id": "AC1", "text": "Màn hình render danh sách"},
                {"id": "AC2", "text": "Bộ lọc trả đúng kết quả"},
            ],
            "references": {"ui_handover": [], "scenario": [], "other": []},
            "repo_map": [
                {"stage": "GĐ1", "repo": "fe", "repo_root": str(self.fe),
                 "expected_workspace": str(self.fe)},
                {"stage": "GĐ2", "repo": "docs", "repo_root": str(self.docs),
                 "expected_workspace": str(self.docs)},
                {"stage": "GĐ3", "repo": "fe", "repo_root": str(self.fe),
                 "expected_workspace": str(self.fe)},
            ],
            "depends_on": [],
            "supersedes": [],
            "created_at": AT,
        }
        doc.update(over)
        return doc

    def write_order(self, doc=None, name="draft-order-01.json"):
        doc = doc or self.order_doc()
        drafts = self.base / "drafts"
        drafts.mkdir(exist_ok=True)
        path = drafts / name
        path.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
        return run("order", "write", "--artifact-root", self.root, "--input", path)

    def init_state(self, *extra):
        order_path = self.root / "order-01-khoi-tao.json"
        return run(
            "state", "init",
            "--artifact-root", self.root,
            "--direction-file", self.root / "direction.json",
            "--order-file", order_path,
            *extra,
        )

    def state(self):
        return json.loads((self.root / "factory-state.json").read_text())

    def handover(self, expect="1", **over):
        args = {
            "--order": "order-01-khoi-tao",
            "--stage": "GĐ1",
            "--session-id": "ses_ui01",
            "--workspace": str(self.fe),
            "--dispatch-ref": "d-01-gd1-abcd1234",
            "--dispatch-mode": "cli",
            "--at": AT,
        }
        args.update(over)
        flat = []
        for key, value in args.items():
            flat.extend([key, value])
        return run(
            "state", "handover", "--artifact-root", self.root,
            "--expect-revision", expect, *flat,
        )

    def evidence_row(self, **over):
        row = {
            "approval": "ui",
            "result": "approved",
            "evidence": [str(self.root / "ui-handover-main.md")],
            "evidence_kind": "single",
            "payload_digest": "sha256:" + "a" * 64,
            "assurance": "self-attested",
            "approved_by": "người làm",
            "approval_source": "direct-session",
            "verified_by": "self-attested",
            "session": "ses_ui01",
            "revision": 2,
            "at": AT2,
        }
        row.update(over)
        path = self.root / "factory-evidence.json"
        data = {"schema": "factory-evidence/v2", "order": "order-01-khoi-tao",
                "revision": row["revision"], "approvals": [row], "history": [],
                "references": []}
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return row

    def record_approval(self, approval="ui", result="approved", evidence=None, expect="2", at=AT2, **over):
        if approval == "ui" and evidence is None:
            evidence = self.root / "ui-handover-main.md"
        return run(
            "state", "approve", "--artifact-root", self.root,
            "--order", "order-01-khoi-tao", "--stage", "GĐ1",
            "--approval", approval, "--result", result,
            "--evidence", evidence, "--at", at,
            "--expect-revision", expect, *over,
        )


class DirectionTest(StoreCase):
    def test_init_writes_schema_route_and_default_approvers(self):
        data = self.init_direction()
        self.assertEqual(data["schema"], "factory-direction/v2")
        self.assertEqual(data["status"], "awaiting-user")
        self.assertEqual(data["route"], "GĐ1→GĐ2→GĐ3")
        self.assertEqual(data["task_thread"], "T-237 / TH-82")
        self.assertIsNone(data["approval"])
        self.assertEqual(data["approvers"]["tech"], "factory-ori")
        self.assertEqual(data["approvers"]["ui"], "người làm")
        self.assertEqual(set(data["approvers"]), {"ui", "scenario", "tech", "direct"})

    def test_init_rejects_duplicate_route_stage(self):
        proc = run(
            "direction", "init", "--artifact-root", self.root, "--name", "x",
            "--route", "GĐ1→GĐ1",
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("route-invalid", proc.stderr)
        self.assertFalse((self.root / "direction.json").exists())

    def test_init_rejects_direct_mixed_with_stages(self):
        proc = run(
            "direction", "init", "--artifact-root", self.root, "--name", "x",
            "--route", "direct→GĐ1",
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("route-invalid", proc.stderr)

    def test_init_rejects_out_of_order_route(self):
        proc = run(
            "direction", "init", "--artifact-root", self.root, "--name", "x",
            "--route", "GĐ3→GĐ1",
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("route-invalid", proc.stderr)
        self.assertFalse((self.root / "direction.json").exists())

    def test_approve_records_approval_without_session(self):
        self.init_direction()
        proc = self.approve()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = self.direction()
        self.assertEqual(data["status"], "approved-do")
        approval = data["approval"]
        self.assertEqual(approval["decision"], "approved-do")
        self.assertEqual(approval["quote"], "Duyệt hướng này")
        self.assertEqual(approval["source"], "direct-session")
        self.assertEqual(approval["channel"], "phiên-chat-hiện-tại")
        self.assertEqual(approval["assurance"], "self-attested")
        self.assertEqual(approval["approved_by"], "người làm")
        self.assertEqual(approval["at"], AT)
        self.assertNotIn("session", approval)

    def test_approve_rejects_second_approval(self):
        self.init_direction()
        self.assertEqual(self.approve().returncode, 0)
        again = self.approve()
        self.assertNotEqual(again.returncode, 0)
        self.assertIn("direction-status", again.stderr)
        self.assertEqual(self.direction()["approval"]["at"], AT)

    def test_approve_rejects_empty_quote(self):
        self.init_direction()
        proc = self.approve(quote="   ")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("approval-invalid", proc.stderr)
        self.assertIsNone(self.direction()["approval"])

    def test_approve_requires_channel_label(self):
        self.init_direction()
        raw = (self.root / "direction.json").read_bytes()
        proc = run(
            "direction", "approve", "--artifact-root", self.root,
            "--decision", "approved-do", "--approved-by", "người làm",
            "--quote", "Duyệt hướng này", "--at", AT,
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("approval-invalid", proc.stderr)
        self.assertEqual((self.root / "direction.json").read_bytes(), raw)
        self.assertIsNone(self.direction()["approval"])

    def test_approve_stores_caller_channel_label(self):
        self.init_direction()
        proc = self.approve(channel="Telegram")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        approval = self.direction()["approval"]
        self.assertEqual(approval["channel"], "Telegram")
        self.assertNotIn("session", approval)
        self.assertNotIn("verified_by", approval)

    def test_approve_trims_channel_and_keeps_case(self):
        self.init_direction()
        proc = self.approve(channel="  Telegram • nhóm  ")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(self.direction()["approval"]["channel"], "Telegram • nhóm")

    def test_approve_rejects_blank_channel(self):
        self.init_direction()
        raw = (self.root / "direction.json").read_bytes()
        proc = self.approve(channel="   ")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("approval-invalid", proc.stderr)
        self.assertIsNone(self.direction()["approval"])
        self.assertEqual((self.root / "direction.json").read_bytes(), raw)

    def test_approve_rejects_channel_with_control_character(self):
        self.init_direction()
        proc = self.approve(channel="chat\nfactory")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("approval-invalid", proc.stderr)
        self.assertIsNone(self.direction()["approval"])

    def test_approve_rejects_placeholder_channel(self):
        self.init_direction()
        proc = self.approve(channel="<nhãn kênh do tầng gọi khai>")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("approval-invalid", proc.stderr)
        self.assertIsNone(self.direction()["approval"])

    def test_approve_rejects_channel_longer_than_128(self):
        self.init_direction()
        proc = self.approve(channel="k" * 129)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("approval-invalid", proc.stderr)
        self.assertIsNone(self.direction()["approval"])

    def test_approve_accepts_channel_at_max_length(self):
        self.init_direction()
        proc = self.approve(channel="k" * 128)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(len(self.direction()["approval"]["channel"]), 128)

    def test_approve_honours_expected_sha256(self):
        self.init_direction()
        raw = (self.root / "direction.json").read_bytes()
        good = hashlib.sha256(raw).hexdigest()
        bad = run(
            "direction", "approve", "--artifact-root", self.root,
            "--decision", "approved-do", "--approved-by", "người làm",
            "--quote", "ok", "--at", AT, "--channel", "phiên-chat-hiện-tại",
            "--expected-sha256", "0" * 64,
        )
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("stale-direction", bad.stderr)
        self.assertEqual((self.root / "direction.json").read_bytes(), raw)
        ok = run(
            "direction", "approve", "--artifact-root", self.root,
            "--decision", "approved-do", "--approved-by", "người làm",
            "--quote", "ok", "--at", AT, "--channel", "phiên-chat-hiện-tại",
            "--expected-sha256", good,
        )
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertEqual(self.direction()["status"], "approved-do")

    def test_show_accepts_approved_record_with_legacy_channel(self):
        self.write_approved_direction(channel="factory-chat")
        proc = run("direction", "show", "--artifact-root", self.root)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(proc.stdout)["approval"]["channel"], "factory-chat")

    def test_show_rejects_approved_record_without_channel(self):
        self.write_approved_direction(channel=None)
        proc = run("direction", "show", "--artifact-root", self.root)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("approval-invalid", proc.stderr)

    def test_show_rejects_approved_record_with_blank_channel(self):
        self.write_approved_direction(channel="   ")
        proc = run("direction", "show", "--artifact-root", self.root)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("approval-invalid", proc.stderr)

    def test_show_prints_json(self):
        self.init_direction()
        proc = run("direction", "show", "--artifact-root", self.root)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(proc.stdout)["schema"], "factory-direction/v2")

    def test_write_is_atomic_and_leaves_single_file(self):
        self.init_direction()
        self.assertEqual(self.approve().returncode, 0)
        names = sorted(p.name for p in self.root.iterdir() if p.is_file())
        self.assertEqual(names, ["direction.json"])
        json.loads((self.root / "direction.json").read_text())

    def test_show_rejects_relative_root(self):
        proc = run("direction", "show", "--artifact-root", "artifacts")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("path-invalid", proc.stderr)


class OrderTest(StoreCase):
    def setUp(self):
        super().setUp()
        self.init_direction()
        self.assertEqual(self.approve().returncode, 0)

    def test_write_creates_file_and_show_prints(self):
        proc = self.write_order(self.order_doc())
        self.assertEqual(proc.returncode, 0, proc.stderr)
        target = self.root / "order-01-khoi-tao.json"
        self.assertTrue(target.is_file())
        self.assertEqual(json.loads(target.read_text())["schema"], "factory-order/v1")
        shown = run("order", "show", "--order-file", target)
        self.assertEqual(shown.returncode, 0, shown.stderr)
        self.assertEqual(json.loads(shown.stdout)["order"], "order-01-khoi-tao")

    def test_write_requires_approved_direction(self):
        (self.root / "direction.json").unlink()
        proc = self.write_order(self.order_doc())
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("missing-canonical", proc.stderr)
        self.assertFalse((self.root / "order-01-khoi-tao.json").exists())

    def test_write_rejects_route_not_subsequence(self):
        (self.root / "direction.json").unlink()
        self.init_direction(route="GĐ1")
        self.assertEqual(self.approve().returncode, 0)
        proc = self.write_order(self.order_doc(
            route="GĐ2→GĐ3",
            repo_map=[
                {"stage": "GĐ2", "repo": "docs", "repo_root": str(self.docs),
                 "expected_workspace": str(self.docs)},
                {"stage": "GĐ3", "repo": "fe", "repo_root": str(self.fe),
                 "expected_workspace": str(self.fe)},
            ],
        ))
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("route-not-approved", proc.stderr)

    def test_write_rejects_route_outside_approved_set(self):
        proc = self.write_order(self.order_doc(
            route="GĐ1→GĐ3",
            repo_map=[
                {"stage": "GĐ1", "repo": "fe", "repo_root": str(self.fe),
                 "expected_workspace": str(self.fe)},
                {"stage": "GĐ3", "repo": "fe", "repo_root": str(self.fe),
                 "expected_workspace": str(self.fe)},
            ],
        ))
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("route-invalid", proc.stderr)
        self.assertFalse((self.root / "order-01-khoi-tao.json").exists())

    def test_write_accepts_contiguous_route_tail(self):
        proc = self.write_order(self.order_doc(
            route="GĐ2→GĐ3",
            repo_map=[
                {"stage": "GĐ2", "repo": "docs", "repo_root": str(self.docs),
                 "expected_workspace": str(self.docs)},
                {"stage": "GĐ3", "repo": "fe", "repo_root": str(self.fe),
                 "expected_workspace": str(self.fe)},
            ],
        ))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue((self.root / "order-01-khoi-tao.json").is_file())

    def test_write_rejects_placeholder_acceptance_criterion(self):
        doc = self.order_doc(acceptance_criteria=[{"id": "AC1", "text": "<điền>"}])
        proc = self.write_order(doc)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("schema-invalid", proc.stderr)

    def test_write_requires_one_repo_row_per_route_stage(self):
        doc = self.order_doc(repo_map=[
            {"stage": "GĐ1", "repo": "fe", "repo_root": str(self.fe),
             "expected_workspace": str(self.fe)},
        ])
        proc = self.write_order(doc)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("schema-invalid", proc.stderr)

    def test_write_rejects_workspace_outside_repo_root(self):
        doc = self.order_doc(repo_map=[
            {"stage": "GĐ1", "repo": "fe", "repo_root": str(self.fe),
             "expected_workspace": str(self.docs)},
            {"stage": "GĐ2", "repo": "docs", "repo_root": str(self.docs),
             "expected_workspace": str(self.docs)},
            {"stage": "GĐ3", "repo": "fe", "repo_root": str(self.fe),
             "expected_workspace": str(self.fe)},
        ])
        proc = self.write_order(doc)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("directory-not-allowed", proc.stderr)

    def test_write_rejects_self_dependency(self):
        doc = self.order_doc(depends_on=["order-01-khoi-tao"])
        proc = self.write_order(doc)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("schema-invalid", proc.stderr)

    def test_write_is_idempotent_when_identical(self):
        self.assertEqual(self.write_order(self.order_doc()).returncode, 0)
        target = self.root / "order-01-khoi-tao.json"
        before = target.read_bytes()
        again = self.write_order(self.order_doc(), name="draft-again.json")
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertEqual(target.read_bytes(), before)

    def test_write_rejects_conflict_without_overwrite(self):
        self.assertEqual(self.write_order(self.order_doc()).returncode, 0)
        target = self.root / "order-01-khoi-tao.json"
        before = target.read_bytes()
        changed = self.order_doc(scope=["Phạm vi khác"])
        proc = self.write_order(changed, name="draft-changed.json")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("order-conflict", proc.stderr)
        self.assertEqual(target.read_bytes(), before)

    def test_write_rejects_live_state_fields_in_order(self):
        proc = self.write_order(self.order_doc(status="done"))
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("schema-invalid", proc.stderr)


class StateTest(StoreCase):
    def setUp(self):
        super().setUp()
        self.init_direction()
        self.assertEqual(self.approve().returncode, 0)
        self.assertEqual(self.write_order().returncode, 0)

    def test_init_builds_revision_one_queued_pending_ordered(self):
        proc = self.init_state()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = self.state()
        self.assertEqual(data["schema"], "factory-state/v3")
        self.assertEqual(data["revision"], 1)
        self.assertEqual(data["direction_status"], "ordered")
        self.assertEqual(data["approvers"]["tech"], "factory-ori")
        self.assertEqual(len(data["orders"]), 1)
        self.assertEqual(data["orders"][0]["status"], "queued")
        self.assertEqual(len(data["stages"]), 3)
        self.assertTrue(all(row["status"] == "pending" for row in data["stages"]))
        self.assertEqual([row["stage"] for row in data["stages"]], ["GĐ1", "GĐ2", "GĐ3"])
        self.assertEqual(
            data["channels"],
            {"exchange": "session-chat", "approval": "session-chat"},
        )

    def test_show_reads_state_without_channels(self):
        self.assertEqual(self.init_state().returncode, 0)
        data = self.state()
        del data["channels"]
        (self.root / "factory-state.json").write_text(
            json.dumps(data, ensure_ascii=False), encoding="utf-8")
        proc = run("state", "show", "--artifact-root", self.root)
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_show_rejects_malformed_channels(self):
        self.assertEqual(self.init_state().returncode, 0)
        malformed = (
            None,
            "chat",
            {},
            {"exchange": "session-chat"},
            {"exchange": "", "approval": "session-chat"},
            {"exchange": "session-chat", "approval": 5},
        )
        for bad in malformed:
            data = self.state()
            data["channels"] = bad
            (self.root / "factory-state.json").write_text(
                json.dumps(data, ensure_ascii=False), encoding="utf-8")
            proc = run("state", "show", "--artifact-root", self.root)
            self.assertNotEqual(proc.returncode, 0, bad)
            self.assertIn("channels", proc.stderr)

    def test_init_refuses_when_state_exists(self):
        self.assertEqual(self.init_state().returncode, 0)
        before = (self.root / "factory-state.json").read_bytes()
        again = self.init_state()
        self.assertNotEqual(again.returncode, 0)
        self.assertIn("state-exists", again.stderr)
        self.assertEqual((self.root / "factory-state.json").read_bytes(), before)

    def test_init_rejects_dependency_cycle(self):
        (self.root / "order-01-khoi-tao.json").unlink()
        dep = self.order_doc(order="order-02-phu", depends_on=["order-01-khoi-tao"])
        self.assertEqual(self.write_order(dep, name="draft-02.json").returncode, 0)
        # order 01 depends on 02 needs rewrite: recreate with depends_on
        self.assertEqual(self.write_order(
            self.order_doc(depends_on=["order-02-phu"]), name="draft-01.json").returncode, 0)
        proc = run(
            "state", "init", "--artifact-root", self.root,
            "--direction-file", self.root / "direction.json",
            "--order-file", self.root / "order-01-khoi-tao.json",
            "--order-file", self.root / "order-02-phu.json",
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("[factory-store] schema-invalid:", proc.stderr)
        self.assertIn("chu trình", proc.stderr)
        self.assertFalse((self.root / "factory-state.json").exists())

    def test_init_requires_order_file_to_exist(self):
        proc = run(
            "state", "init", "--artifact-root", self.root,
            "--direction-file", self.root / "direction.json",
            "--order-file", self.root / "order-99-missing.json",
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("path-invalid", proc.stderr)

    def test_init_retry_after_partial_failure_uses_matching_files(self):
        second = self.order_doc(order="order-02-phu")
        self.assertEqual(self.write_order(second, name="draft-02.json").returncode, 0)
        first_path = self.root / "order-01-khoi-tao.json"
        second_path = self.root / "order-02-phu.json"
        first_bytes = first_path.read_bytes()
        second_bytes = second_path.read_bytes()
        failed = run(
            "state", "init", "--artifact-root", self.root,
            "--direction-file", self.root / "direction.json",
            "--order-file", first_path,
            "--order-file", self.root / "order-99-missing.json",
        )
        self.assertNotEqual(failed.returncode, 0)
        self.assertFalse((self.root / "factory-state.json").exists())
        self.assertEqual(first_path.read_bytes(), first_bytes)
        self.assertEqual(second_path.read_bytes(), second_bytes)
        retried = run(
            "state", "init", "--artifact-root", self.root,
            "--direction-file", self.root / "direction.json",
            "--order-file", first_path,
            "--order-file", second_path,
        )
        self.assertEqual(retried.returncode, 0, retried.stderr)
        data = self.state()
        self.assertEqual([row["order"] for row in data["orders"]],
                         ["order-01-khoi-tao", "order-02-phu"])
        self.assertEqual(len(data["stages"]), 6)

    def test_init_rejects_duplicate_order_files_without_write(self):
        path = self.root / "order-01-khoi-tao.json"
        proc = run(
            "state", "init", "--artifact-root", self.root,
            "--direction-file", self.root / "direction.json",
            "--order-file", path,
            "--order-file", path,
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("[factory-store] schema-invalid:", proc.stderr)
        self.assertIn("trùng", proc.stderr)
        self.assertFalse((self.root / "factory-state.json").exists())

    def test_approve_rejects_evidence_row_of_other_order(self):
        self.assertEqual(self.init_state().returncode, 0)
        self.assertEqual(self.handover().returncode, 0)
        (self.root / "ui-handover-main.md").write_text("# Handover\n", encoding="utf-8")
        self.evidence_row()
        data = json.loads((self.root / "factory-evidence.json").read_text())
        data["order"] = "order-02-khac"
        (self.root / "factory-evidence.json").write_text(json.dumps(data), encoding="utf-8")
        proc = self.record_approval(expect="2")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("state-evidence-mismatch", proc.stderr)
        self.assertEqual(self.state()["approvals"], [])

    def test_approve_rejects_cancelled_order(self):
        self.assertEqual(self.init_state().returncode, 0)
        data = self.state()
        data["orders"][0]["status"] = "cancelled"
        (self.root / "factory-state.json").write_text(json.dumps(data), encoding="utf-8")
        before = (self.root / "factory-state.json").read_bytes()
        proc = self.record_approval(expect="1")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("scope-change-rejected", proc.stderr)
        self.assertEqual((self.root / "factory-state.json").read_bytes(), before)

    def test_transition_from_cancelled_to_done_is_rejected(self):
        self.assertEqual(self.init_state().returncode, 0)
        data = self.state()
        data["orders"][0]["status"] = "cancelled"
        (self.root / "factory-state.json").write_text(json.dumps(data), encoding="utf-8")
        before = (self.root / "factory-state.json").read_bytes()
        proc = run(
            "state", "order-transition", "--artifact-root", self.root,
            "--order", "order-01-khoi-tao", "--to", "done",
            "--at", AT2, "--expect-revision", "1",
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("transition-invalid", proc.stderr)
        self.assertEqual((self.root / "factory-state.json").read_bytes(), before)

    def test_block_rejects_terminal_order(self):
        self.assertEqual(self.init_state().returncode, 0)
        data = self.state()
        data["orders"][0]["status"] = "done"
        (self.root / "factory-state.json").write_text(json.dumps(data), encoding="utf-8")
        before = (self.root / "factory-state.json").read_bytes()
        proc = run(
            "state", "block", "--artifact-root", self.root,
            "--order", "order-01-khoi-tao", "--stage", "GĐ1",
            "--reason", "missing-info", "--owner", "factory-ori",
            "--next-check", "x", "--at", AT2, "--expect-revision", "1",
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("scope-change-rejected", proc.stderr)
        self.assertEqual((self.root / "factory-state.json").read_bytes(), before)

    def test_approve_clears_stale_blocked_reason(self):
        self.assertEqual(self.init_state().returncode, 0)
        self.assertEqual(self.handover().returncode, 0)
        (self.root / "ui-handover-main.md").write_text("# Handover\n", encoding="utf-8")
        self.evidence_row()
        block = run(
            "state", "block", "--artifact-root", self.root,
            "--order", "order-01-khoi-tao", "--stage", "GĐ1",
            "--reason", "missing-info", "--owner", "factory-ori",
            "--next-check", "x", "--at", AT2, "--expect-revision", "2",
        )
        self.assertEqual(block.returncode, 0, block.stderr)
        proc = self.record_approval(expect="3")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = self.state()
        self.assertEqual(data["orders"][0]["status"], "waiting-approval")
        self.assertIsNone(data["orders"][0]["blocked_reason"])

    def test_handover_rejects_blocked_order(self):
        self.assertEqual(self.init_state().returncode, 0)
        self.assertEqual(self.handover().returncode, 0)
        block = run(
            "state", "block", "--artifact-root", self.root,
            "--order", "order-01-khoi-tao", "--stage", "GĐ1",
            "--reason", "missing-info", "--owner", "factory-ori",
            "--next-check", "x", "--at", AT2, "--expect-revision", "2",
        )
        self.assertEqual(block.returncode, 0, block.stderr)
        before = (self.root / "factory-state.json").read_bytes()
        proc = self.handover(expect="3", **{
            "--stage": "GĐ2", "--workspace": str(self.docs),
            "--dispatch-ref": "d-01-gd2-abcd1234", "--session-id": "ses_sc01",
        })
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("duplicate-trigger", proc.stderr)
        self.assertEqual((self.root / "factory-state.json").read_bytes(), before)

    def test_order_file_pointer_outside_root_is_rejected(self):
        self.assertEqual(self.init_state().returncode, 0)
        outside = self.base / "order-01-khoi-tao.json"
        outside.write_bytes((self.root / "order-01-khoi-tao.json").read_bytes())
        data = self.state()
        data["orders"][0]["file"] = str(outside)
        (self.root / "factory-state.json").write_text(json.dumps(data), encoding="utf-8")
        proc = self.handover(expect="1")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("path-invalid", proc.stderr)
        self.assertEqual(self.state()["stages"][0]["status"], "pending")

    def test_expect_revision_must_be_integer(self):
        self.assertEqual(self.init_state().returncode, 0)
        proc = self.handover(expect="abc")
        self.assertNotEqual(proc.returncode, 0)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("[factory-store] schema-invalid:", proc.stderr)

    def test_handover_writes_next_and_waiting_on(self):
        self.assertEqual(self.init_state().returncode, 0)
        proc = self.handover(**{"--next": "  mở GĐ1  ", "--waiting-on": " human "})
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = self.state()
        self.assertEqual(data["orders"][0]["next"], "mở GĐ1")
        self.assertEqual(data["orders"][0]["waiting_on"], "human")
        self.assertEqual(data["stages"][0]["waiting_on"], "human")

    def test_approve_empty_flag_clears_progress_fields(self):
        self.assertEqual(self.init_state().returncode, 0)
        self.assertEqual(self.handover(
            **{"--next": "x", "--waiting-on": "human"}).returncode, 0)
        (self.root / "ui-handover-main.md").write_text("# Handover\n", encoding="utf-8")
        self.evidence_row()
        proc = run(
            "state", "approve", "--artifact-root", self.root,
            "--order", "order-01-khoi-tao", "--stage", "GĐ1",
            "--approval", "ui", "--result", "approved",
            "--evidence", self.root / "ui-handover-main.md",
            "--next", "", "--waiting-on", "", "--at", AT2,
            "--expect-revision", "2",
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = self.state()
        self.assertEqual(data["orders"][0]["next"], "")
        self.assertEqual(data["orders"][0]["waiting_on"], "")
        self.assertEqual(data["stages"][0]["waiting_on"], "")

    def test_rejected_call_does_not_change_progress_fields(self):
        self.assertEqual(self.init_state().returncode, 0)
        before = (self.root / "factory-state.json").read_bytes()
        proc = self.handover(expect="9", **{"--next": "x", "--waiting-on": "human"})
        self.assertNotEqual(proc.returncode, 0)
        self.assertEqual((self.root / "factory-state.json").read_bytes(), before)

    def test_approve_at_before_evidence_at_is_rejected(self):
        self.assertEqual(self.init_state().returncode, 0)
        self.assertEqual(self.handover().returncode, 0)
        (self.root / "ui-handover-main.md").write_text("# Handover\n", encoding="utf-8")
        self.evidence_row(at=AT2)
        proc = self.record_approval(expect="2", at="2026-12-01T10:30:00+07:00")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("evidence.at", proc.stderr)
        self.assertEqual(self.state()["approvals"], [])

    def test_approve_at_in_future_is_rejected(self):
        self.assertEqual(self.init_state().returncode, 0)
        self.assertEqual(self.handover().returncode, 0)
        (self.root / "ui-handover-main.md").write_text("# Handover\n", encoding="utf-8")
        self.evidence_row()
        proc = self.record_approval(expect="2", at="2099-01-01T00:00:00+07:00")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("vượt hiện tại", proc.stderr)
        self.assertEqual(self.state()["approvals"], [])

    def test_state_symlink_is_rejected(self):
        self.assertEqual(self.init_state().returncode, 0)
        real = self.state()
        outside = self.base / "state-copy.json"
        outside.write_bytes((self.root / "factory-state.json").read_bytes())
        (self.root / "factory-state.json").unlink()
        (self.root / "factory-state.json").symlink_to(outside)
        proc = run("state", "show", "--artifact-root", self.root)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("symlink", proc.stderr)
        self.assertTrue(real)

    def test_lock_symlink_is_rejected_without_touching_target(self):
        self.assertEqual(self.init_state().returncode, 0)
        target = self.base / "lock-target"
        lock = self.root / "factory-state.json.lock"
        if lock.exists() or lock.is_symlink():
            lock.unlink()
        lock.symlink_to(target)
        proc = self.handover(expect="1")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("lock", proc.stderr)
        self.assertFalse(target.exists())

    def test_handover_sets_stage_in_progress_and_bumps_revision(self):
        self.assertEqual(self.init_state().returncode, 0)
        proc = self.handover()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = self.state()
        self.assertEqual(data["revision"], 2)
        stage = data["stages"][0]
        self.assertEqual(stage["status"], "in-progress")
        self.assertEqual(stage["session"], "ses_ui01")
        self.assertEqual(stage["workspace"], os.path.realpath(self.fe))
        self.assertEqual(stage["dispatch_ref"], "d-01-gd1-abcd1234")
        self.assertTrue(stage["session_verified"])
        self.assertEqual(data["handover"][0]["dispatch_ref"], "d-01-gd1-abcd1234")
        self.assertEqual(data["handover"][0]["agent"], "factory-rei")

    def test_handover_rejects_duplicate_dispatch_ref(self):
        self.assertEqual(self.init_state().returncode, 0)
        self.assertEqual(self.handover().returncode, 0)
        again = self.handover(expect="2")
        self.assertNotEqual(again.returncode, 0)
        self.assertIn("duplicate-dispatch", again.stderr)

    def test_handover_rejects_workspace_outside_repo_root(self):
        self.assertEqual(self.init_state().returncode, 0)
        proc = self.handover(**{"--workspace": str(self.docs)})
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("directory-not-allowed", proc.stderr)
        self.assertEqual(self.state()["revision"], 1)

    def test_handover_rejects_manual_session(self):
        self.assertEqual(self.init_state().returncode, 0)
        proc = self.handover(**{"--session": "manual"})
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("session-unverified", proc.stderr)

    def test_handover_rejects_approved_stage(self):
        self.assertEqual(self.init_state().returncode, 0)
        self.assertEqual(self.handover().returncode, 0)
        (self.root / "ui-handover-main.md").write_text("# Handover\n", encoding="utf-8")
        self.evidence_row()
        self.assertEqual(self.record_approval(expect="2").returncode, 0)
        before = (self.root / "factory-state.json").read_bytes()
        proc = self.handover(expect="3")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("duplicate-trigger", proc.stderr)
        self.assertEqual((self.root / "factory-state.json").read_bytes(), before)

    def test_handover_rejects_terminal_order(self):
        self.assertEqual(self.init_state().returncode, 0)
        data = self.state()
        data["orders"][0]["status"] = "done"
        (self.root / "factory-state.json").write_text(json.dumps(data), encoding="utf-8")
        before = (self.root / "factory-state.json").read_bytes()
        proc = self.handover(expect="1")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("scope-change-rejected", proc.stderr)
        self.assertEqual((self.root / "factory-state.json").read_bytes(), before)

    def test_approve_retry_after_revision_advance_is_noop(self):
        self.assertEqual(self.init_state().returncode, 0)
        self.assertEqual(self.handover().returncode, 0)
        (self.root / "ui-handover-main.md").write_text("# Handover\n", encoding="utf-8")
        self.evidence_row()
        self.assertEqual(self.record_approval(expect="2").returncode, 0)
        change = run(
            "state", "change", "--artifact-root", self.root,
            "--order", "order-01-khoi-tao", "--scope", "x", "--route-delta", "x",
            "--invalidated-approvals", "", "--decision-source", "x", "--new-order", "",
            "--status", "recorded", "--at", AT2, "--expect-revision", "3",
        )
        self.assertEqual(change.returncode, 0, change.stderr)
        before = (self.root / "factory-state.json").read_bytes()
        again = self.record_approval(expect="4")
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertEqual((self.root / "factory-state.json").read_bytes(), before)

    def test_approve_identity_without_committed_reference_is_rejected(self):
        self.assertEqual(self.init_state().returncode, 0)
        self.assertEqual(self.handover().returncode, 0)
        (self.root / "ui-handover-main.md").write_text("# Handover\n", encoding="utf-8")
        self.evidence_row()
        self.assertEqual(self.record_approval(expect="2").returncode, 0)
        data = self.state()
        data["approvals"][0]["revision"] = 1
        (self.root / "factory-state.json").write_text(json.dumps(data), encoding="utf-8")
        before = (self.root / "factory-state.json").read_bytes()
        proc = self.record_approval(expect="3")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("state-evidence-mismatch", proc.stderr)
        self.assertEqual((self.root / "factory-state.json").read_bytes(), before)

    def test_approve_requires_matching_evidence_row(self):
        self.assertEqual(self.init_state().returncode, 0)
        self.assertEqual(self.handover().returncode, 0)
        (self.root / "ui-handover-main.md").write_text("# Handover\n", encoding="utf-8")
        proc = self.record_approval()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("missing-evidence", proc.stderr)
        self.assertEqual(self.state()["approvals"], [])

    def test_approve_records_reference_and_approves_stage(self):
        self.assertEqual(self.init_state().returncode, 0)
        self.assertEqual(self.handover().returncode, 0)
        evidence = self.root / "ui-handover-main.md"
        evidence.write_text("# Handover\n", encoding="utf-8")
        row = self.evidence_row()
        proc = self.record_approval()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = self.state()
        self.assertEqual(data["revision"], 3)
        self.assertEqual(len(data["approvals"]), 1)
        approval = data["approvals"][0]
        self.assertEqual(approval["approval"], "ui")
        self.assertEqual(approval["stage"], "GĐ1")
        self.assertEqual(approval["result"], "approved")
        self.assertEqual(approval["payload_digest"], row["payload_digest"])
        self.assertEqual(approval["revision"], 2)
        self.assertNotIn("assurance", approval)
        self.assertNotIn("session", approval)
        stage = data["stages"][0]
        self.assertEqual(stage["status"], "approved")

    def test_approve_accepts_evidence_under_repo_root(self):
        self.assertEqual(self.init_state().returncode, 0)
        self.assertEqual(self.handover().returncode, 0)
        artifact = self.fe / "impl-review-1.md"
        artifact.write_text("# Review\n", encoding="utf-8")
        self.evidence_row(evidence=[str(artifact)])
        proc = self.record_approval(evidence=artifact)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(self.state()["stages"][0]["status"], "approved")

    def test_approve_verifies_approver_and_session(self):
        self.assertEqual(self.init_state().returncode, 0)
        self.assertEqual(self.handover().returncode, 0)
        (self.root / "ui-handover-main.md").write_text("x\n", encoding="utf-8")
        self.evidence_row(approved_by="factory-ori")
        proc = self.record_approval()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("wrong-owner", proc.stderr)

        self.evidence_row(session="ses_other")
        proc = self.record_approval()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("session-unverified", proc.stderr)

    def test_approve_is_idempotent(self):
        self.assertEqual(self.init_state().returncode, 0)
        self.assertEqual(self.handover().returncode, 0)
        (self.root / "ui-handover-main.md").write_text("x\n", encoding="utf-8")
        self.evidence_row()
        self.assertEqual(self.record_approval().returncode, 0)
        after_first = self.state()
        again = self.record_approval(expect="3")
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertEqual(self.state(), after_first)

    def test_duplicate_approval_is_rejected(self):
        self.assertEqual(self.init_state().returncode, 0)
        self.assertEqual(self.handover().returncode, 0)
        (self.root / "ui-handover-main.md").write_text("x\n", encoding="utf-8")
        self.evidence_row()
        self.assertEqual(self.record_approval().returncode, 0)
        self.evidence_row(payload_digest="sha256:" + "b" * 64)
        proc = self.record_approval(expect="3")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("duplicate-approval", proc.stderr)

    def test_rejected_approval_does_not_complete_stage(self):
        self.assertEqual(self.init_state().returncode, 0)
        self.assertEqual(self.handover().returncode, 0)
        (self.root / "ui-handover-main.md").write_text("x\n", encoding="utf-8")
        self.evidence_row(result="rejected")
        proc = self.record_approval(result="rejected")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        stage = self.state()["stages"][0]
        self.assertEqual(stage["status"], "rejected")
        self.assertNotEqual(self.state()["orders"][0]["status"], "done")

    def test_rejected_approval_cannot_transition_order_to_done(self):
        self.assertEqual(self.init_state().returncode, 0)
        self.assertEqual(self.handover().returncode, 0)
        (self.root / "ui-handover-main.md").write_text("x\n", encoding="utf-8")
        self.evidence_row(result="rejected")
        self.assertEqual(self.record_approval(result="rejected").returncode, 0)
        data = self.state()
        data["orders"][0]["status"] = "waiting-approval"
        (self.root / "factory-state.json").write_text(json.dumps(data), encoding="utf-8")
        proc = run(
            "state", "order-transition", "--artifact-root", self.root,
            "--order", "order-01-khoi-tao", "--to", "done",
            "--at", AT2, "--expect-revision", "3",
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("approval-not-ready", proc.stderr)
        self.assertNotEqual(self.state()["orders"][0]["status"], "done")

    def test_revision_mismatch_does_not_write(self):
        self.assertEqual(self.init_state().returncode, 0)
        self.assertEqual(self.handover().returncode, 0)
        (self.root / "ui-handover-main.md").write_text("x\n", encoding="utf-8")
        self.evidence_row()
        before = (self.root / "factory-state.json").read_bytes()
        proc = self.record_approval(expect="1")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("revision-mismatch", proc.stderr)
        self.assertEqual((self.root / "factory-state.json").read_bytes(), before)

    def test_approve_rejects_evidence_revision_ahead_of_state(self):
        self.assertEqual(self.init_state().returncode, 0)
        self.assertEqual(self.handover().returncode, 0)
        (self.root / "ui-handover-main.md").write_text("x\n", encoding="utf-8")
        self.evidence_row(revision=3)
        before = (self.root / "factory-state.json").read_bytes()
        proc = self.record_approval(expect="2")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("state-evidence-mismatch", proc.stderr)
        self.assertEqual((self.root / "factory-state.json").read_bytes(), before)
        self.assertEqual(self.state()["stages"][0]["status"], "in-progress")

    def test_block_appends_row_and_marks_stage_and_order(self):
        self.assertEqual(self.init_state().returncode, 0)
        self.assertEqual(self.handover().returncode, 0)
        proc = run(
            "state", "block", "--artifact-root", self.root,
            "--order", "order-01-khoi-tao", "--stage", "GĐ1",
            "--reason", "dependency", "--owner", "factory-ori",
            "--next-check", "chờ order trước", "--at", AT2,
            "--expect-revision", "2",
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = self.state()
        self.assertEqual(data["revision"], 3)
        self.assertEqual(len(data["blocked"]), 1)
        self.assertEqual(data["blocked"][0]["reason"], "dependency")
        self.assertEqual(data["blocked"][0]["owner"], "factory-ori")
        self.assertEqual(data["stages"][0]["status"], "blocked")
        self.assertEqual(data["orders"][0]["status"], "blocked")
        self.assertEqual(data["orders"][0]["blocked_reason"], "dependency")

    def test_block_rejects_unknown_reason_without_write(self):
        self.assertEqual(self.init_state().returncode, 0)
        before = (self.root / "factory-state.json").read_bytes()
        proc = run(
            "state", "block", "--artifact-root", self.root,
            "--order", "order-01-khoi-tao", "--stage", "GĐ1",
            "--reason", "not-a-code", "--owner", "factory-ori",
            "--next-check", "x", "--at", AT2, "--expect-revision", "1",
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("schema-invalid", proc.stderr)
        self.assertEqual((self.root / "factory-state.json").read_bytes(), before)

    def test_change_appends_rows_without_rewriting_prior_rows(self):
        self.assertEqual(self.init_state().returncode, 0)
        first = run(
            "state", "change", "--artifact-root", self.root,
            "--order", "order-01-khoi-tao", "--scope", "mở rộng A",
            "--route-delta", "thêm GĐ3", "--invalidated-approvals", "ui",
            "--decision-source", "T-237/D-12", "--new-order", "",
            "--status", "recorded", "--at", AT, "--expect-revision", "1",
        )
        self.assertEqual(first.returncode, 0, first.stderr)
        second = run(
            "state", "change", "--artifact-root", self.root,
            "--order", "order-01-khoi-tao", "--scope", "mở rộng B",
            "--route-delta", "thêm GĐ2", "--invalidated-approvals", "scenario",
            "--decision-source", "T-237/D-13", "--new-order", "",
            "--status", "recorded", "--at", AT2, "--expect-revision", "2",
        )
        self.assertEqual(second.returncode, 0, second.stderr)
        changes = self.state()["changes"]
        self.assertEqual([row["scope"] for row in changes], ["mở rộng A", "mở rộng B"])
        self.assertEqual([row["invalidated_approvals"] for row in changes], ["ui", "scenario"])

    def test_order_transition_done_requires_all_stages_approved(self):
        self.assertEqual(self.init_state().returncode, 0)
        data = self.state()
        data["orders"][0]["status"] = "waiting-approval"
        (self.root / "factory-state.json").write_text(json.dumps(data), encoding="utf-8")
        proc = run(
            "state", "order-transition", "--artifact-root", self.root,
            "--order", "order-01-khoi-tao", "--to", "done",
            "--at", AT2, "--expect-revision", "1",
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("approval-not-ready", proc.stderr)
        self.assertEqual(self.state()["orders"][0]["status"], "waiting-approval")

    def test_render_writes_summary_without_touching_json(self):
        self.assertEqual(self.init_state().returncode, 0)
        before = (self.root / "factory-state.json").read_bytes()
        proc = run("state", "render", "--artifact-root", self.root)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        text = (self.root / "factory-state.md").read_text(encoding="utf-8")
        self.assertIn("order-01-khoi-tao", text)
        self.assertIn("revision", text)
        self.assertEqual((self.root / "factory-state.json").read_bytes(), before)

    def test_close_direction_refuses_open_orders(self):
        self.assertEqual(self.init_state().returncode, 0)
        proc = run(
            "state", "close-direction", "--artifact-root", self.root,
            "--at", AT2, "--expect-revision", "1",
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("open-orders", proc.stderr)
        self.assertEqual(self.state()["direction_status"], "ordered")

    def test_close_direction_is_one_way(self):
        self.assertEqual(self.init_state().returncode, 0)
        data = self.state()
        data["orders"][0]["status"] = "done"
        (self.root / "factory-state.json").write_text(json.dumps(data), encoding="utf-8")
        first = run(
            "state", "close-direction", "--artifact-root", self.root,
            "--at", AT2, "--expect-revision", "1",
        )
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(self.state()["direction_status"], "closed")
        after = self.state()
        again = run(
            "state", "close-direction", "--artifact-root", self.root,
            "--at", AT2, "--expect-revision", "2",
        )
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertEqual(self.state(), after)

    def test_state_init_uses_direction_file(self):
        other = self.root / "other-direction.json"
        other.write_text((self.root / "direction.json").read_text(), encoding="utf-8")
        proc = run(
            "state", "init", "--artifact-root", self.root,
            "--direction-file", other,
            "--order-file", self.root / "order-01-khoi-tao.json",
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("direction", proc.stderr)
        self.assertFalse((self.root / "factory-state.json").exists())

    def test_state_init_rejects_unknown_supersedes(self):
        (self.root / "order-01-khoi-tao.json").unlink()
        self.assertEqual(self.write_order(
            self.order_doc(supersedes=["order-99-cu"]), name="draft-super.json").returncode, 0)
        proc = self.init_state()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("supersedes", proc.stderr)


class ApproveStageDoneTest(StoreCase):
    """`state approval` never sets order done; `order-transition` is the only path."""

    def setUp(self):
        super().setUp()
        self.init_direction(route="GĐ1")
        self.assertEqual(self.approve().returncode, 0)
        self.assertEqual(self.write_order(
            self.order_doc(route="GĐ1", repo_map=[
                {"stage": "GĐ1", "repo": "fe", "repo_root": str(self.fe),
                 "expected_workspace": str(self.fe)},
            ]), name="draft-01.json").returncode, 0)
        self.assertEqual(self.init_state().returncode, 0)
        self.assertEqual(self.handover().returncode, 0)
        self.ui = self.root / "ui-handover-main.md"
        self.ui.write_text("# Handover\n", encoding="utf-8")
        self.evidence_row()

    def record_ui_approval(self, expect="2"):
        return self.record_approval(expect=expect)

    def test_approve_sets_approval_waiting_not_done(self):
        proc = self.record_ui_approval()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = self.state()
        self.assertEqual(data["stages"][0]["status"], "approved")
        self.assertEqual(data["orders"][0]["status"], "waiting-approval")
        self.assertNotEqual(data["orders"][0]["status"], "done")

    def test_transition_is_the_only_done_path(self):
        self.assertEqual(self.record_ui_approval().returncode, 0)
        proc = run(
            "state", "order-transition", "--artifact-root", self.root,
            "--order", "order-01-khoi-tao", "--to", "done",
            "--at", AT2, "--expect-revision", "3",
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(self.state()["orders"][0]["status"], "done")

    def test_transition_done_clears_progress_fields(self):
        self.assertEqual(self.record_ui_approval().returncode, 0)
        state = self.state()
        state["orders"][0]["next"] = "x"
        state["orders"][0]["waiting_on"] = "human"
        state["stages"][0]["waiting_on"] = "human"
        (self.root / "factory-state.json").write_text(json.dumps(state), encoding="utf-8")
        proc = run(
            "state", "order-transition", "--artifact-root", self.root,
            "--order", "order-01-khoi-tao", "--to", "done",
            "--at", AT2, "--expect-revision", "3",
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = self.state()
        self.assertEqual(data["orders"][0]["next"], "")
        self.assertEqual(data["orders"][0]["waiting_on"], "")
        self.assertEqual(data["stages"][0]["waiting_on"], "")

    def test_transition_rechecks_prior_stage_evidence(self):
        self.assertEqual(self.record_ui_approval().returncode, 0)
        ev = json.loads((self.root / "factory-evidence.json").read_text())
        ev["approvals"][0]["payload_digest"] = "sha256:" + "c" * 64
        (self.root / "factory-evidence.json").write_text(json.dumps(ev), encoding="utf-8")
        proc = run(
            "state", "order-transition", "--artifact-root", self.root,
            "--order", "order-01-khoi-tao", "--to", "done",
            "--at", AT2, "--expect-revision", "3",
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("state-evidence-mismatch", proc.stderr)
        self.assertEqual(self.state()["orders"][0]["status"], "waiting-approval")

    def test_approve_at_equal_handover_is_rejected(self):
        proc = self.record_approval(expect="2", at=AT)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("Handover", proc.stderr)
        self.assertEqual(self.state()["stages"][0]["status"], "in-progress")


if __name__ == "__main__":
    unittest.main()
