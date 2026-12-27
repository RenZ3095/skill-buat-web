#!/usr/bin/env python3
"""
Zero-Reread Inter-Agent State Bus & Context Brief Generator.
Works identically in Antigravity and Hermes Agent with Python 3 stdlib only.
"""

from __future__ import annotations

import argparse
import studio_controls as controls
import datetime as dt
import hashlib
import json
import sys
import re
from pathlib import Path
from typing import Any

BUS_DIR_NAME = ".agent-bus"
STATE_FILE = "STATE.json"
MESSAGES_FILE = "messages.jsonl"
HANDOFFS_DIR = "handoffs"
SKILLS_FILE = "discovered-skills.json"

ROLE_SKILL_CATEGORIES: dict[str, list[str]] = {
    "devops-engineer": ["codebase-craft", "qa-testing"],
    "release-manager": ["qa-testing"],
    "maintenance-agent": ["qa-testing"],
    "orchestrator": ["product-planning", "codebase-craft"],
    "pm-analyst": ["product-planning"],
    "architect": ["codebase-craft", "product-planning"],
    "ui-designer": ["ui-design", "motion-animation"],
    "fe-engineer": ["ui-design", "motion-animation", "codebase-craft"],
    "be-engineer": ["codebase-craft", "qa-testing"],
    "qa-guardian": ["qa-testing", "ui-design", "motion-animation"],
}

ROLE_CONTRACT_PREFIXES: dict[str, tuple[str, ...]] = {
    **{role: ("docs/releases/", "docs/QA_REPORT.md", "docs/ARCHITECTURE.md")
       for role in ("devops-engineer", "release-manager", "maintenance-agent")},
    "orchestrator": ("contracts/", "docs/"),
    "pm-analyst": ("docs/PRD.md", "docs/SRS.md"),
    "architect": ("docs/SRS.md", "contracts/"),
    "ui-designer": ("docs/DESIGN_SYSTEM.md", "contracts/design-tokens", "contracts/component-inventory", "design/"),
    "fe-engineer": ("contracts/design-tokens", "contracts/component-inventory", "contracts/api-contract", "design/canvas.html"),
    "be-engineer": ("contracts/api-contract", "contracts/db-schema", "contracts/schema"),
    "qa-guardian": ("docs/SRS.md", "contracts/", "design/canvas.html", "docs/QA_REPORT.md"),
}


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def bus_root(project_dir: Path) -> Path:
    return project_dir / BUS_DIR_NAME


def load_state(project_dir: Path) -> dict[str, Any]:
    state_path = bus_root(project_dir) / STATE_FILE
    if not state_path.exists():
        print(f"Error: {state_path} not found. Run `agent_bus.py init --project <name>` first.", file=sys.stderr)
        sys.exit(1)
    return json.loads(state_path.read_text(encoding="utf-8"))


def save_state(project_dir: Path, state: dict[str, Any]) -> None:
    state["updated_at"] = utc_now()
    state_path = bus_root(project_dir) / STATE_FILE
    controls.atomic(state_path, json.dumps(state, indent=2, ensure_ascii=False) + "\n")


def load_messages(project_dir: Path) -> list[dict[str, Any]]:
    msg_path = bus_root(project_dir) / MESSAGES_FILE
    if not msg_path.exists():
        return []
    messages: list[dict[str, Any]] = []
    for line in msg_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            messages.append(json.loads(line))
    return messages


def append_message(project_dir: Path, payload: dict[str, Any]) -> dict[str, Any]:
    messages = load_messages(project_dir)
    msg_id = f"MSG-{len(messages) + 1:04d}"
    entry = {
        "id": msg_id,
        "timestamp": utc_now(),
        "status": "open",
        **payload,
    }
    msg_path = bus_root(project_dir) / MESSAGES_FILE
    controls.atomic(msg_path, "".join(json.dumps(m, ensure_ascii=False) + "\n" for m in [*messages, entry]))
    return entry


