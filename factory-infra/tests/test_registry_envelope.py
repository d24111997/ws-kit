#!/usr/bin/env python3
"""Behavioral tests for the `registry` script against the TMS envelope.

The server answers every business response with the standard envelope
``{success, message, data, code}``. The script must read the artifact from
``data.content`` / ``data.rev`` and branch on ``code`` — never on the old
top-level ``content`` / ``rev`` / ``error`` fields. A stub HTTP server speaks
the envelope so the tests need no network and no real TMS key.
"""

import json
import os
import subprocess
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "factory-infra" / "registry"
NAME = "subagent-registry.json"

REGISTRY_DOC = {
    "project": "tms",
    "task": "T-315",
    "test": {
        "config": {
            "fingerprint_paths": ["factory-infra/registry"],
            "exclude": [],
            "full_suite": "python3 -m pytest factory-infra/tests -q",
            "scope_rule": "full bao phu moi pham vi",
        },
        "runs": [],
        "last": None,
    },
}


def envelope_ok(data):
    return {"success": True, "message": "OK", "data": data, "code": "success"}


def envelope_error(code, message):
    return {"success": False, "message": message, "data": None, "code": code}


class StubHandler(BaseHTTPRequestHandler):
    # behaviour per task ref: "ok" | "task_not_found" | "artifact_not_found"
    #                          | "missing_key" | "store_unavailable"
    modes = {}
    posted = []

    def log_message(self, *args):
        pass

    def _send(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _ref(self):
        parts = self.path.strip("/").split("/")
        # api/v1/tasks/<ref>/artifacts[/<name>]
        return parts[3] if len(parts) > 3 else ""

    def _mode(self):
        return self.modes.get(self._ref(), "ok")

    def do_GET(self):
        mode = self._mode()
        if mode == "task_not_found":
            self._send(404, envelope_error("task_not_found", "Task not found"))
        elif mode == "artifact_not_found":
            self._send(404, envelope_error("artifact_not_found", "Artifact not found"))
        elif mode == "missing_key":
            self._send(401, envelope_error("missing_key", "Missing API key"))
        elif mode == "store_unavailable":
            self._send(503, envelope_error("store_unavailable", "Store unavailable"))
        else:
            self._send(200, envelope_ok({
                "ref": self._ref(),
                "name": NAME,
                "rev": 1,
                "content": REGISTRY_DOC,
            }))

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)
        payload = json.loads(raw.decode("utf-8"))
        type(self).posted.append(payload)
        content = payload.get("content") or {}
        self._send(201, envelope_ok({
            "ref": self._ref(),
            "name": NAME,
            "rev": 2,
            "content": content,
        }))


class RegistryEnvelopeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), StubHandler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def setUp(self):
        StubHandler.modes = {}
        StubHandler.posted = []

    def run_registry(self, *args):
        env = dict(os.environ)
        env["TMS_BASE_URL"] = f"http://127.0.0.1:{self.port}"
        env["TMS_API_KEY"] = "test-key"
        proc = subprocess.run(
            ["bash", str(SCRIPT), *args],
            cwd=REPO, env=env, capture_output=True, text=True, timeout=60,
        )
        return proc.returncode, proc.stdout, proc.stderr

    def test_check_reads_artifact_from_envelope_data(self):
        code, out, err = self.run_registry("check", "T-315", "full")
        self.assertEqual(code, 0, err)
        self.assertEqual(out.strip(), "run")
        self.assertNotIn("không phải object JSON", err)

    def test_config_reads_test_config_from_envelope_data(self):
        code, out, err = self.run_registry("config", "T-315")
        self.assertEqual(code, 0, err)
        self.assertIn("test.config hợp lệ", out)

    def test_write_posts_and_prints_rev_from_envelope_data(self):
        code, out, err = self.run_registry(
            "write", "T-315", "full", "pass", "3", "stub run")
        self.assertEqual(code, 0, err)
        self.assertIn("rev 2", out)
        self.assertEqual(len(StubHandler.posted), 1)
        posted = StubHandler.posted[0]
        self.assertEqual(posted["name"], NAME)
        runs = posted["content"]["test"]["runs"]
        self.assertEqual(runs[0]["result"], "pass")
        self.assertEqual(runs[0]["scope"], "full")

    def test_404_task_not_found_branches_on_code(self):
        StubHandler.modes = {"T-999999": "task_not_found"}
        code, out, err = self.run_registry("check", "T-999999", "full")
        self.assertEqual(code, 1)
        self.assertIn("T-999999 không tồn tại", err)
        self.assertNotIn("không phải object JSON", err)

    def test_404_artifact_not_found_branches_on_code(self):
        StubHandler.modes = {"T-316": "artifact_not_found"}
        code, out, err = self.run_registry("check", "T-316", "full")
        self.assertEqual(code, 1)
        self.assertIn("chưa có subagent-registry.json", err)

    def test_401_prints_auth_code_from_envelope(self):
        StubHandler.modes = {"T-315": "missing_key"}
        code, out, err = self.run_registry("check", "T-315", "full")
        self.assertEqual(code, 1)
        self.assertIn("401 missing_key", err)

    def test_other_errors_print_code_and_message_from_envelope(self):
        StubHandler.modes = {"T-315": "store_unavailable"}
        code, out, err = self.run_registry("check", "T-315", "full")
        self.assertEqual(code, 1)
        self.assertIn("store_unavailable: Store unavailable", err)


if __name__ == "__main__":
    unittest.main()
