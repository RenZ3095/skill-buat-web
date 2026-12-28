"""Local workflow checks. Evidence is recorded by the operator, never self-approved."""
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path


@contextmanager
def exclusive(folder):
    # Advisory OS lock is released even when a CLI process dies.
    with (folder / ".studio.lock").open("a+b") as lock:
        if os.name == "nt":
            import msvcrt
            if not lock.tell():
                lock.write(b"0")
                lock.flush()
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def atomic(path, text):
    fd, name = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def phase_id(label):
    match = re.fullmatch(r"phase-([0-8])(?:-[\w-]+)?", label)
    if not match:
        raise SystemExit("Use phase-N-name (0–8)")
    return int(match[1])


def blocking(messages):
    return [m["id"] for m in messages if m.get("status") != "resolved"
            and m.get("type") in ("QA_BUG", "BLOCKER")
            and m.get("severity") in ("P0", "P1")]


def check_qa(messages):
    ids = blocking(messages)
    if ids:
        raise SystemExit("Open P0/P1: " + ", ".join(ids))


def digest(root, name):
    path = (root / name).resolve()
    if not path.is_relative_to(root) or not path.is_file() or not path.read_bytes().strip():
        raise SystemExit(f"Missing, empty or external evidence: {name}")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(root, state, count, sha=None):
    for i in range(1, count + 1):
        record = state.get("gates", {}).get(str(i))
        if not record or not record.get("files"):
            raise SystemExit(f"Gate {i} required")
        for name, fingerprint in record["files"].items():
            if digest(root, name) != fingerprint:
                raise SystemExit(f"Gate {i} stale: {name}")
        if i == 4 and record.get("sha") != sha:
            raise SystemExit("Gate 4 SHA mismatch")


def approve(root, state, args, messages, timestamp):
    i = args.number
    if phase_id(state["phase"]) != (5 if i == 4 else i):
        raise SystemExit("Record approval at phase 1, 2, 3 or 5 respectively")
    check(root, state, i-1)
    if not args.by.strip() or not args.evidence.strip():
        raise SystemExit("Approver and approval reference required")
    if i == 4:
        check_qa(messages)
        if not re.fullmatch("[a-f0-9]{40}", args.sha or ""):
            raise SystemExit("Gate 4 requires a full commit SHA")
    files = {name: digest(root, name) for name in args.file}
    if i == 4 and "docs/QA_REPORT.md" not in files:
        raise SystemExit("Include --file docs/QA_REPORT.md")
    gates = state.setdefault("gates", {})
    for n in range(i, 5):
        gates.pop(str(n), None)
    gates[str(i)] = dict(at=timestamp, by=args.by, evidence=args.evidence,
                         files=files, sha=args.sha)
    print(f"Recorded Gate {i}")


def advance(root, state, label):
    old, new = phase_id(state["phase"]), phase_id(label)
    if new > 5 or new > old + 1:
        raise SystemExit("Advance one phase at a time. Use release after QA")
    if new >= old:
        check(root, state, min(3, max(0, new-1)))
    if old == 5 and new < old:
        if state.get("qa_rounds", 0) >= 2:
            raise SystemExit("QA retry limit reached: escalate to user")
        state["qa_rounds"] = state.get("qa_rounds", 0) + 1
    if new < old:
        for n in range(max(1, new), 5):
            state.get("gates", {}).pop(str(n), None)
    state["phase"] = label


def report(root, state, messages):
    print(state["project"], state["phase"], "QA retries", state.get("qa_rounds", 0), "/ 2")
    for i in range(1, 5):
        try:
            check(root, state, i, state.get("gates", {}).get("4", {}).get("sha"))
            print("Gate", i, "recorded")
        except SystemExit as exc:
            print("Next check:", exc)
            break
    print("Release:", state.get("release", {}).get("status", "none"))
    print("Blockers:", blocking(messages))
    for handoff in state.get("handoffs", [])[-1:]:
        print("Resume:", handoff["to"], handoff["file"])
    tasks = state.get("tasks", {})
    done = sum(t["status"] == "done" for t in tasks.values())
    print(f"Tasks: {done}/{len(tasks)}", f"{done/len(tasks):.0%}" if tasks else "untracked")
    for key, task in tasks.items():
        print(key, task["status"], task["title"], task.get("evidence", ""))


def doctor(root, extra):
    required = {"git", *extra}
    if (root/"package.json").exists():
        required.add("node")
        manifest = json.loads((root/"package.json").read_text(encoding="utf-8"))
        manager = manifest.get("packageManager", "").split("@")[0]
        if manager:
            required.add(manager)
        else:
            required.update(tool for lock, tool in [("pnpm-lock.yaml","pnpm"), ("yarn.lock","yarn"),
                            ("package-lock.json","npm"), ("bun.lock","bun")] if (root/lock).exists())
    print("Python", sys.version.split()[0])
    missing = sys.version_info < (3, 10)
    for tool in sorted(required | {"agy", "antigravity", "codex", "hermes"}):
        path = shutil.which(tool)
        print(tool, path or ("MISSING" if tool in required else "optional, not found"))
        missing |= tool in required and not path
    if missing:
        raise SystemExit("Missing required dependencies")
