#!/usr/bin/env python3
"""Behavioral tests for factory-install-agents.py (agent install into a target agents dir)."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
FACTORY = REPO / "factory"
SCRIPT = REPO / "factory-infra" / "factory-install-agents.py"

MODES = {
    "factory-ori": "primary",
    "factory-jack": "primary",
    "factory-custom-extra": "subagent",
}
SKILLS = [
    "factory-ori-consult", "factory-ori-create-tasks", "factory-ori-progress",
    "factory-ori-open-primary-session",
    "factory-jack-implement-task", "factory-subagent-load-context",
    "factory-planner-plan", "factory-test-driven-development",
    "factory-incremental-implementation", "factory-code-review-and-quality",
    "factory-impl-reviewer-review", "factory-test-engineer-coverage",
    "factory-security-auditor-audit",
]


def run(*args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        text=True,
    )


def make_package(tmp):
    root = Path(tmp) / "factory"
    (root / "factory-use-case" / "agents").mkdir(parents=True)
    for agent, mode in MODES.items():
        (root / "factory-use-case" / "agents" / f"{agent}.md").write_text(
            f"---\ndescription: {agent}\nmode: {mode}\n---\n\nBody {agent}\n",
            encoding="utf-8",
        )
    for skill in SKILLS:
        directory = root / "factory-use-case" / "skills" / skill
        directory.mkdir(parents=True)
        (directory / "SKILL.md").write_text(
            f"---\nname: {skill}\ndescription: d\n---\n", encoding="utf-8"
        )
    (root.parent / "references").mkdir()
    (root.parent / "references" / "factory-opencode.jsonc").write_text(
        '{"skills": ["<abs>/factory/factory-use-case/skills"]}\n', encoding="utf-8"
    )
    return root


class InstallAgentsTest(unittest.TestCase):
    def test_copy_mode_passes_and_does_not_write_package(self):
        with tempfile.TemporaryDirectory() as tmp:
            package = make_package(tmp)
            before = {p for p in package.rglob("*")}
            agents_dir = Path(tmp) / "agents"
            proc = run("--package-root", package, "--agents-dir", agents_dir, "--mode", "copy")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(len(list(agents_dir.glob("*.md"))), 3)
            self.assertEqual(before, {p for p in package.rglob("*")})

    def test_real_package_stages_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            agents_dir = Path(tmp) / "agents"
            proc = run(
                "--package-root", FACTORY, "--agents-dir", agents_dir, "--mode", "copy",
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            expected = len(list((FACTORY / "factory-use-case" / "agents").glob("factory-*.md")))
            self.assertEqual(len(list(agents_dir.glob("*.md"))), expected)

    def test_agents_dir_under_existing_config_is_used_directly(self):
        with tempfile.TemporaryDirectory() as tmp:
            package = make_package(tmp)
            agents_dir = Path(tmp) / "config" / "opencode" / "agents"
            proc = run(
                "--package-root", package, "--agents-dir", agents_dir, "--mode", "copy",
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertTrue((agents_dir / "factory-ori.md").is_file())
            self.assertFalse((agents_dir / ".opencode").exists())

    def test_relative_agents_dir_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            package = make_package(tmp)
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), "--package-root", str(package),
                 "--agents-dir", "agents", "--mode", "copy"],
                capture_output=True, text=True, cwd=tmp,
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("agents-dir", proc.stderr)

    def test_symlink_mode_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            package = make_package(tmp)
            agents_dir = Path(tmp) / "agents"
            proc = run("--package-root", package, "--agents-dir", agents_dir, "--mode", "symlink")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            target = agents_dir / "factory-ori.md"
            self.assertTrue(target.is_symlink())

    def test_package_without_agents_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            package = make_package(tmp)
            for path in (package / "factory-use-case" / "agents").glob("*.md"):
                path.unlink()
            proc = run(
                "--package-root", package, "--agents-dir", Path(tmp) / "agents",
                "--mode", "copy",
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("agent", proc.stderr)

    def test_empty_body_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            package = make_package(tmp)
            (package / "factory-use-case" / "agents" / "factory-ori.md").write_text(
                "---\ndescription: x\nmode: primary\n---\n", encoding="utf-8"
            )
            proc = run(
                "--package-root", package, "--agents-dir", Path(tmp) / "agents",
                "--mode", "copy",
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("body", proc.stderr)

    def test_extra_agent_already_in_target_is_left_alone(self):
        with tempfile.TemporaryDirectory() as tmp:
            package = make_package(tmp)
            agents_dir = Path(tmp) / "agents"
            agents_dir.mkdir(parents=True)
            extra = agents_dir / "factory-mine.md"
            extra.write_text("---\ndescription: x\nmode: subagent\n---\n\nx\n", encoding="utf-8")
            proc = run("--package-root", package, "--agents-dir", agents_dir, "--mode", "copy")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertTrue(extra.is_file())

    def test_duplicate_skill_id_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            package = make_package(tmp)
            path = package / "factory-use-case" / "skills" / "factory-ori-progress" / "SKILL.md"
            path.write_text(
                path.read_text(encoding="utf-8").replace(
                    "name: factory-ori-progress", "name: factory-ori-consult"
                ),
                encoding="utf-8",
            )
            proc = run(
                "--package-root", package, "--agents-dir", Path(tmp) / "agents",
                "--mode", "copy",
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("trùng", proc.stderr)


if __name__ == "__main__":
    unittest.main()
