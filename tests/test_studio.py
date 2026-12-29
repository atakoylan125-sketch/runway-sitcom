"""Regression tests. Entirely local, no credentials or installed CLI required."""

import io
import os
import sys
import unittest
import uuid
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/runway-sitcom/scripts"))

import runway_jobs as jobs
import studio
from judges import review
from scriptbook import ASSETS, compile_episode, designs, load, save


class Episode(unittest.TestCase):
    def setUp(self):
        self.s = load(ASSETS / "pilot/series.json")
        self.e = load(ASSETS / "pilot/01.json")
        self.beats = {b["id"]: b for s in self.e["shots"] for b in s["beats"]}

    def problems(self):
        plan = compile_episode(self.s, self.e)
        return [r["check"] for r in review(self.s, self.e, plan) if not r["ok"]]

    def test_missing_profile_message_keeps_private_data_out(self):
        with patch("runway_jobs.subprocess.run") as run:
            run.return_value.returncode = 1
            run.return_value.stderr = "No Runway API key found. Private account data"
            with self.assertRaisesRegex(ValueError, "auth login") as caught:
                jobs.cli(None, "generate", "text-to-image", "--dry-run")
            self.assertNotIn("Private account data", str(caught.exception))

    def test_pilot_passes(self):
        self.assertFalse(self.problems())
        self.assertEqual(list(designs(self.s)), ["set", "jo", "len"])

    def test_tailor_pilot(self):
        folder = ROOT / "examples/seam-allowance"
        self.s = load(folder / "series.json")
        self.e = load(folder / "episodes/01.json")
        self.assertFalse(self.problems())
        self.assertEqual(len(designs(self.s)), 4)

    def test_prop_gesture_is_readable(self):
        self.e["cues"][0]["reactions"][0]["mode"] = "other"
        self.beats["flinch"]["action"] = "lifts the hanger to eye level."
        self.assertFalse(self.problems())

    def test_new_cast_and_setting(self):
        self.s["comedy"] = "original"
        self.s["language"] = "Irish English"
        self.s["ratio"] = "720:1280"
        self.s["set"]["room"] = "A lost luggage counter."
        self.s["cast"][0]["name"] = "Renée"
        self.s["cast"].append(
            dict(id="guest", name="Caller", voice="Quiet", want="Knows", mark="Phone", offscreen=True)
        )
        p = compile_episode(self.s, self.e)
        self.assertIn("Renée says", p["prompt"])
        self.assertIn("Portrait 9:16", p["prompt"])
        self.assertIn("lost luggage", p["prompt"])
        self.assertNotIn("1990s American", p["prompt"])
        self.assertEqual(p["refs"], ["set", "jo", "len"])
        self.assertFalse(self.problems())

    def test_bad_speaker(self):
        self.beats["deny"]["actor"] = "len"
        self.assertIn("speaker and line lock", self.problems())

    def test_wrong_prop_order(self):
        self.e["story"]["props"][0]["steps"].reverse()
        self.assertIn("cream receiver", self.problems())

    def test_prop_reset(self):
        self.beats["tell"]["action"] += " and hangs up"
        self.assertIn("cream receiver after ear", self.problems())

    def test_private_aside(self):
        self.beats["tell"]["action"] = "now off the phone, whispers"
        self.assertIn("post-call aside at tell", self.problems())
        self.beats["open"]["action"] = "ends the call, then lowers the handset."
        self.assertNotIn("post-call aside at tell", self.problems())

    def test_turn_order(self):
        self.e["comedy"]["turn"] = "button"
        self.assertIn("comic construction", self.problems())

    def test_wrong_pace(self):
        self.e["shots"][1]["end"] = 5.5
        self.assertIn("timing 2", self.problems())

    def test_not_enough_visual_evidence(self):
        self.e["rules"][1]["all"] = ["three broad ink streaks", "right cuff"]
        self.e["direction"] += " three broad ink streaks on the right cuff"
        self.assertIn("Both faces at the reveal", self.problems())

    def test_quote_is_not_visual_proof(self):
        self.e["rules"][1]["all"] = ["sandwich"]
        self.assertIn("Both faces at the reveal", self.problems())

    def test_door_geometry(self):
        self.beats["base"]["action"] = "An arrival enters through a door."
        self.assertIn("door physics 1", self.problems())
        self.s["set"]["door"] = dict(
            geometry=["hinges on right", "handle on left"],
            steps=["grips", "swings inward", "both feet clear", "latch clicks", "releases"],
        )
        self.beats["base"]["action"] = (
            "A guest enters. Door hinges on right, handle on left. He grips it. "
            "The door swings inward, both feet clear, latch clicks, he releases."
        )
        self.assertNotIn("door physics 1", self.problems())

    def test_ambiguous_actor(self):
        self.beats["flinch"]["actor"] = "jo"
        self.assertTrue(any("timing" in x for x in self.problems()))

    def test_neutral_fear_not_accepted(self):
        self.beats["flinch"]["action"] = "is surprised and remains calm."
        self.assertTrue(any("evidence" in x for x in self.problems()))

    def test_ignore_computer_mouse(self):
        self.beats["base"]["action"] += " A computer mouse skitters across the desk."
        self.assertFalse(self.problems())

    def test_alarm_needs_every_witness(self):
        self.beats["ring"]["action"] = "A small mouse scurries across the floor."
        self.assertIn("hazard witnesses at ring", self.problems())
        self.assertIn("alarm at ring", self.problems())

    def test_alarm_needs_body_and_carry(self):
        self.beats["ring"]["action"] = "A rat darts under the door."
        cue = self.e["cues"][0]
        cue["reactions"][0].update(mode="alarm", hold="answer")
        cue["reactions"].append(
            dict(actor="jo", mode="alarm", at="lift", hold="ear", why="She fears a bite.")
        )
        self.assertTrue(any("carry" in x for x in self.problems()))
        self.beats["flinch"]["action"] = "jumps back, eyes widen."
        self.beats["answer"]["action"] = "trembles, breathless"
        self.beats["lift"]["action"] = (
            "recoils with a gasp, then grips the receiver with her left hand and lifts it from the cradle."
        )
        self.beats["ear"]["action"] = "trembles as she sets it against her left ear"
        self.assertFalse(self.problems())
        self.beats["flinch"]["action"] = "eyes widen."
        self.assertTrue(any("evidence" in x for x in self.problems()))

    def test_social_context(self):
        self.beats["ring"]["action"] = "A regular winks at the guest."
        self.assertIn("social at ring", self.problems())
        self.e["cues"][0]["reactions"][0]["mode"] = "bashful"
        self.beats["flinch"]["action"] = "fumbles with his tie and looks away."
        self.assertFalse(self.problems())

    def test_mask_needs_leak(self):
        self.e["cues"][1]["reactions"][0]["mask"] = True
        self.assertTrue(any("evidence" in x for x in self.problems()))
        self.beats["button"]["action"] += " His fingers tremble."
        self.assertFalse(self.problems())

    def test_wrong_time(self):
        self.e["shots"][2]["end"] = 1
        with self.assertRaises(ValueError):
            compile_episode(self.s, self.e)