def short_sha(path: Path) -> str:
    if not path.exists() or not path.is_file():
        return "missing"
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return digest[:10]


def split_csv(raw: str | None) -> list[str]:
    if not raw:
        return []
    return [item.strip() for item in raw.split(",") if item.strip()]


def cmd_init(args: argparse.Namespace) -> None:
    root = Path(args.dir).resolve()
    bdir = bus_root(root)
    (bdir / HANDOFFS_DIR).mkdir(parents=True, exist_ok=True)
    for sub in ("docs", "contracts", "design/assets", "design/figma-export"):
        (root / sub).mkdir(parents=True, exist_ok=True)

    state_path = bdir / STATE_FILE
    if state_path.exists() and not args.force:
        print(f"Bus already initialized at {bdir}. Use --force to reinitialize.")
        return

    state = {
        "project": args.project,
        "phase": "phase-0-kickoff",
        "created_at": utc_now(),
        "updated_at": utc_now(),
        "locked_decisions": [],
        "files": {},
        "handoffs": [],
    }
    save_state(root, state)
    msg_path = bdir / MESSAGES_FILE
    if not msg_path.exists() or args.force:
        msg_path.write_text("", encoding="utf-8")

    # Auto-generate AGENTS.md and GEMINI.md so Antigravity & Hermes enforce zero-reread rules
    template_path = Path(__file__).resolve().parent.parent / "templates" / "AGENTS.template.md"
    if template_path.exists():
        rendered = (
            template_path.read_text(encoding="utf-8")
            .replace("{{PROJECT_NAME}}", args.project)
            .replace("{{AGENT_BUS_SCRIPT}}", str(Path(__file__).resolve()))
        )
        for rule_file in ("AGENTS.md", "GEMINI.md"):
            target = root / rule_file
            if not target.exists() or args.force:
                target.write_text(rendered, encoding="utf-8")
                print(f"[created] {target}")
            else:
                print(f"[kept]    {target} (already exists)")

    print(f"Initialized App Studio bus for '{args.project}' at {bdir}")


ACTIVE = {"candidate", "staged", "authorized", "deployed", "incident"}
TRANSITIONS = {
    "stage-pass": ({"candidate"}, "staged", "phase-6-staging"),
    "stage-fail": ({"candidate", "staged"}, "failed", "phase-5-qa"),
    "approve": ({"staged"}, "authorized", "phase-7-production"),
    "deploy": ({"authorized"}, "deployed", "phase-8-verification"),
    "verify": ({"deployed"}, "verified", "phase-8-verified"),
    "incident": ({"deployed", "verified", "authorized"}, "incident", "phase-8-recovery"),
    "rollback": ({"incident"}, "rolled-back", "phase-5-qa"),
    "abort": ({"candidate", "staged", "authorized"}, "aborted", "phase-5-qa"),
}


def cmd_release(args: argparse.Namespace) -> None:
    """Record evidence only. No provider requests or implicit approvals."""
    root = Path(args.dir).resolve()
    state = load_state(root)
    previous = state.get("release", {})
    action = args.action
    if not re.fullmatch("[a-f0-9]{40}", args.sha) or not args.target.strip() or not args.evidence.strip():
        raise SystemExit("Provide full lowercase SHA, target and evidence reference")
    if action == "candidate":
        if not re.match(r"^phase-5(?:-|$)", state["phase"]) or previous.get("status") in ACTIVE:
            raise SystemExit("Require Phase 5 and a closed previous release")
        status, phase = "candidate", "phase-6-staging"
    else:
        allowed, status, phase = TRANSITIONS[action]
        if (previous.get("status") not in allowed or previous.get("sha") != args.sha
                or previous.get("target") != args.target):
            raise SystemExit("Invalid release transition, SHA or target")
    if action in ("candidate", "stage-pass", "approve", "deploy", "verify"):
        if not (bus_root(root)/MESSAGES_FILE).is_file():
            raise SystemExit("Restore missing message log before release")
        controls.check_qa(load_messages(root))
        controls.check(root, state, 4, args.sha)
    if action in ("stage-fail", "rollback", "abort"):
        state.get("gates", {}).pop("4", None)
    if action == "verify":
        state["qa_rounds"] = 0
    event = dict(sha=args.sha, target=args.target, status=status,
                 evidence=args.evidence, action=action, at=utc_now())
    state.setdefault("release_history", []).append(event)
    state.update(phase=phase, release=event)
    save_state(root, state)
    print(phase, status)


