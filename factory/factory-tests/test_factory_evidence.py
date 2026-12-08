#!/usr/bin/env python3
"""Behavioral tests for factory-evidence.py (JSON state/order inputs)."""

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "factory-scripts"
EVIDENCE = SCRIPTS / "factory-evidence.py"
AT = "2026-12-07T15:50:00+07:00"
HANDOVER = "2026-12-07T15:00:00+07:00"
ORDER = "order-01-khoi-tao"


def run(*args):
    return subprocess.run(
        [sys.executable, str(EVIDENCE), *map(str, args)],
        capture_output=True,
        text=True,
    )


def sha(text):
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


class EvidenceTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.root = self.base / "artifacts"
        self.root.mkdir()
        self.repo = self.base / "repo"
        self.repo.mkdir()
        self.state = self.root / "factory-state.json"
        self.order = self.root / f"{ORDER}.json"
        self.direction = self.root / "direction.json"
        self.direction.write_text(json.dumps({"schema": "factory-direction/v2"}),
                                  encoding="utf-8")
        stages = [
            {"order": ORDER, "stage": "GĐ1", "status": "in-progress",
             "owner": "factory-rei", "session": "ses_ui01", "approval": "ui",
             "approver": "người làm"},
            {"order": ORDER, "stage": "GĐ2", "status": "in-progress",
             "owner": "factory-bard", "session": "ses_sc01", "approval": "scenario",
             "approver": "người làm"},
            {"order": ORDER, "stage": "GĐ3", "status": "in-progress",
             "owner": "factory-jack", "session": "ses_jk01", "approval": "tech",
             "approver": "factory-ori"},
            {"order": ORDER, "stage": "direct", "status": "in-progress",
             "owner": "factory-jack", "session": "ses_dr01", "approval": "direct",
             "approver": "người làm"},
        ]
        handovers = [
            {"at": HANDOVER, "order": ORDER, "stage": "GĐ1",
             "from": "factory-ori", "to": "factory-rei", "agent": "factory-rei",
             "session": "ses_ui01", "directory": str(self.repo),
             "dispatch_ref": "d-01-gd1-abcd1234", "dispatch_mode": "cli",
             "verified": True, "prompt_file": str(self.root / "brief.txt"),
             "result": "ok"},
            {"at": HANDOVER, "order": ORDER, "stage": "GĐ3",
             "from": "factory-ori", "to": "factory-jack", "agent": "factory-jack",
             "session": "ses_jk01", "directory": str(self.repo),
             "dispatch_ref": "d-01-gd3-abcd1234", "dispatch_mode": "cli",
             "verified": True, "prompt_file": str(self.root / "brief.txt"),
             "result": "ok"},
        ]
        self.state_data = {
            "schema": "factory-state/v3",
            "artifact_root": str(self.root),
            "direction": str(self.root / "direction.md"),
            "direction_metadata": str(self.direction),
            "direction_status": "ordered",
            "agent_map": {"GĐ1": "factory-rei", "GĐ2": "factory-bard",
                          "GĐ3": "factory-jack", "direct": "factory-jack"},
            "approvers": {"ui": "người làm", "scenario": "người làm",
                            "tech": "factory-ori", "direct": "người làm"},
            "channels": {"exchange": "session-chat", "approval": "session-chat"},
            "revision": 1,
            "updated_at": HANDOVER,
            "orders": [{"order": ORDER, "file": str(self.order), "status": "queued",
                        "owner": "factory-ori", "waiting_on": "", "next": "",
                        "blocked_reason": None, "updated_at": HANDOVER}],
            "stages": stages,
            "handover": handovers,
            "blocked": [],
            "approvals": [],
            "changes": [],
        }
        self.order_data = {
            "schema": "factory-order/v1",
            "order": ORDER,
            "direction": str(self.root / "direction.md"),
            "direction_metadata": str(self.direction),
            "route": "GĐ1→GĐ2→GĐ3",
            "objective": ["x"],
            "scope": ["y"],
            "out_of_scope": [],
            "acceptance_criteria": [{"id": "AC1", "text": "z"}],
            "references": {"ui_handover": [], "scenario": [], "other": []},
            "repo_map": [
                {"stage": stage, "repo": "fe", "repo_root": str(self.repo),
                 "expected_workspace": str(self.repo)}
                for stage in ("GĐ1", "GĐ2", "GĐ3", "direct")
            ],
            "depends_on": [],
            "supersedes": [],
            "created_at": HANDOVER,
        }
        self.write_state()
        self.order.write_text(json.dumps(self.order_data, ensure_ascii=False), encoding="utf-8")
        self.ui = self.root / "ui-handover-main.md"
        self.ui.write_text(
            "# Handover\n\nnội dung\n\n## Trạng thái duyệt\n\n"
            "approved_by: người làm\nstatus: approved\n",
            encoding="utf-8",
        )

    def tearDown(self):
        self.tmp.cleanup()

    def write_state(self):
        self.state.write_text(json.dumps(self.state_data, ensure_ascii=False), encoding="utf-8")

    def init(self):
        proc = run("init", "--artifact-root", self.root, "--order", ORDER)
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def record_approval(self, *extra, approval="ui", kind="single", evidence=None, expect="1"):
        return run(
            "record-approval",
            "--artifact-root", self.root,
            "--state", self.state,
            "--order-file", self.order,
            "--expect-revision", expect,
            "--approval", approval,
            "--result", "approved",
            "--evidence", evidence or self.ui,
            "--evidence-kind", kind,
            "--assurance", "self-attested" if approval in ("ui", "scenario") else
            ("human-direct" if approval == "direct" else "lifecycle-approvals"),
            "--at", AT,
            *extra,
        )

    def read(self):
        return json.loads((self.root / "factory-evidence.json").read_text())

    def test_init_creates_schema_and_refuses_second_init(self):
        self.init()
        data = self.read()
        self.assertEqual(data["schema"], "factory-evidence/v2")
        self.assertEqual(data["revision"], 1)
        self.assertEqual(data["approvals"], [])
        self.assertNotIn("runs", data)
        again = run("init", "--artifact-root", self.root, "--order", ORDER)
        self.assertNotEqual(again.returncode, 0)

    def test_record_approval_uses_state_approver_and_session(self):
        self.init()
        proc = self.record_approval()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        approval = self.read()["approvals"][0]
        self.assertEqual(approval["approved_by"], "người làm")
        self.assertEqual(approval["approval_source"], "direct-session")
        self.assertEqual(approval["verified_by"], "self-attested")
        self.assertEqual(approval["session"], "ses_ui01")
        self.assertEqual(approval["revision"], 1)
        self.assertEqual(approval["at"], AT)
        self.assertIn("payload_digest", approval)
        self.assertNotIn("digest", approval)

    def test_single_payload_digest_excludes_approval_block(self):
        self.init()
        proc = self.record_approval()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        payload = "# Handover\n\nnội dung\n\n"
        self.assertEqual(self.read()["approvals"][0]["payload_digest"], sha(payload))

    def test_record_approval_is_idempotent_for_identical_retry(self):
        self.init()
        first = self.record_approval()
        self.assertEqual(first.returncode, 0, first.stderr)
        before = (self.root / "factory-evidence.json").read_bytes()
        second = self.record_approval()
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual((self.root / "factory-evidence.json").read_bytes(), before)
        data = self.read()
        self.assertEqual(len(data["approvals"]), 1)
        self.assertEqual(data["revision"], 1)
        self.assertTrue((self.root / "factory-evidence.json.lock").is_file())
        self.assertEqual(
            [p.name for p in self.root.iterdir() if p.name.endswith(".tmp")], []
        )

    def test_record_approval_rejects_same_identity_with_different_digest(self):
        self.init()
        self.assertEqual(self.record_approval().returncode, 0)
        before = (self.root / "factory-evidence.json").read_bytes()
        self.ui.write_text(
            "# Handover\n\nnội dung khác\n\n## Trạng thái duyệt\n\napproved_by: người làm\n",
            encoding="utf-8",
        )
        again = self.record_approval()
        self.assertNotEqual(again.returncode, 0)
        self.assertIn("duplicate-approval", again.stderr)
        self.assertEqual((self.root / "factory-evidence.json").read_bytes(), before)
        self.assertEqual(len(self.read()["approvals"]), 1)

    def test_rejects_caller_provenance_flags(self):
        self.init()
        for flag in ("--approved-by", "--verified-by", "--digest",
                     "--payload-digest", "--raw-digest", "--diagnostic-digest"):
            proc = self.record_approval(f"{flag}=x")
            self.assertNotEqual(proc.returncode, 0, flag)

    def test_revision_mismatch_does_not_write(self):
        self.init()
        proc = self.record_approval(expect="2")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("revision", proc.stderr)
        self.assertEqual(self.read()["approvals"], [])

    def test_missing_approver_is_rejected(self):
        del self.state_data["approvers"]["ui"]
        self.write_state()
        self.init()
        proc = self.record_approval()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("wrong-owner", proc.stderr)

    def test_manual_session_is_rejected(self):
        self.state_data["stages"][0]["session"] = "manual"
        self.write_state()
        self.init()
        proc = self.record_approval()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("session", proc.stderr)

    def test_missing_stage_row_is_rejected(self):
        self.state_data["stages"] = [
            row for row in self.state_data["stages"] if row["stage"] != "GĐ1"
        ]
        self.write_state()
        self.init()
        proc = self.record_approval()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("Stages", proc.stderr)

    def test_missing_repo_root_row_is_rejected(self):
        self.order_data["repo_map"] = [
            row for row in self.order_data["repo_map"] if row["stage"] != "GĐ1"
        ]
        self.order.write_text(json.dumps(self.order_data), encoding="utf-8")
        self.init()
        proc = self.record_approval()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("repo_map", proc.stderr)

    def test_direct_approval_uses_separate_ac_results_file(self):
        self.init()
        ac = self.root / "direct-ac-results.md"
        ac.write_text(
            "# Kết quả AC\n\n"
            f"Order: {self.order}\n\n"
            "AC1: đạt\nAC2: đạt\n\n"
            "## Trạng thái duyệt\n\n"
            "approved_by: người làm\nstatus: approved\n",
            encoding="utf-8",
        )
        proc = run(
            "record-approval", "--artifact-root", self.root, "--state", self.state,
            "--order-file", self.order, "--expect-revision", "1", "--approval", "direct",
            "--result", "approved", "--evidence", ac, "--evidence-kind", "single",
            "--assurance", "human-direct", "--at", AT,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        approval = self.read()["approvals"][0]
        self.assertEqual(approval["approved_by"], "người làm")
        self.assertEqual(approval["approval_source"], "direct-session")
        self.assertEqual(approval["verified_by"], "human-direct")
        self.assertEqual(approval["session"], "ses_dr01")
        expected = sha(
            "# Kết quả AC\n\n"
            f"Order: {self.order}\n\n"
            "AC1: đạt\nAC2: đạt\n\n"
        )
        self.assertEqual(approval["payload_digest"], expected)
        self.assertEqual(self.order.read_text(encoding="utf-8").count("Trạng thái duyệt"), 0)

    def test_direct_missing_approval_block_is_rejected(self):
        self.init()
        ac = self.root / "direct-ac-results.md"
        ac.write_text("# Kết quả AC\n\nAC1: đạt\n", encoding="utf-8")
        proc = run(
            "record-approval", "--artifact-root", self.root, "--state", self.state,
            "--order-file", self.order, "--expect-revision", "1", "--approval", "direct",
            "--result", "approved", "--evidence", ac, "--evidence-kind", "single",
            "--assurance", "human-direct", "--at", AT,
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("Trạng thái duyệt", proc.stderr)
        self.assertEqual(self.read()["approvals"], [])

    def test_two_sequential_approvals_advance_state_and_keep_old_rows(self):
        self.init()
        first = self.record_approval()
        self.assertEqual(first.returncode, 0, first.stderr)
        first_row = self.read()["approvals"][0]
        self.state_data["revision"] = 2
        self.write_state()
        scn = self.root / "SCN-FIX-001-MAIN.md"
        scn.write_text(
            "---\nfeature: FIX\n---\n\nA\n\n## Trạng thái duyệt\napproved_by: x\n",
            encoding="utf-8",
        )
        second = run(
            "record-approval", "--artifact-root", self.root, "--state", self.state,
            "--order-file", self.order, "--expect-revision", "2", "--approval", "scenario",
            "--result", "approved", "--evidence", scn, "--evidence-kind", "bundle",
            "--bundle-root", self.root, "--assurance", "self-attested", "--at", AT,
        )
        self.assertEqual(second.returncode, 0, second.stderr)
        data = self.read()
        self.assertEqual(len(data["approvals"]), 2)
        self.assertEqual(data["approvals"][0], first_row)
        self.assertEqual(data["approvals"][1]["revision"], 2)
        self.assertEqual(data["revision"], 2)

    def test_stale_state_revision_is_rejected(self):
        self.init()
        self.state_data["revision"] = 2
        self.write_state()
        proc = self.record_approval()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("revision", proc.stderr)
        self.assertEqual(self.read()["approvals"], [])

    def test_evidence_order_mismatch_is_rejected(self):
        self.init()
        path = self.root / "factory-evidence.json"
        data = json.loads(path.read_text())
        data["order"] = "order-99-khac"
        path.write_text(json.dumps(data), encoding="utf-8")
        proc = self.record_approval()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("evidence.order", proc.stderr)

    def test_state_artifact_root_mismatch_is_rejected(self):
        self.init()
        other = self.base / "other-root"
        other.mkdir()
        self.state_data["artifact_root"] = str(other)
        self.write_state()
        proc = self.record_approval()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("artifact-root", proc.stderr)

    def test_approval_evidence_kind_is_enforced(self):
        self.init()
        proc = self.record_approval(approval="tech")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("evidence-kind", proc.stderr)

    def test_evidence_outside_roots_is_rejected(self):
        outside = self.base / "outside.md"
        outside.write_text("x\n", encoding="utf-8")
        self.init()
        proc = self.record_approval(evidence=outside)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("trusted root", proc.stderr)

    def test_symlink_evidence_is_rejected(self):
        link = self.root / "link.md"
        link.symlink_to(self.ui)
        self.init()
        proc = self.record_approval(evidence=link)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("symlink", proc.stderr)

    def test_at_before_handover_is_rejected(self):
        self.init()
        proc = self.record_approval("--at", "2026-12-07T14:00:00+07:00")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("Handover", proc.stderr)

    def test_bundle_digest_sorts_and_strips_approval_fields(self):
        self.init()
        one = self.root / "SCN-FIX-001-MAIN.md"
        two = self.root / "SCN-FIX-002-MAIN.md"
        one.write_text(
            "---\napproved_by: người làm\nfeature: FIX\n---\n\nA\n\n## Trạng thái duyệt\nx\n",
            encoding="utf-8",
        )
        two.write_text(
            "---\nfeature: FIX\nsession: ses_x\n---\n\nB\n\n## Trạng thái duyệt\ny\n",
            encoding="utf-8",
        )
        proc = run(
            "record-approval", "--artifact-root", self.root, "--state", self.state,
            "--order-file", self.order, "--expect-revision", "1", "--approval", "scenario",
            "--result", "approved", "--evidence", one, "--evidence", two,
            "--evidence-kind", "bundle", "--bundle-root", self.root,
            "--assurance", "self-attested", "--at", AT,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        one_payload = "---\nfeature: FIX\n---\n\nA\n\n"
        two_payload = "---\nfeature: FIX\n---\n\nB\n\n"
        joined = (
            "SCN-FIX-001-MAIN.md:"
            + hashlib.sha256(one_payload.encode()).hexdigest() + "\n"
            "SCN-FIX-002-MAIN.md:"
            + hashlib.sha256(two_payload.encode()).hexdigest() + "\n"
        )
        expected = "sha256:" + hashlib.sha256(joined.encode()).hexdigest()
        approval = self.read()["approvals"][0]
        self.assertEqual(approval["payload_digest"], expected)
        self.assertEqual(len(approval["evidence"]), 2)

    def test_bundle_root_must_contain_evidence(self):
        self.init()
        bundle = self.root / "bundle"
        bundle.mkdir()
        other = self.root / "other"
        other.mkdir()
        file = other / "SCN-FIX-001-MAIN.md"
        file.write_text("x\n", encoding="utf-8")
        proc = run(
            "record-approval", "--artifact-root", self.root, "--state", self.state,
            "--order-file", self.order, "--expect-revision", "1", "--approval", "scenario",
            "--result", "approved", "--evidence", file, "--evidence-kind", "bundle",
            "--bundle-root", bundle, "--assurance", "self-attested", "--at", AT,
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("bundle-root", proc.stderr)

    def test_history_and_reference_are_contained(self):
        self.init()
        log = self.root / "log.txt"
        log.write_text("ok\n", encoding="utf-8")
        self.assertEqual(
            run("record-history", "--artifact-root", self.root, "--actor", "factory-jack",
                "--event", "plan-approved", "--ref", log, "--at", AT).returncode, 0
        )
        self.assertEqual(
            run("record-reference", "--artifact-root", self.root, "--kind", "test-run",
                "--path", log, "--at", AT).returncode, 0
        )
        data = self.read()
        self.assertEqual(data["history"][0]["event"], "plan-approved")
        self.assertEqual(data["references"][0]["kind"], "test-run")
        outside = self.base / "outside.txt"
        outside.write_text("x\n", encoding="utf-8")
        self.assertNotEqual(
            run("record-reference", "--artifact-root", self.root, "--kind", "x",
                "--path", outside).returncode, 0
        )


if __name__ == "__main__":
    unittest.main()
