"""Portable installation and archive tests. No user profiles or online tools."""

import io
import json
import os
import subprocess
import sys
import unittest
import zipfile
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "sitcom-studio"
sys.path.insert(0, str(SKILL / "scripts"))
sys.path.insert(0, str(ROOT / "tools"))

import install
import package_skill


class Distribution(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        for ctx in (
            patch.object(Path, "home", return_value=self.home),
            patch.dict(os.environ, {"CODEX_HOME": str(self.home / ".codex")}),
            redirect_stdout(io.StringIO()),
        ):
            ctx.__enter__()
            self.addCleanup(ctx.__exit__, None, None, None)

    def test_plugins_and_attribution(self):
        plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
        marketplace = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        self.assertEqual(plugin["name"], marketplace["plugins"][0]["name"])
        self.assertTrue((ROOT / plugin["icon"]).is_file())
        self.assertEqual(plugin["license"], "MIT")
        self.assertEqual((ROOT / "LICENSE").read_bytes(), (SKILL / "LICENSE").read_bytes())
        self.assertIn(plugin["author"]["name"], (ROOT / "LICENSE").read_text())

    def test_clean_destinations(self):
        for host, directory in (("claude", ".claude"), ("gemini", ".gemini"), ("codex", ".agents")):
            install.install(host)
            self.assertTrue((self.home / directory / "skills/sitcom-studio/SKILL.md").is_file())

    def test_shared_copy(self):
        install.install("codex")
        install.install("gemini")
        self.assertEqual(install.location("gemini"), install.location("codex"))
        self.assertFalse((self.home / ".gemini").exists())

    def test_update_preserves_old_install(self):
        dest = self.home / ".codex/skills/sitcom-studio"
        dest.mkdir(parents=True)
        old = dest / "SKILL.md"
        old.write_text("---\nname: sitcom-studio\n---\nOld custom copy\n")
        with self.assertRaises(ValueError):
            install.install("codex")
        self.assertTrue("Old custom copy" in old.read_text())
        install.install("codex", update=True)
        self.assertEqual(old.read_bytes(), (SKILL / "SKILL.md").read_bytes())
        backups = list((self.home / ".codex/skill-backups").glob("*/SKILL.md"))
        self.assertEqual(len(backups), 1)
        self.assertIn("Old custom copy", backups[0].read_text())

    def test_migrate_version_one_without_duplicate(self):
        for host, root in (("codex", ".codex"), ("claude", ".claude"), ("gemini", ".gemini")):
            old = self.home / root / "skills" / install.LEGACY_NAME
            old.mkdir(parents=True)
            original = f"---\nname: {install.LEGACY_NAME}\n---\nMy old version"
            (old / "SKILL.md").write_text(original)
            with self.assertRaises(ValueError):
                install.install(host)
            install.install(host, update=True)
            self.assertFalse(old.exists())
            self.assertTrue(install.location(host).samefile(old.parent / "sitcom-studio"))
            self.assertEqual((install.location(host) / "SKILL.md").read_bytes(),
                             (SKILL / "SKILL.md").read_bytes())
            saved = list((self.home / root / "skill-backups").glob("*/SKILL.md"))
            self.assertEqual([p.read_text() for p in saved], [original])
            install.install(host)

    def test_collision_does_not_replace_either_copy(self):
        for name in [install.NAME, install.LEGACY_NAME]:
            (self.home / ".claude/skills" / name).mkdir(parents=True)
        with self.assertRaises(ValueError):
            install.install("claude", update=True)
        self.assertEqual(len(list((self.home / ".claude/skills").iterdir())), 2)

    def test_reject_unrelated_folder(self):
        dest = install.location("claude")
        dest.mkdir(parents=True)
        (dest / "other").touch()
        with self.assertRaises(ValueError):
            install.install("claude", update=True)
        self.assertTrue((dest / "other").exists())

    def test_archive_reproducible_and_safe(self):
        a, b = self.home / "a.zip", self.home / "b.zip"
        package_skill.build(a)
        package_skill.build(b)
        self.assertEqual(a.read_bytes(), b.read_bytes())
        with zipfile.ZipFile(a) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(set(z.namelist()), {"sitcom-studio/" + f for f in install.FILES})
            self.assertFalse(any(n.endswith((".gif", ".mp4", ".env", ".pyc")) for n in z.namelist()))
            z.extractall(self.home)
        studio = self.home / "sitcom-studio/scripts/studio.py"
        show = self.home / "new show"
        for cwd, args in (
            (self.home, ["init", str(show), "--demo"]),
            (show, ["design"]),
            (show, ["check", "01"]),
        ):
            subprocess.run(
                [sys.executable, "-B", str(studio), *args], cwd=cwd, check=True, capture_output=True
            )
        self.assertTrue(json.loads((show / "reports/ep-01.json").read_text())["passed"])
        self.assertEqual(list((show / "jobs").iterdir()), [])
