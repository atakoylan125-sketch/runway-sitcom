"""Install this skill locally from a checkout or an extracted skill ZIP. No network calls."""

import argparse
import os
import shutil
import tempfile
from pathlib import Path
from uuid import uuid4

SOURCE = Path(__file__).resolve().parents[1]
NAME = "sitcom-studio"
# Recognize version 1 only when migrating an existing installation.
LEGACY_NAME = "runway-sitcom"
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


def destination(host):
    home = Path.home()
    shared = home / ".agents/skills"
    if host == "claude":
        folders = [home / ".claude/skills"]
    elif host == "codex":
        codex = Path(os.environ.get("CODEX_HOME") or home / ".codex") / "skills"
        folders = [shared, codex]
    elif host == "gemini":
        folders = [home / ".gemini/skills", shared]
    else:
        raise ValueError("Choose claude, codex or gemini.")
    existing = set()
    for folder in folders:
        for name in (NAME, LEGACY_NAME):
            path = folder / name
            if path.is_symlink():
                raise ValueError(f"Linked installation at {path}. Update through its original installer.")
            if path.exists():
                existing.add(path.resolve())
    if len(existing) > 1:
        raise ValueError("Found multiple installations. Keep one before updating.")
    current = next(iter(existing), None)
    directory = current.parent if current else folders[0]
    return directory / NAME, current


def location(host):
    return destination(host)[0]


def install(host, update=False):
    entries = list(files())
    dest, current = destination(host)
    if dest.resolve() == SOURCE:
        print(f"Already running from {dest}")
        return
    if current:
        manifest = current / "SKILL.md"
        if (
            manifest.is_symlink()
            or not manifest.is_file()
            or f"name: {current.name}" not in manifest.read_text(encoding="utf-8").splitlines()
        ):
            raise ValueError(f"Unrecognized directory {current}. No changes made.")
        if current == dest and all(
            (dest / rel).is_file() and (dest / rel).read_bytes() == src.read_bytes()
            for rel, src in entries
        ):
            print(f"Already current at {dest}")
            return
        if not update:
            raise ValueError("Existing installation. Use --update to back it up and migrate.")

    dest.parent.mkdir(parents=True, exist_ok=True)
    backup = None
    with tempfile.TemporaryDirectory(dir=dest.parent.parent) as staging:
        pending = Path(staging) / NAME
        for rel, src in entries:
            target = pending / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, target)
        if destination(host) != (dest, current):
            raise ValueError("Installation changed during setup. Stop and inspect it.")
        if current:
            backup = dest.parent.parent / "skill-backups" / f"{NAME}-{uuid4().hex[:10]}"
            backup.parent.mkdir(exist_ok=True)
            current.rename(backup)
        try:
            if dest.exists() or dest.is_symlink():
                raise FileExistsError(dest)
            pending.rename(dest)
        except OSError:
            if backup and not current.exists() and not current.is_symlink():
                backup.rename(current)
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
