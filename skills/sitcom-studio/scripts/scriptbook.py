"""Shared project format. All paths are relative to a user's separate show folder."""

import json
import math
import re
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def slug(value):
    require(
        isinstance(value, str) and re.fullmatch("[a-z0-9][a-z0-9_-]{0,62}", value),
        f"Use lowercase letters, digits, _ or - for IDs. Got {value!r}",
    )
    return value


def present(obj, *keys):
    for key in keys:
        s = obj.get(key)
        require(
            isinstance(s, str) and s.strip() and '"' not in s and "\n" not in s,
            f"Fill {key} with one line, without double quotes.",
        )


def units(s):
    return len(s.encode("utf-16-le")) // 2


def cast(show):
    present(show, "title", "premise", "language", "look", "sound")
    require(show["ratio"] in ("1280:720", "720:1280"), "Choose 1280:720 or 720:1280.")
    present(show["set"], "room", "axis")
    anchors = show["set"]["anchors"]
    require(
        isinstance(anchors, list)
        and len(anchors) >= 2
        and all(isinstance(a, str) and a.strip() for a in anchors),
        "Supply at least two fixed set landmarks.",
    )
    people = {}
    for role in show["cast"]:
        key = slug(role["id"])
        require(len(key) <= 59, "Use IDs of at most 59 characters.")
        require(key != "set" and key not in people, f"Duplicate or reserved ID {key}")
        present(role, "name", "voice", "want", "mark")
        if not role.get("offscreen"):
            present(role, "look")
        people[key] = role
    require(
        people and len({r["name"].casefold() for r in people.values()}) == len(people),
        "Use distinct names for the cast.",
    )
    return people


def designs(show):
    people = cast(show)
    room = show["set"]
    result = {
        "set": " ".join(
            [
                "Empty recurring sitcom set. One clear wide master, no people, no split panels or labels.",
                room["room"],
                ". ".join(room["anchors"]) + ".",
                room["axis"],
                show["look"],
                "Keep the floor and access paths visible. Plausible scale, practical lighting, lived-in wear.",
            ]
        )
    }
    for key, role in people.items():
        if role.get("offscreen"):
            continue
        result[key] = " ".join(
            [
                "One original character. A consistent casting sheet on a plain neutral backdrop.",
                role["look"],
                show["look"],
                "Three views of the same individual, full front, full rear, large three-quarter face.",
                "Identical proportions and wardrobe in every view. Relaxed posture, clear silhouette, visible contact shadows. No text.",
            ]
        )
    return result


def compile_episode(show, episode):
    people = cast(show)
    present(episode, "title", "logline", "priority", "direction")
    perf = episode.get("performance", {})
    require(set(perf) <= set(people), "Unknown actor in performance override.")
    for k in perf:
        present(perf, k)
    room = show["set"]
    cast_lines = []
    refs = ["set"]
    for key, role in people.items():
        if role.get("offscreen"):
            label = "Offscreen voice only, never visible"
        else:
            refs.append(key)
            label = f"Image {len(refs)} shows one {role['name']}. {role['look']}"
        cast_lines.append(
            f"{label} {role['name']} — {role['mark']} {role['voice']} {perf.get(key, role['want'])}"
        )
    grid, beats, spoken = [], {}, []
    start = 0
    require(episode["shots"], "Write a timed scene.")
    for n, shot in enumerate(episode["shots"], 1):
        present(shot, "camera")
        end = shot["end"]
        require(
            type(end) in (int, float) and math.isfinite(end) and start < end <= 45,
            f"Shot {n} needs an increasing cumulative end time, at most 45 seconds.",
        )
        require(shot["beats"], f"Empty shot {n}")
        pieces, actions, words = [], [], 0
        for beat in shot["beats"]:
            bid = slug(beat["id"])
            require(bid not in beats, f"Duplicate beat {bid}.")
            present(beat, "action")
            actor = beat.get("actor")
            require(actor is None or actor in people, f"Unknown role at {bid}")
            action = (people[actor]["name"] + " " if actor else "") + beat["action"]
            actions.append(action)
            line = ""
            if "line" in beat:
                present(beat, "line")
                require(actor, f"Missing speaker at {bid}")
                line = beat["line"]
                spoken.append([actor, line])
                words += len(
                    re.findall(r"[\u3040-\u30ff\u3400-\u9fff]|[^\s\u3040-\u30ff\u3400-\u9fff]+", line)
                )
            text = action
            if line:
                text = action.rstrip(" .,") + f'. {people[actor]["name"]} says, "{line}"'
            pieces.append(text)
            beats[bid] = dict(order=len(beats), shot=n, actor=actor, action=beat["action"], text=text)
        grid.append(
            dict(
                n=n,
                seconds=end - start,
                words=words,
                camera=shot["camera"],
                actions=" ".join(actions),
                text=f"{start:g}–{end:g} s   {shot['camera']} " + " ".join(pieces),
            )
        )
        start = end
    require(start >= 2 and int(start) == start, "Finish on a whole second, 2–45.")
    ratio = "Landscape 16:9" if show["ratio"] == "1280:720" else "Portrait 9:16"
    headers = [
        f"A complete {int(start)}-second sitcom scene. {ratio}. Spoken language — {show['language']}.",
        episode["priority"],
        "SERIES\n"
        + show["premise"]
        + " Enter late. Let the audience discover the joke through behavior.",
        "LOCKED SET AND SCREEN DIRECTION\nImage 1 is the exact master. "
        + room["room"]
        + " "
        + ". ".join(room["anchors"])
        + ". "
        + room["axis"]
        + " Preserve furniture, distances and screen direction across cuts.",
        "CAST AND PERFORMANCE\n"
        + "\n".join(cast_lines)
        + "\nKeep proportions, wardrobe and voices stable. Show each individual once. Keep reference sheets off camera.",
        "LOOK AND SOUND\n"
        + show["look"]
        + " "
        + show["sound"]
        + " Straight cuts, believable weight and contact. Only the speaker articulates. Speak each quoted line once, in order. "
        "Keep directions silent. Leave air for reactions. No captions, graphics, credits or narration.",
        "EPISODE DIRECTION\n" + episode["direction"],
        "CAMERA, ACTION AND EXACT DIALOGUE",
    ]
    if show.get("comedy") == "us90s":
        headers.insert(
            2,
            "Play the rhythms of a 1990s American multi-camera sitcom. "
            "Let the straight line sound utterly sincere. Keep the reversal brisk, "
            "then leave room for the listener's final look. No ad-libs.",
        )
    prompt = "\n\n".join(headers + [s["text"] for s in grid])
    return dict(prompt=prompt, duration=int(start), refs=refs, shots=grid, beats=beats, dialogue=spoken)
