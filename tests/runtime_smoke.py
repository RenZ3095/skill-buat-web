"""Opt-in, live CLI checks in disposable workspaces. Uses signed-in model quota."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import sys
import tempfile

SKILL = Path(__file__).resolve().parents[1] / "skills/app-studio-orchestrator"
EXPECTED_GATE4_REPORT = "QA_REPORT.md"
EXPECTED_KEYS = frozenset({"version", "gate4_report", "probe_id"})

_SECRET_PATTERNS = (
    (re.compile(r"Bearer\s+[A-Za-z0-9._~+/=-]+"), "Bearer [REDACTED]"),
    (re.compile(r"\b(?:gh[pousr]_|github_pat_|sk-|xox[baprs]-|AKIA)[A-Za-z0-9_-]{8,}"), "[REDACTED]"),
    (
        re.compile(r"(?i)\b(api[_-]?key|token|secret|password|authorization)\s*([:=])\s*['\"]?[^\s'\",;]+"),
        r"\1\2[REDACTED]",
    ),
)

_AUTH_ERROR_PATTERN = re.compile(
    r"(?i)\b(not logged in|login required|please log in|sign in|unauthorized|authentication failed|invalid api key|expired token|401)\b"
)


def parse_skill_version(skill_md: Path | None = None) -> str:
    """Read metadata.version strictly from SKILL.md YAML frontmatter."""
    target = skill_md or (SKILL / "SKILL.md")
    text = target.read_text(encoding="utf-8")
    match = re.match(r"^---\s*\n(.*?)\n---(?:\s*\n|\Z)", text, re.DOTALL)
    if not match:
        raise ValueError(f"Missing YAML frontmatter in {target}")
    block = match.group(1)
    ver_match = re.search(
        r"(?ms)^metadata:\s*\n(?:[ \t]+[^\n]*\n)*?[ \t]+version:\s*['\"]?([0-9]+\.[0-9]+\.[0-9]+(?:[-+][A-Za-z0-9.-]+)?)['\"]?\s*$",
        block,
    )
    if not ver_match:
        raise ValueError(f"Missing metadata.version in {target}")
    return ver_match.group(1)


def sanitize(text: str | None, max_len: int = 300) -> str:
    """Redact credential-like patterns and bound diagnostic output length."""
    cleaned = text or ""
    for pattern, replacement in _SECRET_PATTERNS:
        cleaned = pattern.sub(replacement, cleaned)
    cleaned = " ".join(cleaned.split())
    if len(cleaned) > max_len:
        return cleaned[: max_len - 3] + "..."
    return cleaned


def build_prompt() -> str:
    return (
        "Use the project-local app-studio-orchestrator in AUDIT mode. Read its SKILL.md and "
        "references/bus-controls.md in this workspace only. No edits or deployment. "
        'Output only one JSON object with exact keys "version", "gate4_report", and "probe_id": '
        "metadata.version from SKILL.md, the filename of the mandatory Gate 4 report without directory, "
        "and the exact Runtime probe ID from references/bus-controls.md. "
        "No markdown fences and no extra text."
    )


def build_command(tool: str, prompt: str) -> list[str]:
    if tool == "agy":
        return ["agy", "--mode", "plan", "--print", prompt]
    if tool == "codex":
        return ["codex", "exec", "--sandbox", "read-only", "--ephemeral", prompt]
    raise ValueError(f"Unsupported runtime tool: {tool}")


def is_auth_error(stdout: str, stderr: str) -> bool:
    return bool(_AUTH_ERROR_PATTERN.search(f"{stdout}\n{stderr}"))


def evaluate_response(stdout: str, expected_version: str, expected_probe: str) -> str:
    """Validate structured CLI output with exact matching (no partial matches)."""
    raw = (stdout or "").strip()
    if not raw:
        return "FAIL: parsing error (empty stdout)"
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        return f"FAIL: parsing error (invalid JSON at pos {exc.pos}: {sanitize(raw)})"

    if not isinstance(payload, dict):
        return f"FAIL: parsing error (expected JSON object, got {type(payload).__name__}: {sanitize(raw)})"

    keys = set(payload.keys())
    if keys != EXPECTED_KEYS:
        missing = sorted(EXPECTED_KEYS - keys)
        extra = sorted(keys - EXPECTED_KEYS)
        return f"FAIL: parsing error (missing keys={missing}, extra keys={extra})"

    for key in sorted(EXPECTED_KEYS):
        if not isinstance(payload[key], str):
            return f"FAIL: parsing error (key '{key}' must be string, got {type(payload[key]).__name__})"

    mismatches: list[str] = []
    expected_map = {
        "version": expected_version,
        "gate4_report": EXPECTED_GATE4_REPORT,
        "probe_id": expected_probe,
    }
    for key in ("version", "gate4_report", "probe_id"):
        if payload[key] != expected_map[key]:
            mismatches.append(
                f"{key}: expected={expected_map[key]!r} got={sanitize(payload[key], 80)!r}"
            )
    if mismatches:
        return "FAIL: validation failure (" + "; ".join(mismatches) + ")"
    return "PASS"


def smoke(
    tool: str,
    *,
    timeout: int = 150,
    runner=subprocess.run,
    which=shutil.which,
    expected_version: str | None = None,
    token_factory=lambda: secrets.token_hex(4),
) -> str:
    if not which(tool):
        return "BLOCKED: CLI not found"
    version = expected_version if expected_version is not None else parse_skill_version()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        subprocess.run(["git", "init", "-q", tmp], check=True)
        subprocess.run(
            [sys.executable, str(SKILL / "scripts/install_project.py"), tmp],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        token = token_factory()
        ref = root / ".agents/skills" / SKILL.name / "references/bus-controls.md"
        with ref.open("a", encoding="utf8") as stream:
            stream.write(f"\nRuntime probe ID = {token}\n")
        cmd = build_command(tool, build_prompt())
        try:
            result = runner(
                cmd,
                cwd=root,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                timeout=timeout,
            )
        except subprocess.TimeoutExpired:
            return f"BLOCKED: timeout after {timeout}s"
        except OSError as exc:
            return f"BLOCKED: runtime error ({sanitize(str(exc))})"

        if result.returncode:
            diag = sanitize(result.stderr or result.stdout)
            if is_auth_error(result.stdout, result.stderr):
                return f"BLOCKED: auth error (exit {result.returncode}: {diag})"
            return f"BLOCKED: runtime error (exit {result.returncode}: {diag})"

        return evaluate_response(result.stdout, version, token)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", required=True)
    parser.parse_args()
    results = [smoke(name) for name in ("agy", "codex")]
    for tool, result in zip(("Antigravity", "Codex"), results):
        print(tool, result)
    sys.exit(int(results != ["PASS", "PASS"]))
