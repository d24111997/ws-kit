#!/usr/bin/env python3
"""Behavioral tests for factory-install-check.py (staged agent install)."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

FACTORY = Path(__file__).resolve().parent.parent
SCRIPTS = FACTORY / "factory-scripts"
CHECK = SCRIPTS / "factory-install-check.py"

MODES = {
    "factory-ori": "primary",
    "factory-rei": "primary",
    "factory-bard": "primary",
    "factory-jack": "primary",
    "factory-developer": "subagent",
    "factory-planner": "subagent",
    "factory-impl-reviewer": "subagent",
    "factory-test-engineer": "subagent",
    "factory-code-reviewer": "subagent",
    "factory-security-auditor": "subagent",
}
SKILLS = [
    "factory-ori-direction", "factory-ori-create-orders", "factory-ori-progress",
    "factory-ori-handoff", "factory-ori-verify-session", "factory-ori-check-manual-evidence",
    "factory-task-lifecycle", "factory-jack-re-verify-loop",
    "factory-plan-custom", "factory-test-driven-development",
    "factory-incremental-implementation", "factory-code-review-and-quality",
]


def run(*args):
    return subprocess.run(
        [sys.executable, str(CHECK), *map(str, args)],
        capture_output=True,
        text=True,
    )


def make_package(tmp):
    root = Path(tmp) / "factory"
    (root / "factory-agents").mkdir(parents=True)
    for agent, mode in MODES.items():
        (root / "factory-agents" / f"{agent}.md").write_text(
            f"---\ndescription: {agent}\nmode: {mode}\n---\n\nBody {agent}\n",
            encoding="utf-8",
        )
    for skill in SKILLS:
        directory = root / "factory-skills" / skill
        directory.mkdir(parents=True)
        (directory / "SKILL.md").write_text(
            f"---\nname: {skill}\ndescription: d\n---\n", encoding="utf-8"
        )
    (root / "factory-profiles").mkdir()
    (root / "factory-profiles" / "factory-opencode.jsonc").write_text(
        '{"skills": ["<abs>/factory/factory-skills"]}\n', encoding="utf-8"
    )
    return root


class InstallCheckTest(unittest.TestCase):
    def test_copy_mode_passes_and_does_not_write_package(self):
        with tempfile.TemporaryDirectory() as tmp:
            package = make_package(tmp)
            before = {p for p in package.rglob("*")}
            stage = Path(tmp) / "stage"
            proc = run("--package-root", package, "--stage-dir", stage, "--mode", "copy")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(len(list((stage / ".opencode" / "agents").glob("*.md"))), 10)
            self.assertEqual(before, {p for p in package.rglob("*")})

    def test_real_package_stages_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc = run(
                "--package-root", FACTORY, "--stage-dir", Path(tmp) / "stage",
                "--mode", "copy",
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(
                len(list((Path(tmp) / "stage" / ".opencode" / "agents").glob("*.md"))), 10
            )

    def test_symlink_mode_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            package = make_package(tmp)
            stage = Path(tmp) / "stage"
            proc = run("--package-root", package, "--stage-dir", stage, "--mode", "symlink")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            target = stage / ".opencode" / "agents" / "factory-ori.md"
            self.assertTrue(target.is_symlink())

    def test_missing_agent_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            package = make_package(tmp)
            (package / "factory-agents" / "factory-bard.md").unlink()
            proc = run(
                "--package-root", package, "--stage-dir", Path(tmp) / "stage",
                "--mode", "copy",
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("agent", proc.stderr)

    def test_empty_body_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            package = make_package(tmp)
            (package / "factory-agents" / "factory-ori.md").write_text(
                "---\ndescription: x\nmode: primary\n---\n", encoding="utf-8"
            )
            proc = run(
                "--package-root", package, "--stage-dir", Path(tmp) / "stage",
                "--mode", "copy",
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("body", proc.stderr)

    def test_extra_staged_agent_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            package = make_package(tmp)
            stage = Path(tmp) / "stage"
            (stage / ".opencode" / "agents").mkdir(parents=True)
            (stage / ".opencode" / "agents" / "factory-extra.md").write_text(
                "---\ndescription: x\nmode: subagent\n---\n\nx\n", encoding="utf-8"
            )
            proc = run("--package-root", package, "--stage-dir", stage, "--mode", "copy")
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("agent lạ", proc.stderr)

    def test_duplicate_skill_id_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            package = make_package(tmp)
            path = package / "factory-skills" / "factory-ori-progress" / "SKILL.md"
            path.write_text(
                path.read_text(encoding="utf-8").replace(
                    "name: factory-ori-progress", "name: factory-ori-direction"
                ),
                encoding="utf-8",
            )
            proc = run(
                "--package-root", package, "--stage-dir", Path(tmp) / "stage",
                "--mode", "copy",
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("trùng", proc.stderr)


if __name__ == "__main__":
    unittest.main()