class Budget(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(tmp.name)
        silent = redirect_stdout(io.StringIO())
        silent.__enter__()
        self.addCleanup(silent.__exit__, None, None, None)
        studio.init("show", True)
        os.chdir("show")
        self.s = load("series.json")
        self.calls = []
        self.balance = 500
        self.rate = 10
        self.timeout = False
        self.patches = []
        for name, mock in (
            ("runway_jobs.cli", self.cli),
            ("runway_jobs.shutil.which", lambda tool: tool),
            ("runway_jobs.inspect_media", lambda *args: (1280, 720)),
        ):
            p = patch(name, mock)
            p.start()
            self.addCleanup(p.stop)
        for key in ("set", "jo", "len"):
            Path(f"refs/{key}.png").write_bytes(b"\x89PNG\r\n\x1a\n" + key.encode())

    def cli(self, profile, *args, **kwargs):
        self.calls.append(args)
        if args[:2] == ("models", "refresh"):
            return {}
        if args[:2] == ("models", "describe"):
            unit = "credits_per_image" if args[2] == "gen4_image" else "credits_per_second"
            return [
                dict(
                    model=args[2],
                    state="available",
                    endpoint=args[4],
                    price=dict(unit=unit, rates=[dict(resolution="720p", credits=self.rate)]),
                )
            ]
        if args[0] == "auth":
            return dict(authenticated=True, creditBalance=self.balance)
        if "--dry-run" in args:
            files = [args[i + 1] for i, v in enumerate(args) if v == "--references"]
            body = dict(model=args[3], ratio=args[5], promptText=args[7])
            if files:
                body.update(duration=int(args[args.index("--duration")+1]), audio=True, references=[{"uri": f} for f in files])
            return dict(
                body=body,
                endpoint="/v1/" + args[1].replace("-", "_"),
                localUploads=[dict(file=f) for f in files],
            )
        if "--no-wait" in args:
            if self.timeout:
                raise ValueError("Uncertain response")
            return dict(id=str(uuid.uuid4()))
        if args[:2] == ("tasks", "wait"):
            Path(args[-1]).write_bytes(b"\xff\xd8\xfftest")
            return {}
        raise AssertionError(args)

    def batch(self):
        return studio.prepare(self.s, ["ep-01"], "demo")

    def submissions(self):
        return sum("--no-wait" in args for args in self.calls)

    def test_starter_is_separate_and_reusable(self):
        exterior = studio.prepare(self.s, ["ref-exterior-night"], "demo")
        self.assertEqual(exterior[0]["refs"], [])
        self.assertFalse(self.submissions())
        with self.assertRaises(ValueError):
            studio.prepare(self.s, ["opening-night"], "demo")
        image = Path("refs/exterior-night.png")
        image.write_bytes(b"\x89PNG\r\n\x1a\nfacade")
        batch = studio.prepare(self.s, ["opening-night"], "demo")
        self.assertEqual([Path(x).name for x in batch[0]["refs"]], [image.name])
        total, code = jobs.quote("demo", batch)
        self.assertEqual(total, 40)
        self.assertEqual(self.batch()[0]["duration"], 23)
        with self.assertRaises(ValueError):
            jobs.submit("demo", batch, 39, code)
        self.assertFalse(self.submissions())
        jobs.submit("demo", batch, total, code)
        self.assertTrue(Path("videos/opening-night.mp4").exists())
        with self.assertRaises(ValueError):
            jobs.quote("demo", batch)
        self.assertEqual(self.submissions(), 1)

    def test_design_from_scratch(self):
        studio.init("blank", False)
        os.chdir("blank")
        batch = studio.prepare(self.s, ["ref-set", "ref-jo", "ref-len"], "demo")
        total, code = jobs.quote("demo", batch)
        self.assertEqual(total, 30)
        jobs.submit("demo", batch, total, code)
        self.assertEqual(self.submissions(), 3)
        self.assertTrue(Path("refs/jo.jpg").exists())

    def test_reuse_images(self):
        batch = studio.prepare(self.s, ["ref-set"], "demo")
        with self.assertRaises(ValueError):
            jobs.quote("demo", batch)
        self.assertFalse(self.submissions())

    def test_invalid_reference_blocks(self):
        Path("refs/jo.png").write_bytes(b"not an image")
        with self.assertRaises(ValueError):
            self.batch()
        self.assertFalse(self.submissions())

    def test_repeated_image_blocks(self):
        Path("refs/jo.png").write_bytes(Path("refs/len.png").read_bytes())
        with self.assertRaises(ValueError):
            self.batch()
        self.assertFalse(self.submissions())

    def test_reference_change_during_batch(self):
        batch = self.batch()
        _, code = jobs.quote("demo", batch)
        Path("refs/set.png").write_bytes(b"\x89PNG\r\n\x1a\nnew image")
        with self.assertRaises(ValueError):
            jobs.submit("demo", batch, 230, code)
        self.assertFalse(self.submissions())

    def test_duplicate_ids_refused(self):
        self.s["cast"][0]["id"] = "set"
        with self.assertRaises(ValueError):
            self.batch()
        self.assertFalse(self.submissions())

    def test_bad_episode_blocks(self):
        e = load("episodes/01.json")
        e["cues"] = []
        save("episodes/01.json", e)
        with self.assertRaises(ValueError):
            self.batch()
        self.assertFalse(self.submissions())

    def test_approval_cap_balance_price(self):
        batch = self.batch()
        total, code = jobs.quote("demo", batch)
        self.assertEqual(total, 230)
        for cap, token in [(229, code), (300, "not-the-quote")]:
            with self.assertRaises(ValueError):
                jobs.submit("demo", batch, cap, token)
        self.balance = 229
        with self.assertRaises(ValueError):
            jobs.submit("demo", batch, 230, code)
        self.balance = 500
        self.rate = 11
        with self.assertRaises(ValueError):
            jobs.submit("demo", batch, 300, code)
        self.assertFalse(self.submissions())

    def test_changed_ref_blocks(self):
        _, code = jobs.quote("demo", self.batch())
        Path("refs/jo.png").write_bytes(b"\x89PNG\r\n\x1a\nchanged")
        with self.assertRaises(ValueError):
            jobs.submit("demo", self.batch(), 230, code)
        self.assertFalse(self.submissions())

    def test_no_duplicate_after_lost_reply(self):
        self.timeout = True
        batch = self.batch()
        _, code = jobs.quote("demo", batch)
        for i in range(2):
            with self.assertRaises(ValueError):
                jobs.submit("demo", batch, 230, code)
        with self.assertRaises(ValueError):
            jobs.resume("ep-01", "demo")
        self.assertEqual(self.submissions(), 1)

    def test_approved_and_resume_once(self):
        batch = self.batch()
        _, code = jobs.quote("demo", batch)
        jobs.submit("demo", batch, 230, code)
        jobs.resume("ep-01", "demo")
        with self.assertRaises(ValueError):
            jobs.submit("demo", batch, 230, code)
        self.assertEqual(self.submissions(), 1)
        self.assertTrue(Path("videos/ep-01.mp4").exists())
