"""Install this skill locally from a checkout or an extracted skill ZIP. No network calls."""

import argparse
import os
import shutil
import tempfile
from pathlib import Path
from uuid import uuid4

SOURCE = Path(__file__).resolve().parents[1]
NAME = "runway-sitcom"
# Use the same explicit list for the hosted-chat ZIP and local installations.
FILES = (
    "SKILL.md",
    "LICENSE",
    "agents/openai.yaml",
    "assets/icon.png",
    "assets/performance.json",
    "assets/pilot/series.json",
    "assets/pilot/01.json",
    "references/development.md",
    "references/format.md",
    "references/judges.md",
    "references/runway.md",
    "references/us90s.md",
    "references/starter.md",
    "scripts/install.py",
    "scripts/judges.py",
    "scripts/runway_jobs.py",
    "scripts/scriptbook.py",
    "scripts/studio.py",
    "scripts/starter.py",
)


def files():
    for rel in FILES:
        src = SOURCE / rel
        if not src.is_file() or src.resolve() != src:
            raise ValueError(f"Missing or linked package file {rel}. Extract the full ZIP first.")
        yield rel, src


def location(host):
    home = Path.home()
    shared = home / ".agents/skills" / NAME
    if host == "claude":
        return home / ".claude/skills" / NAME
    if host == "codex":
        previous = Path(os.environ.get("CODEX_HOME") or home / ".codex") / "skills" / NAME
        if previous.exists() and shared.exists() and previous.resolve() != shared.resolve():
            raise ValueError("Found two Codex installations. Keep only one before updating.")
        return previous if previous.exists() else shared
    if host == "gemini":
        return shared if shared.exists() else home / ".gemini/skills" / NAME
    raise ValueError("Choose claude, codex or gemini.")


def install(host, update=False):
    entries = list(files())
    dest = location(host)
    if dest.is_symlink():
        raise ValueError(f"Linked installation at {dest}. Update through its original installer.")
    if dest.resolve() == SOURCE:
        print(f"Already running from {dest}")
        return
    if dest.exists():
        manifest = dest / "SKILL.md"
        if (
            not manifest.is_file()
            or f"name: {NAME}" not in manifest.read_text(encoding="utf-8").splitlines()
        ):
            raise ValueError(f"Unrecognized directory {dest}. No changes made.")
        if all(
            (dest / rel).is_file() and (dest / rel).read_bytes() == src.read_bytes()
            for rel, src in entries
        ):
            print(f"Already current at {dest}")
            return
        if not update:
            raise ValueError(f"Existing version at {dest}. Use --update to back it up and replace it.")

    dest.parent.mkdir(parents=True, exist_ok=True)
    backup = None
    with tempfile.TemporaryDirectory(dir=dest.parent.parent) as staging:
        pending = Path(staging) / NAME
        for rel, src in entries:
            target = pending / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, target)
        if dest.exists():
            if not update:
                raise ValueError("Installation appeared during setup. Stop and inspect it.")
            backup = dest.parent.parent / "skill-backups" / f"{NAME}-{uuid4().hex[:10]}"
            backup.parent.mkdir(exist_ok=True)
            dest.rename(backup)
        try:
            pending.rename(dest)
        except OSError:
            if backup and not dest.exists():
                backup.rename(dest)
            raise
    if backup:
        print(f"Previous copy saved at {backup}")
    print(f"Installed at {dest}")
    print("Open a fresh session. No account access or generations were requested.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", choices=("claude", "codex", "gemini"))
    parser.add_argument("--update", action="store_true", help="Back up an existing copy before updating")
    args = parser.parse_args()
    try:
        install(args.host, args.update)
    except (ValueError, OSError) as err:
        parser.exit(1, str(err) + "\n")
