#!/usr/bin/env python3
"""Behavioral tests for factory-check.py (static validator of factory/ only)."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve()
FACTORY = HERE.parent.parent
CHECK = FACTORY / "factory-scripts" / "factory-check.py"


def run_check(root, *args):
    return subprocess.run(
        [sys.executable, str(CHECK), "--root", str(root), *args],
        capture_output=True,
        text=True,
    )


def make_tree(tmp, agent_fields=""):
    """Minimal tree that exercises the remaining checks.

    Covers links, safety, safety-code, and the agent override policy.
    """
    root = Path(tmp) / "factory"
    (root / "factory-references").mkdir(parents=True)
    (root / "factory-scripts").mkdir()
    (root / "factory-agents").mkdir()
    (root / "factory-readme.md").write_text(
        "# Factory\n\n[x](factory-references/harness.md)\n", encoding="utf-8"
    )
    (root / "factory-references" / "harness.md").write_text(
        "# Harness\n\nNội dung.\n", encoding="utf-8"
    )
    (root / "factory-agents" / "factory-ori.md").write_text(
        f"---\ndescription: fixture\nmode: primary\n{agent_fields}---\n\n# Agent\n",
        encoding="utf-8",
    )
    (root / "factory-scripts" / "factory-check.py").write_text(
        '"""fixture"""\n', encoding="utf-8"
    )
    return root


class FactoryCheckTest(unittest.TestCase):
    def assert_error(self, root, needle):
        proc = run_check(root)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn(needle, proc.stderr)

    def test_valid_minimal_tree_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_tree(tmp)
            proc = run_check(root)
            self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_broken_internal_link_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_tree(tmp)
            page = root / "factory-readme.md"
            page.write_text(
                page.read_text(encoding="utf-8") + "\n[x](factory-references/khong-co.md)\n",
                encoding="utf-8",
            )
            self.assert_error(root, "liên kết hỏng")

    def test_link_escaping_factory_root_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_tree(tmp)
            page = root / "factory-readme.md"
            page.write_text(
                page.read_text(encoding="utf-8") + "\n[x](../agents/ori.md)\n",
                encoding="utf-8",
            )
            self.assert_error(root, "trỏ ra ngoài")

    def test_sibling_link_escape_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_tree(tmp)
            for name in ("factoryX", "factory-other"):
                sibling = root.parent / name
                sibling.mkdir(exist_ok=True)
                (sibling / "a.md").write_text("x\n", encoding="utf-8")
            page = root / "factory-readme.md"
            page.write_text(
                page.read_text(encoding="utf-8")
                + "\n[x](../factoryX/a.md)\n[y](../factory-other/a.md)\n",
                encoding="utf-8",
            )
            proc = run_check(root, "--group", "links")
            self.assertEqual(proc.returncode, 1, proc.stderr)
            self.assertIn("trỏ ra ngoài", proc.stderr)

    def test_dangerous_construct_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_tree(tmp)
            page = root / "factory-references" / "harness.md"
            page.write_text(
                page.read_text(encoding="utf-8") + "\nsleep 2\n", encoding="utf-8"
            )
            self.assert_error(root, "safety:")

    def test_forbidden_run_flag_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_tree(tmp)
            page = root / "factory-references" / "harness.md"
            page.write_text(
                page.read_text(encoding="utf-8")
                + '\n```bash\nopencode run --agent factory-jack --continue '
                '--title t --format json "x"\n```\n',
                encoding="utf-8",
            )
            proc = run_check(root, "--group", "safety")
            self.assertEqual(proc.returncode, 1, proc.stderr)
            self.assertIn("cờ bị cấm", proc.stderr)

    def test_forbidden_flag_in_script_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_tree(tmp)
            (root / "factory-scripts" / "evil.py").write_text(
                'CMD = ["opencode", "run", "--continue"]\n', encoding="utf-8"
            )
            proc = run_check(root, "--group", "safety-code")
            self.assertEqual(proc.returncode, 1, proc.stderr)
            self.assertIn("--continue", proc.stderr)

    def test_agent_model_override_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_tree(tmp, agent_fields="model: x\n")
            self.assert_error(root, "không được khai 'model'")

    def test_copied_package_validates_standalone(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "factory"
            shutil.copytree(FACTORY, target)
            proc = subprocess.run(
                [
                    sys.executable,
                    str(target / "factory-scripts" / "factory-check.py"),
                    "--root",
                    str(target),
                ],
                cwd=tmp,
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_group_selection_runs_only_that_group(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_tree(tmp)
            (root / "factory-readme.md").write_text(
                "# Factory\n\n[x](missing.md)\n", encoding="utf-8"
            )
            proc = run_check(root, "--group", "safety")
            self.assertEqual(proc.returncode, 0, proc.stderr)


if __name__ == "__main__":
    unittest.main()
