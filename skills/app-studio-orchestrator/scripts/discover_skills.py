#!/usr/bin/env python3
"""
Local Skill Discovery Scanner for Antigravity, Hermes Agent, and Open Agent Skills.
Scans project-local and user-global skill folders, categorizes them by capability,
and identifies gaps where curated GitHub skills (UI, Motion, Codebase, QA) can help.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

CATEGORY_KEYWORDS: dict[str, tuple[str, ...]] = {
    "ui-design": (
        "ui",
        "ux",
        "design",
        "frontend",
        "figma",
        "canvas",
        "typography",
        "color",
        "tailwind",
        "shadcn",
        "impeccable",
        "landing",
        "css",
        "brand",
        "a11y",
        "accessibility",
        "stitch",
    ),
    "motion-animation": (
        "motion",
        "animat",
        "gsap",
        "framer",
        "lottie",
        "rive",
        "remotion",
        "easing",
        "spring",
        "shader",
        "three.js",
        "3d",
        "transition",
    ),
    "codebase-craft": (
        "react",
        "next",
        "typescript",
        "architect",
        "refactor",
        "clean",
        "pattern",
        "superpower",
        "debug",
        "review",
        "backend",
        "api",
        "database",
        "prisma",
        "drizzle",
        "security",
    ),
    "qa-testing": (
        "qa",
        "test",
        "tdd",
        "playwright",
        "cypress",
        "e2e",
        "verify",
        "verification",
        "audit",
        "lint",
        "browser",
        "webapp-testing",
    ),
    "product-planning": (
        "prd",
        "srs",
        "plan",
        "brainstorm",
        "spec",
        "requirement",
        "grill",
        "product",
    ),
}

GAP_SUGGESTIONS: dict[str, list[str]] = {
    "ui-design": [
        "pbakaus/impeccable (anti-AI-slop UI polish & design systems)",
        "anthropics/skills --skill frontend-design",
        "vercel-labs/agent-skills --skill web-design-guidelines",
    ],
    "motion-animation": [
        "LottieFiles/motion-design-skill (timing, easing, UI choreography)",
        "frankxai/awesome-motion-design-agent-skills (Motion, GSAP, Lottie, Rive)",
    ],
    "codebase-craft": [
        "obra/superpowers (TDD, systematic debugging, code review)",
        "vercel-labs/agent-skills --skill react-best-practices",
    ],
    "qa-testing": [
        "anthropics/skills --skill webapp-testing",
        "obra/superpowers (verification-before-completion & TDD)",
    ],
}


def parse_frontmatter(skill_md: Path) -> tuple[str, str]:
    text = skill_md.read_text(encoding="utf-8", errors="replace")
    match = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    name = skill_md.parent.name
    description = ""
    if not match:
        return name, description
    block = match.group(1)
    name_m = re.search(r"(?m)^name:\s*['\"]?([^\n'\"]+)['\"]?\s*$", block)
    if name_m:
        name = name_m.group(1).strip()

    # Handle single-line or folded/literal multi-line YAML description
    desc_m = re.search(
        r"(?m)^description:\s*(?:[>|]-?\s*\n((?:[ \t]+.*\n?)+)|['\"]?([^\n]+)['\"]?)",
        block,
    )
    if desc_m:
        if desc_m.group(1):
            description = " ".join(line.strip() for line in desc_m.group(1).splitlines() if line.strip())
        elif desc_m.group(2):
            description = desc_m.group(2).strip().strip("'\"")
    return name, description


def categorize(name: str, description: str) -> list[str]:
    haystack = f"{name} {description}".lower()
    cats: list[str] = []
    for cat, words in CATEGORY_KEYWORDS.items():
        if any(w in haystack for w in words):
            cats.append(cat)
    return cats or ["other"]


def scan_directories(project_dir: Path, extra_dirs: list[str]) -> list[dict[str, Any]]:
    home = Path.home()
    roots: list[tuple[str, Path]] = [
        ("project:.agents", project_dir / ".agents" / "skills"),
        ("project:.agent", project_dir / ".agent" / "skills"),
        ("project:.hermes", project_dir / ".hermes" / "skills"),
        ("project:.claude", project_dir / ".claude" / "skills"),
        ("project:.codex", project_dir / ".codex" / "skills"),
        ("global:antigravity", home / ".gemini" / "config" / "skills"),
        ("global:hermes", home / ".hermes" / "skills"),
        ("global:agentskills", home / ".agents" / "skills"),
        ("global:claude", home / ".claude" / "skills"),
        ("global:codex", home / ".codex" / "skills"),
    ]
    for idx, extra in enumerate(extra_dirs, start=1):
        roots.append((f"extra:{idx}", Path(extra).expanduser()))

    seen_realpaths: set[Path] = set()
    discovered: list[dict[str, Any]] = []

    for source, base in roots:
        if not base.exists() or not base.is_dir():
            continue
        for skill_md in sorted(base.rglob("SKILL.md")):
            # Limit recursion depth to avoid scanning node_modules or huge subtrees
            rel_parts = skill_md.relative_to(base).parts
            if len(rel_parts) > 4 or any(p.startswith(".") or p == "node_modules" for p in rel_parts[:-1]):
                continue
            resolved = skill_md.resolve()
            if resolved in seen_realpaths:
                continue
            seen_realpaths.add(resolved)
            name, description = parse_frontmatter(skill_md)
            if name == "app-studio-orchestrator":
                continue
            discovered.append(
                {
                    "name": name,
                    "source": source,
                    "path": str(skill_md),
                    "categories": categorize(name, description),
                    "description": description[:220],
                }
            )
    return discovered


def main() -> None:
    parser = argparse.ArgumentParser(description="Discover local Antigravity/Hermes/Agent skills")
    parser.add_argument("--project-dir", default=".", help="Project root directory (default: .)")
    parser.add_argument("--extra-dir", action="append", default=[], help="Additional skills directory to scan")
    parser.add_argument("--save", help="Optional path to save JSON report (e.g., .agent-bus/discovered-skills.json)")
    parser.add_argument("--json", action="store_true", help="Print JSON to stdout instead of Markdown summary")
    args = parser.parse_args()

    project_dir = Path(args.project_dir).resolve()
    skills = scan_directories(project_dir, args.extra_dir)

    covered = {cat for s in skills for cat in s["categories"]}
    missing = {cat: GAP_SUGGESTIONS[cat] for cat in GAP_SUGGESTIONS if cat not in covered}

    report = {
        "project_dir": str(project_dir),
        "total_discovered": len(skills),
        "skills": skills,
        "missing_categories": missing,
    }

    if args.save:
        out_path = Path(args.save)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return

    print(f"# Local Skill Radar ({len(skills)} skills found)")
    if skills:
        for s in skills:
            print(f"- `{s['name']}` [{', '.join(s['categories'])}] ({s['source']}) -> `{s['path']}`")
    else:
        print("- No local custom skills found in standard project/global folders yet.")

    if missing:
        print("\n## Suggested GitHub Skills to Fill Gaps")
        for cat, recs in missing.items():
            print(f"- **{cat}**:")
            for rec in recs:
                print(f"  - {rec}")
    else:
        print("\nAll core capability categories (UI, Motion, Codebase, QA) are covered locally!")


if __name__ == "__main__":
    main()
