"""Install a portable project skill without touching global profiles."""
import argparse
from pathlib import Path
import shutil
import tempfile
import time


def install(project, upgrade=False):
    source = Path(__file__).resolve().parents[1]
    project = project.resolve(strict=True)
    parent = project / ".agents" / "skills"
    target = parent / "app-studio-orchestrator"
    if project == source or source in project.parents:
        raise SystemExit("Choose an application directory outside the skill")
    if any(p.is_symlink() for p in (parent.parent, parent, target)):
        raise SystemExit("Refusing to replace symlinks")
    if target == source:
        return "Already installed"
    if target in source.parents or target.is_file():
        raise SystemExit("Invalid target")
    parent.mkdir(parents=True, exist_ok=True)
    if any(p.is_symlink() for p in source.rglob("*")):
        raise SystemExit("Review source symlinks before installing")
    backup = None
    with tempfile.TemporaryDirectory(dir=parent) as tmp:
        staged = Path(tmp) / "new"
        shutil.copytree(source, staged, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".env*", ".git", ".agent-bus"))
        if target.exists():
            def snapshot(base):
                if any(p.is_symlink() for p in base.rglob("*")):
                    raise SystemExit("Review target symlinks before upgrading")
                return {p.relative_to(base): p.read_bytes() for p in base.rglob("*")
                        if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"}
            if snapshot(staged) == snapshot(target):
                return "Already installed"
            if not upgrade:
                raise SystemExit("Existing skill differs. Review before using --upgrade")
            backup = project / (".studio-backup-" + str(time.time_ns()))
            target.rename(backup)
        try:
            staged.rename(target)
        except OSError:
            if backup:
                backup.rename(target)
            raise
    return f"Installed {target}" + (f" (backup {backup})" if backup else "")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--upgrade", action="store_true")
    args = parser.parse_args()
    print(install(args.project, args.upgrade))
