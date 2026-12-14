#!/usr/bin/env python3
"""Behavioral tests for factory-opencode-open.py — model kế thừa từ phiên gọi Adapter."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "factory-implementation" / "factory-opencode-open.py"

TITLE = "T-285 — thử kế thừa model"
PROMPT = "T-285. Trả lời đúng một từ: OK."
NEW_SESSION = "ses_new123"

FAKE_OPENCODE = """#!/bin/sh
if [ "$1" = "api" ] && [ "$2" = "get" ]; then
  printf '%s\\n' "$3" >> "$FAKE_API_LOG"
  case "$3" in
    *"$FAKE_CALLER_ID"*) cat "$FAKE_CALLER_JSON" ;;
    *) cat "$FAKE_SESSION_JSON" ;;
  esac
  exit "${FAKE_API_EXIT:-0}"
fi
if [ "$1" = "run" ]; then
  printf '%s\\n' "$@" > "$FAKE_RUN_ARGS"
  printf '%s\\n' '{"type":"session","sessionID":"ses_new123"}'
  exit 0
fi
echo "fake opencode: lệnh lạ: $*" >&2
exit 9
"""

CALLER_ID = "ses_caller1"


def model(provider="opencode-go", model_id="deepseek-v4.1-flash", variant=None):
    data = {"providerID": provider, "id": model_id}
    if variant is not None:
        data["variant"] = variant
    return data


class AdapterModelTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(os.path.realpath(self._tmp.name))
        self.bin = self.root / "bin"
        self.bin.mkdir()
        fake = self.bin / "opencode"
        fake.write_text(FAKE_OPENCODE, encoding="utf-8")
        fake.chmod(0o755)

        self.workdir = self.root / "work"
        self.workdir.mkdir()
        self.run_args = self.root / "run-args.txt"
        self.api_log = self.root / "api-log.txt"
        self.caller_json = self.root / "caller.json"
        self.session_json = self.root / "session.json"

        self.set_caller(model=model(variant="warm"))
        self.set_session(agent="factory-jack", title=TITLE, directory=self.workdir)
        self.env_extra = {"FAKE_API_EXIT": "0"}

    def tearDown(self):
        self._tmp.cleanup()

    def set_caller(self, model=None, session_id=CALLER_ID):
        payload = {"data": {"id": session_id}}
        if model is not None:
            payload["data"]["model"] = model
        self.caller_json.write_text(json.dumps(payload), encoding="utf-8")

    def set_session(self, agent="factory-jack", title=TITLE, directory=None):
        self.session_json.write_text(json.dumps({"data": {
            "id": NEW_SESSION,
            "agent": agent,
            "title": title,
            "location": {"directory": str(directory or self.workdir)},
        }}), encoding="utf-8")

    def run_adapter(self, *extra, caller=CALLER_ID):
        env = {k: v for k, v in os.environ.items() if k != "OPENCODE_SESSION_ID"}
        env.update({
            "PATH": f"{self.bin}{os.pathsep}{env.get('PATH', '')}",
            "FAKE_CALLER_ID": CALLER_ID,
            "FAKE_CALLER_JSON": str(self.caller_json),
            "FAKE_SESSION_JSON": str(self.session_json),
            "FAKE_RUN_ARGS": str(self.run_args),
            "FAKE_API_LOG": str(self.api_log),
            **self.env_extra,
        })
        if caller is not None:
            env["OPENCODE_SESSION_ID"] = caller
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "--workdir", str(self.workdir),
             "--agent", "factory-jack", "--title", TITLE, "--prompt", PROMPT, *extra],
            cwd=self.workdir, env=env, capture_output=True, text=True,
        )
        self.assertEqual(proc.stderr, "", proc.stderr)
        return proc.returncode, json.loads(proc.stdout)

    def opened_argv(self):
        self.assertTrue(self.run_args.is_file(), "lệnh run chưa được gọi")
        return self.run_args.read_text(encoding="utf-8").splitlines()

    def assert_model_flag(self, argv, expected):
        self.assertIn("--model", argv)
        self.assertEqual(argv[argv.index("--model") + 1], expected)

    def assert_no_model_flag(self, argv):
        self.assertNotIn("--model", argv)

    # --- Có model ở phiên gọi: truyền --model -------------------------------

    def test_dry_run_inherits_caller_model_with_variant(self):
        code, out = self.run_adapter("--dry-run")
        self.assertEqual(code, 0)
        self.assertEqual(out["status"], "dry-run")
        self.assertEqual(out["model"], "opencode-go/deepseek-v4.1-flash#warm")
        self.assert_model_flag(out["command"], "opencode-go/deepseek-v4.1-flash#warm")

    def test_provider_and_model_with_slash_are_kept(self):
        self.set_caller(model=model("openrouter", "deepseek/deepseek-v4.1-flash", "high"))
        code, out = self.run_adapter("--dry-run")
        self.assertEqual(code, 0)
        self.assert_model_flag(out["command"], "openrouter/deepseek/deepseek-v4.1-flash#high")

    def test_default_variant_is_omitted(self):
        self.set_caller(model=model(variant="default"))
        code, out = self.run_adapter("--dry-run")
        self.assertEqual(code, 0)
        self.assert_model_flag(out["command"], "opencode-go/deepseek-v4.1-flash")

    def test_missing_variant_gives_plain_model(self):
        self.set_caller(model=model())
        code, out = self.run_adapter("--dry-run")
        self.assertEqual(code, 0)
        self.assert_model_flag(out["command"], "opencode-go/deepseek-v4.1-flash")

    # --- Không có model ở phiên gọi: không truyền --------------------------

    def test_no_caller_session_means_no_model(self):
        code, out = self.run_adapter("--dry-run", caller=None)
        self.assertEqual(code, 0)
        self.assertIsNone(out["model"])
        self.assert_no_model_flag(out["command"])

    def test_invalid_caller_session_id_is_not_looked_up(self):
        code, out = self.run_adapter("--dry-run", caller="not-a-session")
        self.assertEqual(code, 0)
        self.assert_no_model_flag(out["command"])
        self.assertFalse(self.api_log.exists(), "không được gọi API với ID sai pattern")

    def test_unreadable_caller_session_means_no_model(self):
        self.env_extra["FAKE_API_EXIT"] = "1"
        code, out = self.run_adapter("--dry-run")
        self.assertEqual(code, 0)
        self.assert_no_model_flag(out["command"])

    def test_caller_without_model_means_no_model(self):
        self.set_caller(model=None)
        code, out = self.run_adapter("--dry-run")
        self.assertEqual(code, 0)
        self.assert_no_model_flag(out["command"])

    # --- Lượt mở thật: lệnh run mang --model, xác minh không so model ------

    def test_real_run_passes_model_to_opencode_run(self):
        self.set_session(agent="factory-jack", title=TITLE, directory=self.workdir)
        code, out = self.run_adapter()
        self.assertEqual(code, 0, out)
        self.assertEqual(out["status"], "session-verified")
        self.assert_model_flag(self.opened_argv(), "opencode-go/deepseek-v4.1-flash#warm")

    def test_real_run_without_caller_model_still_verifies(self):
        code, out = self.run_adapter(caller=None)
        self.assertEqual(code, 0, out)
        self.assertEqual(out["status"], "session-verified")
        self.assert_no_model_flag(self.opened_argv())


if __name__ == "__main__":
    unittest.main()