def cmd_phase(args: argparse.Namespace) -> None:
    root = Path(args.dir).resolve()
    state = load_state(root)
    if args.set:
        if controls.phase_id(state["phase"]) == 8 and controls.phase_id(args.set) == 5:
            raise SystemExit("Re-enter build or an earlier phase for the next release")
        if re.match(r"^phase-[678](?:-|$)", args.set) or state.get("release", {}).get("status") in ACTIVE:
            raise SystemExit("Use release for stages 6–8 and recovery")
        controls.advance(root, state, args.set)
    for decision in args.decision or []:
        if decision not in state["locked_decisions"]:
            state["locked_decisions"].append(decision)
    save_state(root, state)
    print(f"Phase: {state['phase']} | Locked decisions: {len(state['locked_decisions'])}")


def cmd_register(args: argparse.Namespace) -> None:
    root = Path(args.dir).resolve()
    state = load_state(root)
    rel_path = args.path.strip().lstrip("./")
    full_path = root / rel_path
    state["files"][rel_path] = {
        "owner": args.owner,
        "summary": args.summary.strip(),
        "exports": split_csv(args.exports),
        "sha": short_sha(full_path),
        "updated_at": utc_now(),
    }
    save_state(root, state)
    print(f"Registered {rel_path} (sha={state['files'][rel_path]['sha']}, owner={args.owner})")


