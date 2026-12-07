#!/usr/bin/env python3
"""Behavioral tests for factory-test-runs.py (Factory test-run recorder/checker)."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "factory-scripts"
TEST_RUNS = SCRIPTS / "factory-test-runs.py"

CONFIG = {
    "fingerprint_paths": ["src/", "tests/"],
    "exclude": ["*/__pycache__/*", "*.pyc"],
    "full_suite": "pytest -q",
    "scope_rule": "full bao phủ mọi phạm vi; một file bao phủ chính nó",
}


def run(*args, cwd=None):
    return subprocess.run(
        [sys.executable, str(TEST_RUNS), *map(str, args)],
        capture_output=True,
        text=True,
        cwd=cwd,
    )


class TestRunsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.repo = self.base / "repo"
        self.repo.mkdir()
        (self.repo / "src").mkdir()
        (self.repo / "tests").mkdir()
        (self.repo / "src" / "app.py").write_text("x = 1\n", encoding="utf-8")
        (self.repo / "tests" / "test_app.py").write_text("def test_a(): pass\n", encoding="utf-8")
        self.artifacts = self.base / "artifacts"
        self.artifacts.mkdir()
        self.config = self.base / "config.json"
        self.config.write_text(json.dumps(CONFIG), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def init(self):
        proc = run(
            "init", "--artifact-root", self.artifacts, "--order", "order-01-khoi-tao",
            "--config", self.config,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def check(self, scope="full"):
        return run(
            "check", "--artifact-root", self.artifacts, "--scope", scope,
            "--repo", self.repo,
        )

    def write(self, scope="full", result="pass", duration="1.5"):
        return run(
            "write", "--artifact-root", self.artifacts, "--scope", scope,
            "--result", result, "--duration", duration, "--summary", "ok",
            "--repo", self.repo,
        )

    def read(self):
        return json.loads((self.artifacts / "factory-test-runs.json").read_text())

    def test_init_requires_all_config_keys(self):
        self.config.write_text(json.dumps({"fingerprint_paths": ["src/"]}), encoding="utf-8")
        proc = run(
            "init", "--artifact-root", self.artifacts, "--order", "order-01-khoi-tao",
            "--config", self.config,
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("config", proc.stderr)

    def test_init_writes_schema_and_config(self):
        self.init()
        data = self.read()
        self.assertEqual(data["schema"], "factory-test-runs/v1")
        self.assertEqual(data["runs"], [])
        self.assertEqual(data["config"], CONFIG)

    def test_check_returns_run_when_no_history(self):
        self.init()
        proc = self.check()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout.strip(), "run")

    def test_write_then_check_skips_same_fingerprint(self):
        self.init()
        self.assertEqual(self.write().returncode, 0)
        proc = self.check()
        self.assertEqual(proc.returncode, 10, proc.stderr)
        self.assertTrue(proc.stdout.startswith("skip full:"), proc.stdout)
        runs = self.read()["runs"]
        self.assertEqual(len(runs), 1)
        self.assertEqual(runs[0]["result"], "pass")

    def test_fail_blocks_skip(self):
        self.init()
        self.assertEqual(self.write(result="fail").returncode, 0)
        proc = self.check()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout.strip(), "run")

    def test_pass_then_fail_same_fingerprint_blocks_skip(self):
        self.init()
        self.assertEqual(self.write(result="pass").returncode, 0)
        self.assertEqual(self.write(result="fail").returncode, 0)
        proc = self.check()
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(proc.stdout.strip(), "run")

    def test_fail_full_blocks_file_scope(self):
        self.init()
        self.assertEqual(self.write(scope="tests/test_app.py").returncode, 0)
        self.assertEqual(self.write(scope="full", result="fail").returncode, 0)
        proc = self.check("tests/test_app.py")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(proc.stdout.strip(), "run")

    def test_fail_on_other_file_does_not_block(self):
        self.init()
        self.assertEqual(self.write(scope="tests/test_app.py").returncode, 0)
        self.assertEqual(self.write(scope="src/app.py", result="fail").returncode, 0)
        proc = self.check("tests/test_app.py")
        self.assertEqual(proc.returncode, 10, proc.stdout + proc.stderr)
        self.assertTrue(proc.stdout.startswith("skip"), proc.stdout)

    def test_relative_artifact_root_is_rejected(self):
        for command in ("init", "check", "write"):
            args = [command, "--artifact-root", "relative/artifacts"]
            if command == "init":
                args += ["--order", "order-01-khoi-tao", "--config", str(self.config)]
            if command == "check":
                args += ["--scope", "full"]
            if command == "write":
                args += ["--scope", "full", "--result", "pass", "--duration", "1",
                         "--summary", "ok"]
            proc = run(*args)
            self.assertNotEqual(proc.returncode, 0, command)
            self.assertIn("tuyệt đối", proc.stderr, command)

    def test_fingerprint_changes_when_content_changes(self):
        self.init()
        self.assertEqual(self.write().returncode, 0)
        before = self.read()["runs"][0]["fingerprint"]
        (self.repo / "src" / "app.py").write_text("x = 2\n", encoding="utf-8")
        self.assertEqual(self.check().returncode, 0)
        self.assertEqual(self.write().returncode, 0)
        self.assertNotEqual(self.read()["runs"][0]["fingerprint"], before)

    def test_full_run_covers_file_scope(self):
        self.init()
        self.assertEqual(self.write(scope="full").returncode, 0)
        proc = self.check("tests/test_app.py")
        self.assertEqual(proc.returncode, 10, proc.stdout + proc.stderr)

    def test_scope_with_space_is_rejected(self):
        self.init()
        proc = self.write(scope="tests/app test.py")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("scope", proc.stderr)

    def test_invalid_result_is_rejected(self):
        self.init()
        proc = self.write(result="ok")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("result", proc.stderr)


if __name__ == "__main__":
    unittest.main()
