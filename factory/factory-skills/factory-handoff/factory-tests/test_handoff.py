#!/usr/bin/env python3
"""Behavioral tests for factory-handoff.py (ref + write)."""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "factory-scripts"
HANDOFF = SCRIPTS / "factory-handoff.py"
REF_RE = re.compile(r"^d-([0-9]{2})-(gd1|gd2|gd3|direct)-([a-z0-9]{8})$")


def run(*args):
    return subprocess.run(
        [sys.executable, str(HANDOFF), *map(str, args)],
        capture_output=True,
        text=True,
    )


class HandoffRefTest(unittest.TestCase):
    def test_ref_matches_regex_and_order_token(self):
        proc = run("ref", "order-07-ui-shell", "GĐ2")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        ref = proc.stdout.strip()
        match = REF_RE.match(ref)
        self.assertIsNotNone(match, ref)
        self.assertEqual(match.group(1), "07")
        self.assertEqual(match.group(2), "gd2")

    def test_direct_stage_uses_direct_token(self):
        proc = run("ref", "order-01-khoi-tao", "direct")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(proc.stdout.strip().startswith("d-01-direct-"))

    def test_invalid_order_is_rejected(self):
        for order in ("order-7-x", "ORDER-01-x", "order-01-X"):
            proc = run("ref", order, "GĐ1")
            self.assertNotEqual(proc.returncode, 0, order)
            self.assertIn("order-invalid", proc.stderr)

    def test_invalid_stage_is_rejected(self):
        proc = run("ref", "order-01-khoi-tao", "GD1")
        self.assertNotEqual(proc.returncode, 0)

    def test_ref_avoids_state_with_deterministic_alphabet(self):
        import argparse
        import contextlib
        import importlib.util
        import io

        spec = importlib.util.spec_from_file_location("factory_handoff_ext", HANDOFF)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.secrets.choice = lambda _alphabet: "a"
        with tempfile.TemporaryDirectory() as tmp:
            state = Path(tmp) / "factory-state.json"
            state.write_text(json.dumps({
                "schema": "factory-state/v3",
                "stages": [{"order": "order-01-khoi-tao", "stage": "GĐ1",
                            "dispatch_ref": "d-01-gd1-aaaaaaaa"}],
                "handover": [],
            }), encoding="utf-8")
            args = argparse.Namespace(order="order-01-khoi-tao", stage="GĐ1", state=str(state))
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                with self.assertRaises(SystemExit) as raised:
                    module.cmd_ref(args)
            self.assertEqual(raised.exception.code, 2)
            self.assertIn("duplicate-dispatch", stderr.getvalue())

    def test_ref_rejects_broken_state_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            state = Path(tmp) / "factory-state.json"
            state.write_text("{broken", encoding="utf-8")
            proc = run("ref", "order-01-khoi-tao", "GĐ1", "--state", state)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("state-invalid", proc.stderr)

    def test_ref_is_deterministic_without_state(self):
        import argparse
        import contextlib
        import importlib.util
        import io

        spec = importlib.util.spec_from_file_location("factory_handoff_ext2", HANDOFF)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.secrets.choice = lambda _alphabet: "a"
        args = argparse.Namespace(order="order-01-khoi-tao", stage="GĐ1", state=None)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            module.cmd_ref(args)
        self.assertEqual(out.getvalue().strip(), "d-01-gd1-aaaaaaaa")


class HandoffWriteTest(unittest.TestCase):
    def test_write_copies_bytes_and_returns_absolute_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "artifacts"
            root.mkdir()
            prompt = Path(tmp) / "prompt.txt"
            prompt.write_text("nội dung stage brief\n", encoding="utf-8")
            proc = run("write", root, "GĐ1", "d-01-gd1-abcd1234", prompt)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            target = Path(proc.stdout.strip())
            self.assertTrue(target.is_absolute())
            self.assertEqual(target.read_bytes(), prompt.read_bytes())
            self.assertEqual(target.name, "handoff-GĐ1-d-01-gd1-abcd1234.txt")

    def test_write_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "artifacts"
            root.mkdir()
            prompt = Path(tmp) / "prompt.txt"
            prompt.write_text("x\n", encoding="utf-8")
            first = run("write", root, "GĐ1", "d-01-gd1-abcd1234", prompt)
            self.assertEqual(first.returncode, 0, first.stderr)
            second = run("write", root, "GĐ1", "d-01-gd1-abcd1234", prompt)
            self.assertNotEqual(second.returncode, 0)
            self.assertIn("handoff-exists", second.stderr)

    def test_write_accepts_large_brief_without_truncation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "artifacts"
            root.mkdir()
            prompt = Path(tmp) / "prompt.txt"
            payload = ("dòng brief dài\n" * 5000).encode("utf-8")
            prompt.write_bytes(payload)
            self.assertGreater(len(payload), 64 * 1024)
            proc = run("write", root, "GĐ1", "d-01-gd1-abcd1234", prompt)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            target = Path(proc.stdout.strip())
            self.assertEqual(target.read_bytes(), payload)

    def test_ref_detects_ref_anywhere_in_state(self):
        import argparse
        import contextlib
        import importlib.util
        import io

        spec = importlib.util.spec_from_file_location("factory_handoff_ext3", HANDOFF)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.secrets.choice = lambda _alphabet: "a"
        with tempfile.TemporaryDirectory() as tmp:
            state = Path(tmp) / "factory-state.json"
            state.write_text(json.dumps({
                "schema": "factory-state/v3",
                "stages": [],
                "handover": [],
                "changes": [{"status": "d-01-gd1-aaaaaaaa"}],
            }), encoding="utf-8")
            args = argparse.Namespace(order="order-01-khoi-tao", stage="GĐ1", state=str(state))
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                with self.assertRaises(SystemExit) as raised:
                    module.cmd_ref(args)
            self.assertEqual(raised.exception.code, 2)
            self.assertIn("duplicate-dispatch", stderr.getvalue())

    def test_ref_rejects_symlink_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            real = Path(tmp) / "real.json"
            real.write_text(json.dumps({"schema": "factory-state/v3", "stages": [],
                                        "handover": []}), encoding="utf-8")
            link = Path(tmp) / "state-link.json"
            link.symlink_to(real)
            proc = run("ref", "order-01-khoi-tao", "GĐ1", "--state", link)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("state-invalid", proc.stderr)

    def test_write_rejects_relative_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            prompt = Path(tmp) / "prompt.txt"
            prompt.write_text("x\n", encoding="utf-8")
            proc = run("write", "artifacts", "GĐ1", "d-01-gd1-abcd1234", prompt)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("artifact-root-invalid", proc.stderr)

    def test_write_rejects_symlink_prompt(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "artifacts"
            root.mkdir()
            real = Path(tmp) / "real.txt"
            real.write_text("x\n", encoding="utf-8")
            link = Path(tmp) / "link.txt"
            link.symlink_to(real)
            proc = run("write", root, "GĐ1", "d-01-gd1-abcd1234", link)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("prompt-invalid", proc.stderr)

    def test_write_rejects_stage_token_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "artifacts"
            root.mkdir()
            prompt = Path(tmp) / "prompt.txt"
            prompt.write_text("x\n", encoding="utf-8")
            proc = run("write", root, "GĐ1", "d-01-gd2-abcd1234", prompt)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("ref-invalid", proc.stderr)


if __name__ == "__main__":
    unittest.main()
