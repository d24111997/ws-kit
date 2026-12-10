#!/usr/bin/env python3
"""Static tests for factory-opencode-dispatch.py. Never opens a session."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "factory-scripts"
DISPATCH = SCRIPTS / "factory-opencode-dispatch.py"


def run(*args):
    return subprocess.run(
        [sys.executable, str(DISPATCH), *map(str, args)],
        capture_output=True,
        text=True,
    )


def brief(tmp, text="brief\n"):
    path = Path(tmp) / "brief.txt"
    path.write_text(text, encoding="utf-8")
    return path


class DispatchValidationTest(unittest.TestCase):
    def test_dry_run_prints_command_and_does_not_open(self):
        with tempfile.TemporaryDirectory() as tmp:
            handoff = brief(tmp)
            proc = run(
                "--workspace", tmp, "--agent", "factory-jack",
                "--title", "GĐ3 d-01-gd3-abcd1234",
                "--handoff", handoff, "--dry-run",
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["status"], "dry-run")
            self.assertNotIn("session", payload)

    def test_relative_workspace_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            handoff = brief(tmp)
            proc = run(
                "--workspace", "relative", "--agent", "factory-jack",
                "--title", "t", "--handoff", handoff, "--dry-run",
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(json.loads(proc.stdout)["status"], "dispatch-failed")

    def test_large_handoff_is_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            handoff = brief(tmp, "dòng brief dài\n" * 8000)
            self.assertGreater(handoff.stat().st_size, 64 * 1024)
            proc = run(
                "--workspace", tmp, "--agent", "factory-jack",
                "--title", "t", "--handoff", handoff, "--dry-run",
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(json.loads(proc.stdout)["status"], "dry-run")

    def test_empty_agent_is_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            handoff = brief(tmp)
            proc = run(
                "--workspace", tmp, "--agent", " ", "--title", "t",
                "--handoff", handoff, "--dry-run",
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(json.loads(proc.stdout)["status"], "blocked")

    def test_symlink_handoff_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            real = brief(tmp)
            link = Path(tmp) / "link.txt"
            link.symlink_to(real)
            proc = run(
                "--workspace", tmp, "--agent", "factory-jack",
                "--title", "t", "--handoff", link, "--dry-run",
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(json.loads(proc.stdout)["status"], "dispatch-failed")


if __name__ == "__main__":
    unittest.main()
