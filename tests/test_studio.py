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

    def gate(self, n, ok=True):
        file = "docs/QA_REPORT.md" if n == 4 else f"docs/gate{n}.md"
        (self.root/file).write_text("passed test")
        self.bus("gate", str(n), "--file", file, "--by", "tester",
                 "--sha", "a"*40, "--evidence", "fixture", ok=ok)

    def ready(self):
        for i in range(1, 6):
            self.bus("phase", "--set", f"phase-{i}")
            if i != 4:
                self.gate(min(i, 4))

    def flow(self, *actions):
        self.ready()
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
        self.ready()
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

    def test_guards(self):
        self.bus("phase", "--set", "phase-4-build", ok=False)
        for n in range(1, 4):
            self.bus("phase", "--set", f"phase-{n}")
            self.bus("phase", "--set", f"phase-{n+1}", ok=False)
            self.gate(n)
        (self.root/"docs/gate1.md").write_text("changed")
        self.bus("phase", "--set", "phase-4-build", ok=False)

    def test_evidence(self):
        self.ready()
        self.event("candidate", False, sha="b"*40)
        (self.root/"docs/QA_REPORT.md").unlink()
        self.event("candidate", False)
        self.gate(4)
        (self.root/"docs/QA_REPORT.md").write_text("failed")
        self.event("candidate", False)

    def post_bug(self, kind, priority):
        self.bus("post", "--from", "qa", "--to", "dev", "--type", kind,
                 "--severity", priority, "--summary", "regression")

    def test_blockers(self):
        self.ready()
        self.post_bug("QA_BUG", "P0")
        self.post_bug("BLOCKER", "P1")
        self.gate(4, False)
        for mid in ["MSG-0001", "MSG-0002"]:
            self.event("candidate", False)
            self.bus("resolve", "--id", mid, "--by", "qa")
        self.post_bug("QA_BUG", "P2")
        self.gate(4)
        self.event("candidate")
        self.event("stage-pass")
        self.event("approve")
        self.post_bug("QA_BUG", "P1")
        self.event("deploy", False)
        self.event("abort")

    def test_rounds(self):
        self.ready()
        for _ in range(2):
            self.bus("phase", "--set", "phase-4-build")
            self.bus("phase", "--set", "phase-5-qa")
        self.bus("phase", "--set", "phase-4-build", ok=False)
        self.bus("qa-reset", "--by", "owner", "--evidence", "approval")
        self.bus("phase", "--set", "phase-4-build")

    def test_progress(self):
        self.bus("task", "A", "doing", "--title", "design")
        self.bus("task", "A", "done", ok=False)
        self.bus("task", "A", "done", "--evidence", "canvas")
        self.assertIn("100%", self.bus("progress"))
        self.assertIn("design", self.bus("init", "--project", "Demo"))
        self.assertIn("design", self.bus("resume"))

    def test_doctor(self):
        self.bus("doctor", "--require", "studio-missing-tool-123", ok=False)
        self.bus("doctor")

    def test_parallel(self):
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=5) as pool:
            list(pool.map(lambda i: self.bus("task", str(i), "todo", "--title", "parallel"), range(12)))
            list(pool.map(lambda i: self.post_bug("QA_BUG", "P2"), range(12)))
        self.assertEqual(len(json.loads(self.state.read_text())["tasks"]), 12)
        ids = [json.loads(line)["id"] for line in (self.state.parent/"messages.jsonl").read_text().splitlines()]
        self.assertEqual(len(set(ids)), 12)

    def test_backup(self):
        import os
        base = self.root/".agents"
        old = base/"skills"/SKILL.name
        old.mkdir(parents=True)
        (old/"custom").write_text("keep")
        subprocess.run([sys.executable, SKILL/"scripts/setup_hermes.py", "--home-dir", self.root],
                       check=True, capture_output=True, env={**os.environ, "PATH": ""})
        self.assertEqual(next((base/"studio-backups").rglob("custom")).read_text(), "keep")

    def test_reapproval(self):
        self.ready()
        self.post_bug("QA_BUG", "P0")
        self.bus("resolve", "--id", "MSG-0001", "--by", "qa")
        self.event("candidate", False)
        self.gate(4)
        self.event("candidate")

    def test_missing_log(self):
        self.ready()
        (self.state.parent/"messages.jsonl").unlink()
        self.event("candidate", False)
