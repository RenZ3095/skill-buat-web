import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills/app-studio-orchestrator"
BUS = SKILL / "scripts/agent_bus.py"


class Studio(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.state = self.root / ".agent-bus/STATE.json"
        self.bus("init", "--project", "Demo")

    def bus(self, *args, ok=True):
        result = subprocess.run([sys.executable, BUS, *args], cwd=self.root,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0 if ok else 1, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout

    def event(self, action, ok=True, sha="a"*40, target="demo"):
        before = self.state.read_bytes()
        self.bus("release", action, "--sha", sha, "--target", target,
                 "--evidence", "test-record", ok=ok)
        if not ok:
            self.assertEqual(before, self.state.read_bytes())

    def flow(self, *actions):
        self.bus("phase", "--set", "phase-5-qa")
        for action in ("candidate", *actions):
            self.event(action)

    def test_init_resume(self):
        self.assertEqual((self.root/"AGENTS.md").read_text(), (self.root/"GEMINI.md").read_text())
        (self.root/"AGENTS.md").write_text("custom")
        self.bus("init", "--project", "Again")
        self.assertEqual((self.root/"AGENTS.md").read_text(), "custom")

    def test_legacy(self):
        data = json.loads(self.state.read_text())
        data["legacy"] = 42
        self.state.write_text(json.dumps(data))
        self.flow()
        self.assertEqual(json.loads(self.state.read_text())["legacy"], 42)

    def test_handoff(self):
        self.bus("handoff", "--from", "ui-designer", "--to", "fe-engineer", "--summary", "canvas-ready")
        self.assertIn("canvas-ready", self.bus("brief", "fe-engineer"))
        self.bus("brief", "release-manager")

    def test_qa(self):
        self.event("candidate", False)
        self.bus("phase", "--set", "phase-5-qa")
        self.bus("phase", "--set", "phase-4-build")
        self.event("candidate", False)

    def test_stage_failure(self):
        self.flow("stage-fail")
        self.event("approve", False)
        self.assertIn("phase-5", self.bus("status"))

    def test_no_permission(self):
        self.flow("stage-pass")
        self.event("deploy", False)
        self.bus("phase", "--set", "phase-7-production", ok=False)

    def test_revision(self):
        self.flow("stage-pass","approve")
        self.event("deploy", False, sha="b"*40)
        self.event("deploy", False, target="another")
        self.event("abort")

    def test_rollback(self):
        self.flow("stage-pass","approve","deploy","incident","rollback")
        self.assertIn("phase-5", self.bus("status"))

    def test_complete(self):
        self.flow("stage-pass","approve","deploy","verify")
        self.assertIn("phase-8-verified", self.bus("status"))
        self.event("deploy", False)

    def test_manifest(self):
        doc = (SKILL/"SKILL.md").read_text()
        self.assertIn("name: " + SKILL.name, doc.split("---")[1])
        for ref in re.findall(r'\]\(([^):]+)\)', doc):
            self.assertTrue((SKILL/ref).is_file(), ref)
        for i in range(9):
            self.assertIn("### Phase %s:" % i, doc)

    def test_project_install(self):
        cmd = [sys.executable, SKILL/"scripts/install_project.py", self.root]
        subprocess.run(cmd, check=True, capture_output=True)
        self.assertIn(b"Already installed", subprocess.check_output(cmd))
        dest = self.root/".agents/skills"/SKILL.name/"SKILL.md"
        dest.write_text("local")
        self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
        self.assertEqual(dest.read_text(), "local")
        subprocess.run(cmd + ["--upgrade"], check=True, capture_output=True)
        self.assertEqual(next(self.root.glob(".studio-backup-*/SKILL.md")).read_text(), "local")
        self.assertEqual(dest.read_bytes(), (SKILL/"SKILL.md").read_bytes())

    def test_global_layout(self):
        import os
        cmd = [sys.executable, SKILL/"scripts/setup_hermes.py", "--home-dir", self.root]
        for _ in range(2):
            subprocess.run(cmd, check=True, capture_output=True, env={**os.environ, "PATH": ""})
        for path in (".agents/skills", ".gemini/config/skills", ".hermes/skills"):
            self.assertEqual((self.root/path/SKILL.name/"SKILL.md").read_bytes(),
                             (SKILL/"SKILL.md").read_bytes())
