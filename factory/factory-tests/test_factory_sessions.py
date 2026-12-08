#!/usr/bin/env python3
"""Behavioral tests for factory-sessions.py (subagent resume only)."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "factory-scripts"
SESSIONS = SCRIPTS / "factory-sessions.py"


def run(*args):
    return subprocess.run(
        [sys.executable, str(SESSIONS), *map(str, args)],
        capture_output=True,
        text=True,
    )


class SessionsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "artifacts"
        self.root.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def init(self):
        proc = run("init", "--artifact-root", self.root, "--order", "order-01-khoi-tao")
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def read(self):
        return json.loads((self.root / "factory-sessions.json").read_text())

    def test_init_creates_schema_without_other_stores(self):
        self.init()
        data = self.read()
        self.assertEqual(data["schema"], "factory-sessions/v1")
        self.assertEqual(data["subagents"], {})
        self.assertNotIn("approvals", data)
        self.assertNotIn("runs", data)

    def test_record_upserts_subagent(self):
        self.init()
        proc = run(
            "record", "--artifact-root", self.root, "--agent", "factory-developer",
            "--session-id", "ses_abc123", "--status", "active", "--round", "1",
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        entry = self.read()["subagents"]["factory-developer"]
        self.assertEqual(entry["session_id"], "ses_abc123")
        self.assertEqual(entry["status"], "active")
        self.assertEqual(entry["round"], 1)
        proc = run(
            "record", "--artifact-root", self.root, "--agent", "factory-developer",
            "--session-id", "ses_abc123", "--status", "done", "--round", "2",
            "--last-result", "pass",
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        entry = self.read()["subagents"]["factory-developer"]
        self.assertEqual(entry["round"], 2)
        self.assertEqual(entry["last_result"], "pass")

    def test_rejects_invalid_session_id(self):
        self.init()
        proc = run(
            "record", "--artifact-root", self.root, "--agent", "factory-developer",
            "--session-id", "abc", "--status", "active", "--round", "1",
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("session", proc.stderr)

    def test_rejects_non_factory_agent(self):
        self.init()
        proc = run(
            "record", "--artifact-root", self.root, "--agent", "developer",
            "--session-id", "ses_abc123", "--status", "active", "--round", "1",
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("agent", proc.stderr)

    def test_rejects_primary_agents(self):
        self.init()
        for agent in ("factory-ori", "factory-jack"):
            proc = run(
                "record", "--artifact-root", self.root, "--agent", agent,
                "--session-id", "ses_abc123", "--status", "active", "--round", "1",
            )
            self.assertNotEqual(proc.returncode, 0, agent)
            self.assertIn("subagent", proc.stderr)

    def test_show_prints_document(self):
        self.init()
        proc = run("show", "--artifact-root", self.root)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(proc.stdout)["schema"], "factory-sessions/v1")


if __name__ == "__main__":
    unittest.main()
