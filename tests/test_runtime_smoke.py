import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

import runtime_smoke as rs


def _cp(returncode=0, stdout="", stderr=""):
    return subprocess.CompletedProcess(args=["cli"], returncode=returncode, stdout=stdout, stderr=stderr)


class RuntimeSmokeHarness(unittest.TestCase):
    def test_parse_skill_version_reads_frontmatter(self):
        self.assertEqual(rs.parse_skill_version(), "1.2.0")
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "SKILL.md"
            bad.write_text("# No frontmatter\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                rs.parse_skill_version(bad)

            no_ver = Path(tmp) / "NO_VER.md"
            no_ver.write_text("---\nname: demo\nmetadata:\n  category: test\n---\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                rs.parse_skill_version(no_ver)

            custom = Path(tmp) / "CUSTOM.md"
            custom.write_text(
                '---\nname: demo\nmetadata:\n  standard: "agentskills.io"\n  version: "2.3.4"\n---\n',
                encoding="utf-8",
            )
            self.assertEqual(rs.parse_skill_version(custom), "2.3.4")

    def test_sanitize_redacts_secrets_and_truncates(self):
        raw = (
            "auth failed Bearer eyJhbGciOiJIUzI1NiJ9.abc "
            "gho_1234567890abcdef sk-abcdefghijklmnopqrstuv "
            "API_KEY=supersecretvalue123 token: mytok999 "
            + "x" * 400
        )
        cleaned = rs.sanitize(raw, max_len=200)
        self.assertNotIn("eyJhbGciOiJIUzI1NiJ9", cleaned)
        self.assertNotIn("gho_1234567890abcdef", cleaned)
        self.assertNotIn("sk-abcdefghijklmnopqrstuv", cleaned)
        self.assertNotIn("supersecretvalue123", cleaned)
        self.assertNotIn("mytok999", cleaned)
        self.assertIn("[REDACTED]", cleaned)
        self.assertLessEqual(len(cleaned), 200)

    def test_build_command_preserves_agy_and_codex_compatibility(self):
        agy_cmd = rs.build_command("agy", "hi")
        codex_cmd = rs.build_command("codex", "hi")
        self.assertEqual(agy_cmd, ["agy", "--mode", "plan", "--print", "hi"])
        self.assertEqual(codex_cmd, ["codex", "exec", "--sandbox", "read-only", "--ephemeral", "hi"])
        with self.assertRaises(ValueError):
            rs.build_command("unknown", "hi")

    def test_evaluate_response_exact_match_and_no_partial(self):
        probe = "a1b2c3d4"
        good = json.dumps({"version": "1.2.0", "gate4_report": "QA_REPORT.md", "probe_id": probe})
        self.assertEqual(rs.evaluate_response(good + "\n", "1.2.0", probe), "PASS")

        partial_probe = json.dumps({"version": "1.2.0", "gate4_report": "QA_REPORT.md", "probe_id": probe[:-1]})
        res_partial = rs.evaluate_response(partial_probe, "1.2.0", probe)
        self.assertTrue(res_partial.startswith("FAIL: validation failure"))
        self.assertIn("probe_id:", res_partial)

        wrong_ver = json.dumps({"version": "1.1.0", "gate4_report": "QA_REPORT.md", "probe_id": probe})
        self.assertIn("version:", rs.evaluate_response(wrong_ver, "1.2.0", probe))

        dir_prefix = json.dumps({"version": "1.2.0", "gate4_report": "docs/QA_REPORT.md", "probe_id": probe})
        self.assertIn("gate4_report:", rs.evaluate_response(dir_prefix, "1.2.0", probe))

    def test_evaluate_response_distinguishes_parsing_errors(self):
        probe = "deadbeef"
        self.assertTrue(rs.evaluate_response("", "1.2.0", probe).startswith("FAIL: parsing error"))
        self.assertTrue(rs.evaluate_response("1.2.0 QA_REPORT.md deadbeef", "1.2.0", probe).startswith("FAIL: parsing error"))
        self.assertTrue(rs.evaluate_response("[]", "1.2.0", probe).startswith("FAIL: parsing error"))
        extra = json.dumps({"version": "1.2.0", "gate4_report": "QA_REPORT.md", "probe_id": probe, "extra": "x"})
        self.assertTrue(rs.evaluate_response(extra, "1.2.0", probe).startswith("FAIL: parsing error"))
        non_str = json.dumps({"version": 1.2, "gate4_report": "QA_REPORT.md", "probe_id": probe})
        self.assertTrue(rs.evaluate_response(non_str, "1.2.0", probe).startswith("FAIL: parsing error"))

    def test_smoke_outcomes_missing_timeout_auth_runtime_pass(self):
        self.assertEqual(rs.smoke("codex", which=lambda _: None), "BLOCKED: CLI not found")

        def raise_timeout(*args, **kwargs):
            raise subprocess.TimeoutExpired(cmd=args[0], timeout=kwargs["timeout"])

        res_to = rs.smoke("agy", timeout=5, which=lambda _: "/usr/bin/agy", runner=raise_timeout)
        self.assertEqual(res_to, "BLOCKED: timeout after 5s")

        res_auth = rs.smoke(
            "codex",
            which=lambda _: "/usr/bin/codex",
            runner=lambda *a, **k: _cp(1, "", "401 Unauthorized token=secret123"),
        )
        self.assertTrue(res_auth.startswith("BLOCKED: auth error"))
        self.assertNotIn("secret123", res_auth)
        self.assertIn("[REDACTED]", res_auth)

        res_rt = rs.smoke(
            "codex",
            which=lambda _: "/usr/bin/codex",
            runner=lambda *a, **k: _cp(2, "", "sandbox init failed"),
        )
        self.assertTrue(res_rt.startswith("BLOCKED: runtime error"))

        res_pass = rs.smoke(
            "agy",
            which=lambda _: "/usr/bin/agy",
            token_factory=lambda: "cafebabe",
            runner=lambda *a, **k: _cp(
                0,
                json.dumps({"version": "1.2.0", "gate4_report": "QA_REPORT.md", "probe_id": "cafebabe"}),
            ),
        )
        self.assertEqual(res_pass, "PASS")

        def capture_token_len(cmd, cwd, **kwargs):
            text = (Path(cwd) / ".agents/skills/app-studio-orchestrator/references/bus-controls.md").read_text("utf-8")
            line = [ln for ln in text.splitlines() if ln.startswith("Runtime probe ID = ")][-1]
            tok = line.split("= ", 1)[1].strip()
            self.assertEqual(len(tok), 8)  # secrets.token_hex(4) -> 8 hex chars
            return _cp(0, json.dumps({"version": "1.2.0", "gate4_report": "QA_REPORT.md", "probe_id": tok}))

        self.assertEqual(rs.smoke("codex", which=lambda _: "/usr/bin/codex", runner=capture_token_len), "PASS")
