#!/usr/bin/env python3
"""Behavioral tests for factory-check.py (static validator of factory/ only)."""

import importlib.util
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve()
FACTORY = HERE.parent.parent
CHECK = FACTORY / "factory-scripts" / "factory-check.py"


def load_module():
    spec = importlib.util.spec_from_file_location("factory_check", CHECK)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_check(root, *args):
    return subprocess.run(
        [sys.executable, str(CHECK), "--root", str(root), *args],
        capture_output=True,
        text=True,
    )


class FactoryCheckTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module = load_module()

    def make_tree(self, tmp):
        root = Path(tmp) / "factory"
        root.mkdir()
        self.module.write_fixture_tree(root)
        return root

    def assert_error(self, root, needle):
        proc = run_check(root)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn(needle, proc.stderr)

    def test_valid_minimal_tree_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_tree(tmp)
            groups = [
                "tree", "agents", "skills", "links", "ids",
                "brief", "evidence", "digest", "safety",
            ]
            for group in groups:
                proc = run_check(root, "--group", group)
                self.assertEqual(proc.returncode, 0, f"{group}: {proc.stderr}")

    def test_missing_required_file_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_tree(tmp)
            (root / "factory-references" / "factory-harness.md").unlink()
            self.assert_error(root, "tree: thiếu file bắt buộc")

    def test_broken_internal_link_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_tree(tmp)
            page = root / "factory-readme.md"
            page.write_text(
                page.read_text(encoding="utf-8") + "\n[x](factory-references/khong-co.md)\n",
                encoding="utf-8",
            )
            self.assert_error(root, "links:")

    def test_link_escaping_factory_root_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_tree(tmp)
            page = root / "factory-readme.md"
            page.write_text(
                page.read_text(encoding="utf-8") + "\n[x](../agents/ori.md)\n",
                encoding="utf-8",
            )
            self.assert_error(root, "links:")

    def test_sibling_link_escape_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_tree(tmp)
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
            self.assertIn("links:", proc.stderr)

    def test_brief_template_path_must_exist(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_tree(tmp)
            skill = root / "factory-skills" / "factory-handoff" / "SKILL.md"
            skill.write_text(
                skill.read_text(encoding="utf-8").replace(
                    "factory-skills/factory-handoff/factory-assets/factory-stage-brief-template.txt",
                    "factory-assets/factory-stage-brief-template.txt",
                ),
                encoding="utf-8",
            )
            proc = run_check(root, "--group", "brief")
            self.assertEqual(proc.returncode, 1, proc.stderr)
            self.assertIn("brief:", proc.stderr)

    def test_unexpected_script_is_reported_by_tree(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_tree(tmp)
            (root / "factory-scripts" / "backdoor.py").write_text("x = 1\n", encoding="utf-8")
            proc = run_check(root, "--group", "tree")
            self.assertEqual(proc.returncode, 1, proc.stderr)
            self.assertIn("allowlist", proc.stderr)

    def test_forbidden_flag_in_script_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_tree(tmp)
            (root / "factory-scripts" / "evil.py").write_text(
                'CMD = ["opencode", "run", "--continue"]\n', encoding="utf-8"
            )
            proc = run_check(root, "--group", "safety-code")
            self.assertEqual(proc.returncode, 1, proc.stderr)
            self.assertIn("--continue", proc.stderr)

    def test_agent_wrong_mode_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_tree(tmp)
            agent = root / "factory-agents" / "factory-ori.md"
            agent.write_text(
                agent.read_text(encoding="utf-8").replace("mode: primary", "mode: subagent"),
                encoding="utf-8",
            )
            self.assert_error(root, "agents: mode")

    def test_agent_forbidden_field_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_tree(tmp)
            agent = root / "factory-agents" / "factory-ori.md"
            agent.write_text(
                agent.read_text(encoding="utf-8").replace(
                    "mode: primary", "mode: primary\nmodel: x"
                ),
                encoding="utf-8",
            )
            self.assert_error(root, "không được khai 'model'")

    def test_old_agent_id_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_tree(tmp)
            state = root / "factory-references" / "factory-workflow.md"
            state.write_text(
                state.read_text(encoding="utf-8") + "\napproved_by = ori\n",
                encoding="utf-8",
            )
            self.assert_error(root, "ids:")

    def test_jack_gpt_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_tree(tmp)
            order = root / "factory-templates" / "factory-order-template.md"
            order.write_text(
                order.read_text(encoding="utf-8") + "\nallow: jack-gpt\n",
                encoding="utf-8",
            )
            self.assert_error(root, "ids:")

    def test_duplicate_skill_id_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_tree(tmp)
            first = root / "factory-skills" / "factory-direction" / "SKILL.md"
            second = root / "factory-skills" / "factory-progress" / "SKILL.md"
            second.write_text(
                second.read_text(encoding="utf-8").replace(
                    "name: factory-progress", "name: factory-direction"
                ),
                encoding="utf-8",
            )
            self.assertTrue(first.exists())
            self.assert_error(root, "skills: trùng ID")

    def test_old_skill_id_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_tree(tmp)
            skill = root / "factory-skills" / "factory-task-lifecycle" / "SKILL.md"
            skill.write_text(
                skill.read_text(encoding="utf-8").replace(
                    "name: factory-task-lifecycle", "name: task-lifecycle"
                ),
                encoding="utf-8",
            )
            self.assert_error(root, "skills:")

    def test_tms_tool_reference_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_tree(tmp)
            page = root / "factory-references" / "factory-discuss.md"
            page.write_text(
                page.read_text(encoding="utf-8") + "\ndùng task_get để đọc task\n",
                encoding="utf-8",
            )
            self.assert_error(root, "ids:")

    def test_stage_brief_template_mismatch_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_tree(tmp)
            template = (
                root
                / "factory-skills"
                / "factory-handoff"
                / "factory-assets"
                / "factory-stage-brief-template.txt"
            )
            template.write_text(
                template.read_text(encoding="utf-8").replace("{{scope}}\n", ""),
                encoding="utf-8",
            )
            self.assert_error(root, "brief:")

    def test_approval_heading_must_be_last_h2(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_tree(tmp)
            template = root / "factory-templates" / "factory-scenario-template.md"
            template.write_text(
                template.read_text(encoding="utf-8") + "\n## Naming\n\nnội dung\n",
                encoding="utf-8",
            )
            proc = run_check(root, "--group", "digest")
            self.assertEqual(proc.returncode, 1, proc.stderr)
            self.assertIn("H2 cuối", proc.stderr)

    def test_numbered_approval_heading_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_tree(tmp)
            template = root / "factory-templates" / "factory-ui-handover-template.md"
            template.write_text(
                template.read_text(encoding="utf-8").replace(
                    "## Trạng thái duyệt", "## 7. Trạng thái duyệt"
                ),
                encoding="utf-8",
            )
            self.assert_error(root, "digest:")

    def test_forbidden_run_flag_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_tree(tmp)
            page = root / "factory-references" / "factory-workflow.md"
            page.write_text(
                page.read_text(encoding="utf-8")
                + '\n```bash\nopencode run --agent factory-jack --continue '
                '--title t --format json "x"\n```\n',
                encoding="utf-8",
            )
            proc = run_check(root, "--group", "safety")
            self.assertEqual(proc.returncode, 1, proc.stderr)
            self.assertIn("cờ bị cấm", proc.stderr)

    def test_dangerous_construct_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_tree(tmp)
            skill = (
                root / "factory-skills" / "factory-handoff" / "SKILL.md"
            )
            skill.write_text(
                skill.read_text(encoding="utf-8") + "\nsleep 2\n", encoding="utf-8"
            )
            self.assert_error(root, "safety:")

    def test_self_test_passes_on_shipped_fixtures(self):
        proc = subprocess.run(
            [sys.executable, str(CHECK), "--self-test"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("self-test pass", proc.stdout)

    def test_direction_template_missing_route_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_tree(tmp)
            template = root / "factory-templates" / "factory-direction-template.md"
            template.write_text(
                template.read_text(encoding="utf-8").replace(
                    "## 6. Route đề xuất", "## 6. Phụ lục"
                ),
                encoding="utf-8",
            )
            self.assert_error(root, "brief:")

    def test_scn_bundle_missing_approval_block_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_tree(tmp)
            bundle = root / "factory-fixtures" / "scn-bundle"
            bundle.mkdir(parents=True)
            (bundle / "SCN-FIX-001-MAIN.md").write_text(
                "# SCN\n\nGiven a\nWhen b\nThen c\n", encoding="utf-8"
            )
            proc = run_check(root, "--group", "digest")
            self.assertEqual(proc.returncode, 1, proc.stderr)
            self.assertIn("digest:", proc.stderr)

    def test_manual_brief_must_precede_adapter_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_tree(tmp)
            skill = root / "factory-skills" / "factory-handoff" / "SKILL.md"
            skill.write_text(
                "# Handoff\n\nKiểm Adapter (C6)\n\nGhi Stage Brief chính thức\n",
                encoding="utf-8",
            )
            proc = run_check(root, "--group", "brief")
            self.assertEqual(proc.returncode, 1, proc.stderr)
            self.assertIn("brief:", proc.stderr)

    def test_state_fixture_with_old_agent_id_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_tree(tmp)
            fixture = root / "factory-fixtures"
            fixture.mkdir()
            text = (FACTORY / "factory-fixtures" / "state-valid.md").read_text(
                encoding="utf-8"
            )
            (fixture / "state-valid.md").write_text(
                text.replace("GĐ1: factory-rei", "GĐ1: rei"), encoding="utf-8"
            )
            proc = run_check(root, "--group", "evidence")
            self.assertEqual(proc.returncode, 1, proc.stderr)
            self.assertIn("state-valid", proc.stderr)

    def test_state_fixture_wrong_gate_assurance_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_tree(tmp)
            fixture = root / "factory-fixtures"
            fixture.mkdir()
            text = (FACTORY / "factory-fixtures" / "state-valid.md").read_text(
                encoding="utf-8"
            )
            (fixture / "state-valid.md").write_text(
                text.replace(
                    "| tech | approved | /tmp/fixtures/impl-review-1.md | lifecycle-gates",
                    "| tech | approved | /tmp/fixtures/impl-review-1.md | self-attested",
                ),
                encoding="utf-8",
            )
            proc = run_check(root, "--group", "evidence")
            self.assertEqual(proc.returncode, 1, proc.stderr)
            self.assertIn("assurance", proc.stderr)

    def test_shipped_fixtures_group_passes(self):
        proc = run_check(FACTORY, "--group", "fixtures")
        self.assertEqual(proc.returncode, 0, proc.stderr)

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
            root = self.make_tree(tmp)
            (root / "factory-references" / "factory-harness.md").unlink()
            proc = run_check(root, "--group", "agents")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("agents", proc.stdout)


if __name__ == "__main__":
    unittest.main()
