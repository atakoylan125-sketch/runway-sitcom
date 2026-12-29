"""Test local openings with synthetic footage and a short nonmusical test tone."""

import array
import io
import os
import shutil
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/sitcom-studio/scripts"))
import starter
import studio
from scriptbook import load


def ff(*args):
    return subprocess.check_output(["ffmpeg", "-nostdin", "-v", "error", *args], timeout=40)


class Starter(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(folder.name)
        log = redirect_stdout(io.StringIO())
        log.__enter__()
        self.addCleanup(log.__exit__, None, None, None)
        studio.init("series", True)
        os.chdir("series")
        self.show = load("series.json")
        self.cfg = self.show["starter"]
        self.ep = load("episodes/01.json")

    def test_cold_open_and_invalid_choices(self):
        self.assertIsNone(starter.episode_plan(self.show, {}))
        self.assertIsNone(starter.episode_plan(self.show, {"starter": False}))
        for bad in ("../night", "morning", True):
            with self.assertRaises(ValueError):
                starter.episode_plan(self.show, {"starter": bad})
        self.cfg["duration"] = 6
        with self.assertRaises(ValueError):
            starter.plan(self.show, "night")

    def test_light_changes_without_rewriting_the_building(self):
        self.cfg["light"]["day"] = "Daylight."
        day = starter.plan(self.show, "day")
        night = starter.episode_plan(self.show, self.ep)
        for shot in [day, night]:
            self.assertIn(self.cfg["exterior"], shot["prompt"])
            self.assertIn(self.cfg["match"], shot["still"])
        self.assertNotEqual(day["refs"], night["refs"])
        self.assertNotIn("Daylight.", night["prompt"])
        self.assertEqual(list(Path("jobs").iterdir()), [])


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Needs FFmpeg")
class LocalCut(unittest.TestCase):
    setUp = Starter.setUp

    def test_still_with_title(self):
        self.show["ratio"] = "720:1280"
        self.cfg.update(duration=3, sound="silent")
        for color, name in [("blue", "exterior-night"), ("red@0.3", "starter-title")]:
            ff("-f", "lavfi", "-i", f"color=c={color}:s=720x1280,format=rgba",
               "-frames:v", "1", f"refs/{name}.png")
        starter.run(self.show, "01", True, False)
        p = Path("videos/starter-night.mp4")
        media = starter.inspect(p)
        self.assertEqual(int(media["video"]["nb_frames"]), 72)
        self.assertEqual(media["video"]["width"], 720)
        with self.assertRaises(ValueError):
            starter.run(self.show, "01", True, False)

    def test_cue_cut_and_clean_audio(self):
        self.cfg.update(duration=3, sound="cue")
        ff("-f", "lavfi", "-i", "color=c=blue:s=1280x720:r=24:d=3",
           "-c:v", "libx264", "videos/opening-night.mp4")
        ff("-f", "lavfi", "-i", "color=c=white:s=1280x720:r=24:d=1",
           "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo:d=1",
           "-c:v", "libx264", "-c:a", "aac", "videos/ep-01.mp4")
        with self.assertRaises(ValueError):
            starter.run(self.show, "01", False, True)
        ff("-f", "lavfi", "-i", "sine=f=200:r=48000:d=3", "refs/starter.wav")
        with self.assertRaises(ValueError):
            starter.run(self.show, "01", False, True, True)
        ff("-f", "lavfi", "-i", "sine=f=550:r=48000:d=1", "videos/ep-01-dialogue.wav")
        starter.run(self.show, "01", False, True, True)
        p = Path("videos/ep-01-with-starter.mp4")
        self.assertEqual(int(starter.inspect(p)["video"]["nb_frames"]), 96)
        data = array.array("h", ff("-i", str(p), "-ar", "48000", "-ac", "1", "-f", "s16le", "-"))
        self.assertGreater(max(data[1000:3000]), 500)
        self.assertLess(max(map(abs, data[141000:143500])), 50)
        self.assertGreater(max(data[144000:144500]), 500)
        self.assertTrue(Path("videos/ep-01.mp4").exists())
        self.assertEqual(list(Path("jobs").iterdir()), [])
