#!/usr/bin/env python3
"""
Cross-platform installer & configurator for App Studio Orchestrator -> Hermes Agent + Antigravity.
Safe by default: never overwrites auth credentials or existing Hermes config.yaml.
"""

from __future__ import annotations

import argparse
import tempfile
import os
import platform
import shutil
import stat
import subprocess
import sys
from pathlib import Path

SKILL_NAME = "app-studio-orchestrator"
RECOMMENDED_HERMES_SKILLS = [
    "DevvGwardo/impeccable",
    "anthropics/skills/frontend-design",
    "obra/superpowers",
]


def run_cmd(cmd: list[str], check: bool = False) -> subprocess.CompletedProcess[str]:
    print(f"$ {' '.join(cmd)}")
    return subprocess.run(cmd, text=True, capture_output=True, check=check)


def replace_install(src: Path, dst: Path, link: bool) -> str:
    """Stage first, keep old installs outside all discovery directories."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.resolve() == src.resolve():
        return "already canonical"
    if dst.resolve() in src.resolve().parents or src.resolve() in dst.resolve().parents:
        raise SystemExit("Refusing nested installation")
    with tempfile.TemporaryDirectory(dir=dst.parent) as staging:
        fresh = Path(staging) / "new"
        mode = "copied"
        if link:
            try:
                fresh.symlink_to(src.resolve(), target_is_directory=True)
                mode = "symlinked"
            except OSError:
                pass
        if not fresh.is_symlink():
            shutil.copytree(src, fresh, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        old = None
        if dst.exists() or dst.is_symlink():
            # All supported destinations end with <config>/skills/<skill>.
            backups = dst.parent.parent / "studio-backups"
            backups.mkdir(exist_ok=True, mode=0o700)
            old = Path(tempfile.mkdtemp(prefix="v-", dir=backups)) / dst.name
            dst.rename(old)
            print(f"[backup] {old}")
        try:
            fresh.rename(dst)
        except OSError:
            if old:
                old.rename(dst)
            raise
        return mode


def sync_directory(src: Path, dst: Path) -> None:
    replace_install(src, dst, False)


def link_or_copy(src: Path, dst: Path) -> str:
    return replace_install(src, dst, True)


def make_scripts_executable(skill_dir: Path) -> None:
    if platform.system() == "Windows":
        return
    scripts_dir = skill_dir / "scripts"
    if not scripts_dir.exists():
        return
    for py_file in scripts_dir.glob("*.py"):
        mode = py_file.stat().st_mode
        py_file.chmod(mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def scaffold_two_seat_profiles(hermes_home: Path, skill_canonical: Path, force_soul: bool = False) -> None:
    """Create starter folders, config.yaml, and SOUL.md for 2 ChatGPT Business seat profiles without touching existing configs."""
    profiles = {
        "builder": (
            "# Hermes Profile: builder (ChatGPT Business Seat A — Primary Coding & Architecture)\n"
            "# Run `hermes -p builder auth add openai-codex` then `hermes -p builder model` to select gpt-6.2-sol (medium).\n"
            "home_mode: profile\n",
            "SOUL.builder.md",
        ),
        "studio-qa": (
            "# Hermes Profile: studio-qa (ChatGPT Business Seat B — PM, Visual Critique & QA)\n"
            "# Run `hermes -p studio-qa auth add openai-codex` then `hermes -p studio-qa model` to select gpt-6.1-terra / gpt-6-luna.\n"
            "home_mode: profile\n",
            "SOUL.studio-qa.md",
        ),
    }
    soul_dir = skill_canonical / "templates" / "hermes"
    for name, (starter_yaml, soul_filename) in profiles.items():
        pdir = hermes_home / "profiles" / name
        pdir.mkdir(parents=True, exist_ok=True)
        cfg = pdir / "config.yaml"
        if not cfg.exists():
            cfg.write_text(starter_yaml, encoding="utf-8")
            print(f"[created] {cfg}")
        else:
            print(f"[kept]    {cfg} (already exists)")

        soul_src = soul_dir / soul_filename
        soul_dst = pdir / "SOUL.md"
        if soul_src.exists():
            if not soul_dst.exists() or force_soul:
                shutil.copy2(soul_src, soul_dst)
                print(f"[soul]    {soul_dst}")
            else:
                print(f"[kept]    {soul_dst} (already exists; pass --force-soul to overwrite)")

        mode = link_or_copy(skill_canonical, pdir / "skills" / SKILL_NAME)
        print(f"[skill]   profile '{name}' -> {mode}")


def main() -> None:
    default_src = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Install & configure app-studio-orchestrator for Hermes + Antigravity")
    parser.add_argument("--source-dir", default=str(default_src), help="Path to app-studio-orchestrator skill folder")
    parser.add_argument("--home-dir", default=str(Path.home()), help="Override user home directory (useful for testing)")
    parser.add_argument("--install-plugins", action="store_true", help="Install Hermes official advanced-delegation plugin")
    parser.add_argument("--install-recommended-skills", action="store_true", help="Install curated UI/Motion/Codebase skills into Hermes")
    parser.add_argument("--setup-2seat-profiles", action="store_true", help="Scaffold builder (Seat A) and studio-qa (Seat B) Hermes profiles with SOUL.md")
    parser.add_argument("--force-soul", action="store_true", help="Overwrite existing profile SOUL.md files when using --setup-2seat-profiles")
    parser.add_argument("--project-dir", help="Optional project repo path to also install into .agents/skills/ and run `hermes skills trust`")
    args = parser.parse_args()

    src = Path(args.source_dir).expanduser().resolve()
    if not (src / "SKILL.md").exists():
        print(f"Error: SKILL.md not found in {src}", file=sys.stderr)
        sys.exit(1)

    home = Path(args.home_dir).expanduser().resolve()
    canonical = home / ".agents" / "skills" / SKILL_NAME
    hermes_home = home / ".hermes"
    hermes_target = hermes_home / "skills" / SKILL_NAME
    agy_target = home / ".gemini" / "config" / "skills" / SKILL_NAME

    print("=== 1. Installing skill to canonical ~/.agents/skills/ ===")
    if src != canonical:
        sync_directory(src, canonical)
        print(f"[synced]  {canonical}")
    else:
        print(f"[ok]      Already at {canonical}")
    make_scripts_executable(canonical)

    print("\n=== 2. Linking into Hermes Agent & Antigravity ===")
    print(f"[hermes]  {hermes_target} -> {link_or_copy(canonical, hermes_target)}")
    print(f"[agy]     {agy_target} -> {link_or_copy(canonical, agy_target)}")

    if args.project_dir:
        proj = Path(args.project_dir).expanduser().resolve()
        proj_target = proj / ".agents" / "skills" / SKILL_NAME
        sync_directory(canonical, proj_target)
        print(f"[project] Synced to {proj_target}")

    if args.setup_2seat_profiles:
        print("\n=== 3. Scaffolding 2-Seat Hermes Profiles (builder & studio-qa + SOUL.md) ===")
        scaffold_two_seat_profiles(hermes_home, canonical, force_soul=args.force_soul)

    print("\n=== 4. Checking Hermes CLI ===")
    hermes_bin = shutil.which("hermes")
    if not hermes_bin:
        print("[warn] `hermes` CLI was not found on PATH.")
        print("       Install Hermes Agent first:")
        print("       curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash")
        print("       (Or install Hermes Desktop from https://www.hermes-agent.org/)")
        return

    print(f"[found]   {hermes_bin}")
    if args.project_dir:
        res = run_cmd(["hermes", "skills", "trust", str(Path(args.project_dir).expanduser().resolve())])
        print(res.stdout.strip() or res.stderr.strip())

    if args.install_plugins:
        print("\n=== 5. Installing Hermes advanced-delegation plugin ===")
        res = run_cmd(["hermes", "plugins", "install", "advanced-delegation"])
        print(res.stdout.strip() or res.stderr.strip())

    if args.install_recommended_skills:
        print("\n=== 6. Installing recommended UI/Codebase skills into Hermes ===")
        for slug in RECOMMENDED_HERMES_SKILLS:
            res = run_cmd(["hermes", "skills", "install", slug])
            print(res.stdout.strip() or res.stderr.strip())

    print("\n=== 7. Verifying local skill visibility in Hermes ===")
    res = run_cmd(["hermes", "skills", "list", "--source", "local"])
    output = (res.stdout + "\n" + res.stderr).strip()
    if SKILL_NAME in output:
        print(f"[OK] '{SKILL_NAME}' is registered and visible in Hermes Agent!")
    else:
        print("[note] Run `hermes skills list --source local` manually to confirm visibility.")

    print(
        "\n=== Next Interactive Steps (Requires Your OAuth Login) ===\n"
        "1. Sign in with ChatGPT Business (Seat A):\n"
        "     hermes auth add openai-codex\n"
        "   (If using 2 profiles for Seat A & Seat B:)\n"
        "     hermes -p builder auth add openai-codex\n"
        "     hermes -p studio-qa auth add openai-codex\n"
        "2. Configure quota-saving subagent routes:\n"
        "     hermes delegation config\n"
        "   Recommended routes:\n"
        "     - build (default): openai-codex / gpt-6.2-sol (effort: medium)\n"
        "     - visual-pm:       openai-codex / gpt-6.1-terra (effort: medium)\n"
        "     - fast-qa:         openai-codex / gpt-6-luna (effort: low)\n"
        "     - deep:            openai-codex / gpt-6.2-astra (effort: high)\n"
        "3. Start a new project with:\n"
        "     /app-studio-orchestrator <describe your app idea>\n"
    )


if __name__ == "__main__":
    main()
