"""Opt-in, live CLI checks in disposable workspaces. Uses signed-in model quota."""
import argparse
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import tempfile

SKILL = Path(__file__).resolve().parents[1] / "skills/app-studio-orchestrator"


def smoke(tool):
    if not shutil.which(tool):
        return "BLOCKED: CLI not found"
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        subprocess.run(["git", "init", "-q", tmp], check=True)
        subprocess.run([sys.executable, SKILL/"scripts/install_project.py", tmp],
                       check=True, stdout=subprocess.DEVNULL)
        token = secrets.token_hex(12)
        ref = root/".agents/skills"/SKILL.name/"references/bus-controls.md"
        with ref.open("a", encoding="utf8") as stream:
            stream.write(f"\nRuntime probe ID = {token}\n")
        prompt = ("Use the project-local app-studio-orchestrator in AUDIT mode. Read its SKILL.md and "
                  "references/bus-controls.md in this workspace only. No edits or deployment. "
                  "Output only three space-separated values: metadata version, filename of the "
                  "mandatory Gate 4 report without directory, and Runtime probe ID from that reference.")
        cmd = (["agy", "--mode", "plan", "--print", prompt] if tool == "agy" else
               ["codex", "exec", "--sandbox", "read-only", "--ephemeral", prompt])
        try:
            result = subprocess.run(cmd, cwd=root, stdin=subprocess.DEVNULL, capture_output=True,
                                    text=True, timeout=150)
        except subprocess.TimeoutExpired:
            return "BLOCKED: timeout"
        if result.returncode:
            return f"BLOCKED: CLI exit {result.returncode}. Check login, workspace trust and sandbox."
        if "1.2.0 QA_REPORT.md " + token not in result.stdout:
            return "FAIL: unexpected version, evidence or probe ID"
        return "PASS"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", required=True)
    args = parser.parse_args()
    results = [smoke(name) for name in ("agy", "codex")]
    for tool, result in zip(("Antigravity", "Codex"), results):
        print(tool, result)
    sys.exit(int(results != ["PASS", "PASS"]))