def cmd_handoff(args: argparse.Namespace) -> None:
    root = Path(args.dir).resolve()
    state = load_state(root)
    idx = len(state["handoffs"]) + 1
    filename = f"{idx:02d}-{args.sender}-to-{args.recipient}.json"
    packet = {
        "id": f"HO-{idx:02d}",
        "timestamp": utc_now(),
        "from": args.sender,
        "to": args.recipient,
        "summary": args.summary.strip(),
        "artifacts": split_csv(args.artifacts),
        "anchors": split_csv(args.anchors),
        "skip": split_csv(args.skip),
    }
    out_file = bus_root(root) / HANDOFFS_DIR / filename
    out_file.write_text(json.dumps(packet, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    state["handoffs"].append(
        {
            "id": packet["id"],
            "from": packet["from"],
            "to": packet["to"],
            "file": f"{BUS_DIR_NAME}/{HANDOFFS_DIR}/{filename}",
            "timestamp": packet["timestamp"],
        }
    )
    save_state(root, state)
    append_message(
        root,
        {
            "from": args.sender,
            "to": args.recipient,
            "type": "HANDOFF",
            "severity": "INFO",
            "summary": packet["summary"],
            "refs": packet["artifacts"] + packet["anchors"],
            "handoff_id": packet["id"],
        },
    )
    print(f"Handoff {packet['id']} written to {out_file}")


def cmd_post(args: argparse.Namespace) -> None:
    root = Path(args.dir).resolve()
    load_state(root)
    entry = append_message(
        root,
        {
            "from": args.sender,
            "to": args.recipient,
            "type": args.type,
            "severity": args.severity,
            "summary": args.summary.strip(),
            "refs": split_csv(args.refs),
        },
    )
    if controls.blocking([entry]):
        state = load_state(root)
        if state.get("gates", {}).pop("4", None):
            save_state(root, state)
    print(f"Posted {entry['id']} [{entry['type']}/{entry['severity']}] {entry['from']} -> {entry['to']}")


def cmd_resolve(args: argparse.Namespace) -> None:
    root = Path(args.dir).resolve()
    messages = load_messages(root)
    found = False
    for msg in messages:
        if msg.get("id") == args.id:
            msg["status"] = "resolved"
            msg["resolved_by"] = args.by
            msg["resolved_at"] = utc_now()
            if args.note:
                msg["resolution_note"] = args.note
            found = True
            break
    if not found:
        print(f"Error: message {args.id} not found.", file=sys.stderr)
        sys.exit(1)
    msg_path = bus_root(root) / MESSAGES_FILE
    controls.atomic(msg_path, "".join(json.dumps(m, ensure_ascii=False) + "\n" for m in messages))
    print(f"Resolved {args.id} by {args.by}")


def cmd_brief(args: argparse.Namespace) -> None:
    root = Path(args.dir).resolve()
    state = load_state(root)
    role = args.role
    messages = load_messages(root)

    lines: list[str] = [
        f"# Targeted Brief for `{role}` — Project: {state['project']}",
        f"- **Current Phase**: `{state['phase']}` | **Updated**: {state['updated_at']}",
        "",
        "## Locked Decisions (Do Not Re-Debate)",
    ]
    if state["locked_decisions"]:
        for dec in state["locked_decisions"]:
            lines.append(f"- {dec}")
    else:
        lines.append("- (None yet)")

    # Relevant handoffs addressed to this role
    lines.append("")
    lines.append("## Incoming Handoffs")
    handoff_entries = [h for h in state["handoffs"] if h["to"] in (role, "all")]
    if handoff_entries:
        for h in handoff_entries[-3:]:
            hf = root / h["file"]
            if hf.exists():
                pkt = json.loads(hf.read_text(encoding="utf-8"))
                lines.append(f"### {pkt['id']} (`{pkt['from']}` -> `{pkt['to']}`)")
                lines.append(f"- **Summary**: {pkt['summary']}")
                if pkt.get("artifacts"):
                    lines.append(f"- **Read Artifacts**: {', '.join(f'`{a}`' for a in pkt['artifacts'])}")
                if pkt.get("anchors"):
                    lines.append(f"- **Line Anchors**: {', '.join(f'`{a}`' for a in pkt['anchors'])}")
                if pkt.get("skip"):
                    lines.append(f"- **DO NOT Re-Read**: {', '.join(f'`{s}`' for s in pkt['skip'])}")
    else:
        lines.append("- (No direct handoffs yet)")

    # Open delta messages addressed to this role
    open_msgs = [
        m
        for m in messages
        if m.get("status") == "open"
        and m.get("type") != "HANDOFF"
        and m.get("to") in (role, "all")
    ]
    lines.append("")
    lines.append("## Open Action Items / Delta Messages")
    if open_msgs:
        for m in open_msgs:
            refs = f" | Refs: {', '.join(f'`{r}`' for r in m.get('refs', []))}" if m.get("refs") else ""
            lines.append(f"- **{m['id']}** `[{m['type']}/{m['severity']}]` from `{m['from']}`: {m['summary']}{refs}")
    else:
        lines.append("- (No open bugs, blockers, or contract changes)")

    # Compact file registry filtered to contracts & role-relevant files
    prefixes = ROLE_CONTRACT_PREFIXES.get(role, ("contracts/",))
    lines.append("")
    lines.append("## Relevant File Registry (Zero-Reread Index)")
    matched_files = [
        (p, meta)
        for p, meta in state["files"].items()
        if meta.get("owner") == role or any(p.startswith(pref) for pref in prefixes)
    ]
    if matched_files:
        for p, meta in matched_files:
            exp = f" | Exports: `{', '.join(meta['exports'])}`" if meta.get("exports") else ""
            lines.append(f"- `{p}` (sha:`{meta['sha']}`, by `{meta['owner']}`): {meta['summary']}{exp}")
    else:
        lines.append("- (No registered files for this role yet)")

    # Matching local skills from discover_skills.py
    skills_path = bus_root(root) / SKILLS_FILE
    if skills_path.exists():
        skills_data = json.loads(skills_path.read_text(encoding="utf-8"))
        wanted_cats = set(ROLE_SKILL_CATEGORIES.get(role, []))
        matched_skills = [
            s
            for s in skills_data.get("skills", [])
            if wanted_cats.intersection(set(s.get("categories", [])))
        ]
        lines.append("")
        lines.append("## Recommended Local Skills to Activate")
        if matched_skills:
            for s in matched_skills[:10]:
                lines.append(f"- `{s['name']}` ({', '.join(s['categories'])}) — `{s['path']}`")
        else:
            lines.append("- (None discovered locally for this role; check `references/recommended-skills.md`)")

    print("\n".join(lines))


def cmd_status(args: argparse.Namespace) -> None:
    root = Path(args.dir).resolve()
    state = load_state(root)
    messages = load_messages(root)
    open_bugs = [m for m in messages if m.get("status") == "open" and m.get("type") == "QA_BUG"]
    open_blockers = [m for m in messages if m.get("status") == "open" and m.get("type") == "BLOCKER"]
    print(f"Project: {state['project']}")
    print(f"Phase:   {state['phase']}")
    print(f"Files:   {len(state['files'])} registered | Handoffs: {len(state['handoffs'])}")
    print(f"Open:    {len(open_bugs)} QA_BUG, {len(open_blockers)} BLOCKER")
    for bug in open_bugs + open_blockers:
        refs = ", ".join(bug.get("refs", []))
        print(f"  - {bug['id']} [{bug['type']}/{bug['severity']}] -> {bug['to']}: {bug['summary']} ({refs})")


def cmd_control(args):
    root = Path(args.dir).resolve()
    if args.command == "doctor":
        return controls.doctor(root, args.require)
    state = load_state(root)
    messages = load_messages(root)
    if args.command in ("resume", "progress"):
        return controls.report(root, state, messages)
    if args.command == "gate":
        if args.number == 4 and not (bus_root(root)/MESSAGES_FILE).is_file():
            raise SystemExit("Restore missing message log before QA approval")
        controls.approve(root, state, args, messages, utc_now())
    elif args.command == "task":
        if args.status == "done" and not (args.evidence or "").strip():
            raise SystemExit("Completion evidence required")
        tasks = state.setdefault("tasks", {})
        title = args.title or tasks.get(args.id, {}).get("title")
        if not title or not title.strip():
            raise SystemExit("Provide a title for a new task")
        tasks[args.id] = dict(title=title, status=args.status, evidence=args.evidence or "", at=utc_now())
    elif args.command == "qa-reset":
        if state.get("qa_rounds", 0) < 2 or not args.evidence.strip() or not args.by.strip():
            raise SystemExit("Escalate after two retries. Require new approval")
        state.setdefault("qa_escalations", []).append(dict(by=args.by, evidence=args.evidence, at=utc_now()))
        state["qa_rounds"] = 0
    save_state(root, state)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Zero-reread inter-agent state bus CLI")
    parser.add_argument("--dir", default=".", help="Project root directory (default: .)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Initialize .agent-bus/ and standard folders")
    p_init.add_argument("--project", required=True, help="Project name")
    p_init.add_argument("--force", action="store_true", help="Overwrite existing state")
    p_init.set_defaults(func=cmd_init)

    p_phase = sub.add_parser("phase", help="Update phase and/or append locked decisions")
    p_phase.add_argument("--set", help="New phase identifier")
    p_phase.add_argument("--decision", action="append", help="Locked decision (repeatable)")
    p_phase.set_defaults(func=cmd_phase)

    release = sub.add_parser("release", help="Record verified release evidence without deploying")
    release.add_argument("action", choices=["candidate", *TRANSITIONS])
    for key in ("sha", "target", "evidence"):
        release.add_argument("--" + key, required=True)
    release.set_defaults(func=cmd_release)

    p_reg = sub.add_parser("register", help="Register a file summary & exports in STATE.json")
    p_reg.add_argument("--path", required=True, help="Relative file path")
    p_reg.add_argument("--owner", required=True, help="Owning role ID")
    p_reg.add_argument("--summary", required=True, help="1-line summary")
    p_reg.add_argument("--exports", default="", help="Comma-separated key exports/routes/symbols")
    p_reg.set_defaults(func=cmd_register)

    p_ho = sub.add_parser("handoff", help="Create a compact handoff packet between roles")
    p_ho.add_argument("--from", dest="sender", required=True, help="Source role ID")
    p_ho.add_argument("--to", dest="recipient", required=True, help="Target role ID or 'all'")
    p_ho.add_argument("--summary", required=True, help="Compact handoff summary (<= 400 words)")
    p_ho.add_argument("--artifacts", default="", help="Comma-separated artifact paths to read")
    p_ho.add_argument("--anchors", default="", help="Comma-separated file:Lstart-Lend anchors")
    p_ho.add_argument("--skip", default="", help="Comma-separated files the next agent MUST NOT reread")
    p_ho.set_defaults(func=cmd_handoff)

    p_post = sub.add_parser("post", help="Post a surgical delta message")
    p_post.add_argument("--from", dest="sender", required=True)
    p_post.add_argument("--to", dest="recipient", required=True)
    p_post.add_argument(
        "--type",
        required=True,
        choices=["CONTRACT_CHANGE", "QA_BUG", "BLOCKER", "DECISION", "INFO"],
    )
    p_post.add_argument("--severity", default="INFO", choices=["P0", "P1", "P2", "INFO"])
    p_post.add_argument("--summary", required=True)
    p_post.add_argument("--refs", default="", help="Comma-separated file:Lstart-Lend anchors")
    p_post.set_defaults(func=cmd_post)

    p_res = sub.add_parser("resolve", help="Mark an open message/bug as resolved")
    p_res.add_argument("--id", required=True, help="Message ID (e.g., MSG-0003)")
    p_res.add_argument("--by", required=True, help="Role resolving the ticket")
    p_res.add_argument("--note", default="", help="Optional resolution note")
    p_res.set_defaults(func=cmd_resolve)

    p_brief = sub.add_parser("brief", help="Generate compact zero-reread context brief for a role")
    p_brief.add_argument("role", help="Role ID (e.g., architect, ui-designer, fe-engineer, be-engineer, qa-guardian)")
    p_brief.set_defaults(func=cmd_brief)

    p_status = sub.add_parser("status", help="Show studio progress & open defects")
    p_status.set_defaults(func=cmd_status)

    for name in ("gate", "qa-reset", "resume", "progress", "task", "doctor"):
        item = sub.add_parser(name)
        item.set_defaults(func=cmd_control)
        if name in ("gate", "qa-reset"):
            item.add_argument("--by", required=True)
            item.add_argument("--evidence", required=True)
        if name == "gate":
            item.add_argument("number", type=int, choices=range(1, 5))
            item.add_argument("--file", action="append", required=True)
            item.add_argument("--sha")
        if name == "task":
            item.add_argument("id")
            item.add_argument("status", choices=["todo", "doing", "blocked", "done"])
            item.add_argument("--title")
            item.add_argument("--evidence")
        if name == "doctor":
            item.add_argument("--require", action="append", default=[])
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    root = Path(args.dir).resolve()
    folder = bus_root(root)
    if args.command == "doctor":
        return args.func(args)
    if args.command == "init":
        folder.mkdir(parents=True, exist_ok=True)
    if not folder.is_dir():
        raise SystemExit("No local bus. Use init for a new writable project")
    with controls.exclusive(folder):
        if args.command == "init" and not args.force and (folder / STATE_FILE).exists():
            return controls.report(root, load_state(root), load_messages(root))
        args.func(args)


if __name__ == "__main__":
    main()
