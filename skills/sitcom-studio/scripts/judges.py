"""Offline checks over the exact staging, speaker track and shot order sent to the CLI."""

import re

from scriptbook import ASSETS, cast, load, require, units

SIGNS = load(ASSETS / "performance.json")
SIGNALS = {
    "alarm": r"(?:mouse|rat|snake|spider|cockroach)\b.{0,28}\b(?:darts|scurries|lunges|skitters|squeaks|crawls)|(?:sees|spots|notices) (?:the |a )?(?:tiny |live )?(?:mouse|rat)\b|(?:fire|smoke|burglar) alarm (?:sounds|blar\w*|goes off|rings)|gunshot rings out",
    "surprise": r"balloon (?:pops|bursts)|lights (?:suddenly )?go out|loud (?:bang|crash)|thunderclap|glass shatters",
    "social": r"\b(?:flirts? with|winks? at|spots? (?:his |her |their )?crush|asks? .{1,22} out on a date)\b",
    "caught": r"caught (?:in the act|red[- ]handed)|gives? (?:himself|herself|themselves) away|lets? .{1,18} slip",
    "suspicion": r"(?:notices|spots|discovers) (?:a |the )?(?:lipstick (?:mark|stain)|suspicious note|love letter)",
    "joy": r"wins (?:the |a )?(?:prize|lottery|trophy|contest)|gets the promotion",
    "hurt": r"loses (?:the |his |her |their )?(?:job|contest|match)|(?:date|crush) (?:rejects|dumps)",
    "anger": r"is (?:insulted|publicly humiliated)",
    "care": r"(?:starts|begins) (?:crying|to cry)|bursts into tears",
    "reflex": r"\bps[- ]ps[- ]ps\b",
}
NEUTRAL = r"\b(?:calmly|unfazed|does nothing|(?:stays?|remains?|sits?) (?:completely )?(?:calm|relaxed|motionless|unmoved|unbothered)|no reaction|without reacting|as if nothing happened)\b"
LEAK = r"trembl\w*|shak\w*|quiver\w*|tail (?:lashes|twitches)|voice (?:cracks|breaks)|knuckles (?:whiten|turn white)|breath catches|flinches|sweat\w*|pupils (?:dilate|widen)"
NEG = r"\b(?:not|never|cannot|can't|doesn't|without|won't|no)\s+(?:actually )?(?:\w+ ){0,1}$"


def hit(pattern, text):
    return re.search(pattern, text, re.IGNORECASE | re.DOTALL)


def positive(pattern, text):
    return next(
        (m for m in re.finditer(pattern, text, re.IGNORECASE) if not hit(NEG, text[: m.start()])), None
    )


def ordered(patterns, text):
    for pattern in patterns:
        m = positive(pattern, text)
        if not m:
            return False
        text = text[m.end() :]
    return True


def review(show, episode, plan):
    shots, beats, prompt = plan["shots"], plan["beats"], plan["prompt"]
    people = cast(show)
    rows = []

    def test(group, key, ok, fix, proof=""):
        rows.append(dict(judge=group, check=key, ok=bool(ok), note=proof if ok else fix))

    def chain(key, ids, least):
        ok = len(ids) >= least and all(x in beats for x in ids)
        ok = ok and all(beats[a]["order"] < beats[b]["order"] for a, b in zip(ids, ids[1:]))
        test(
            "story",
            key,
            ok,
            "Restore distinct beats in this order → " + " → ".join(ids),
            " → ".join(f"{x} (shot {beats[x]['shot']})" for x in ids if x in beats),
        )

    test(
        "prompt",
        "full shot text",
        units(prompt) <= 25000
        and all(s["text"] in prompt for s in shots)
        and episode["direction"] in prompt
        and all(f"Image {i} " in prompt for i in range(1, 1 + len(plan["refs"]))),
        "Restore the set, cast, direction and exact shots within 25,000 UTF-16 units.",
    )
    for s in shots:
        test(
            "prompt",
            f"timing {s['n']}",
            s["seconds"] >= 0.7 and s["words"] <= 3.55 * s["seconds"],
            "Give the cut and dialogue room. Shorten the line or lengthen the shot.",
            f"{s['words']} speech units in {s['seconds']:g}s",
        )
    test(
        "prompt",
        "speaker and line lock",
        episode.get("dialogue") == plan["dialogue"]
        and re.findall(r'"([^"]+)"', prompt) == [x[1] for x in plan["dialogue"]],
        "Recover the approved speaker order and verbatim dialogue. Remove stray quotes.",
    )
    for pattern in show.get("forbid", []):
        test(
            "prompt",
            f"series conflict / {pattern}",
            not hit(pattern, prompt),
            "Remove the conflicting direction or correct the set bible.",
        )
    # Select the evidence at shot level so a prop in the bible cannot satisfy an insert.
    stage = [dict(s, text=s["camera"] + " " + s["actions"]) for s in shots]
    blocks = {
        "all": [dict(text=prompt, seconds=plan["duration"])],
        "direction": [dict(text=episode["direction"], seconds=plan["duration"])],
        "shots": [dict(text="\n".join(s["text"] for s in stage), seconds=plan["duration"])],
        "first": stage[:1],
        "last": stage[-1:],
        "some": stage,
        "each": stage,
    }
    rules = show.get("rules", []) + episode.get("rules", [])
    test(
        "prompt",
        "visible joke evidence",
        any(
            r["scope"] in ("some", "each", "first", "last") and (r.get("all") or r.get("ordered"))
            for r in rules
        ),
        "Lock the visual gag or reaction with a positive shot-level rule.",
    )
    for rule in rules:
        scope = rule["scope"]
        chosen = [s for s in blocks[scope] if hit(rule.get("select", ""), s["text"])]

        def meets(s, rule=rule):
            text = s["text"]
            return (
                s["seconds"] >= rule.get("minSeconds", 0)
                and all(positive(p, text) for p in rule.get("all", []))
                and not any(hit(p, text) for p in rule.get("none", []))
                and ordered(rule.get("ordered", []), text)
            )

        ok = chosen and (any if scope == "some" else all)(meets(s) for s in chosen)
        test("prompt", rule["name"], ok, rule["fix"], scope)

    story = episode["story"]
    chain(
        "setup → trigger → reaction → payoff",
        [story[k] for k in ("setup", "trigger", "reaction", "payoff")],
        4,
    )
    props = story["props"]
    for prop in props:
        chain(prop["name"], prop["steps"], 4)
        for start, pattern in prop.get("forbidAfter", []):
            later = " ".join(b["action"] for b in beats.values() if b["order"] > beats[start]["order"])
            test(
                "story",
                f"{prop['name']} after {start}",
                not hit(pattern, later),
                "Keep the settled state until another physical action changes it.",
            )
    # A private aside after a call must follow a physical disconnection on this end.
    phone_up = False
    ended = lowered = False
    for bid, b in beats.items():
        t = b["action"]
        if positive(r"(?:phone|receiver|handset).{0,55}(?:at|to|against|on) .{0,20}ear", t):
            phone_up, ended, lowered = True, False, False
        if not phone_up:
            continue
        if positive(
            r"hangs? up|ends? the call|(?:press|tap)\w* .{0,18}(?:end|hang.up)|back (?:in|on) (?:its |the )?cradle",
            t,
        ):
            ended = True
        if positive(
            r"(?:lowers?|puts? down|sets? down|pulls? away) .{0,18}(?:phone|handset|receiver)|(?:phone|receiver|handset) (?:away from|leaves) .{0,20}ear|back (?:in|on) (?:its |the )?cradle",
            t,
        ):
            lowered = True
        if hit(
            r"(?:after (?:the (?:call|hang.up)|hanging up)|post.call|now (?:alone|off the phone))", t
        ):
            test(
                "story",
                f"post-call aside at {bid}",
                ended and lowered,
                "Show the local hang-up and lower the handset before the private line.",
            )
    for flow in story.get("flows", []):
        chain(flow["name"], flow["steps"], 2)
        for guard in flow.get("forbid", []):
            a = beats[guard["after"]]["order"] if "after" in guard else -1
            b = beats[guard["before"]]["order"] if "before" in guard else len(beats)
            test(
                "story",
                flow["name"] + " boundaries",
                a < b
                and not any(
                    a < v["order"] < b and hit(guard["pattern"], v["action"]) for v in beats.values()
                ),
                guard["fix"],
            )
    for s in shots:
        t = s["actions"]
        if hit(r"\bdoor(?:way)?\b", t) and hit(
            r"\b(?:enters|crosses|walks in|steps through|swings|pulls shut)\b", t
        ):
            door = show["set"].get("door")
            ok = (
                door
                and s["seconds"] >= 3
                and all(positive(p, t) for p in door["geometry"])
                and ordered(door["steps"], t)
            )
            test(
                "prompt",
                f"door physics {s['n']}",
                ok
                and door["geometry"]
                and len(door["steps"]) >= 3
                and not any(hit(p, t) for p in door.get("forbid", [])),
                "Match door type, handle, clearance, grip, threshold, travel and release in this shot.",
            )
    if show.get("comedy") == "us90s":
        c = episode.get("comedy", {})
        chain("comic construction", [c.get(k, "") for k in ("plant", "turn", "button")], 3)
        test(
            "story",
            "character-driven button",
            c.get("plant") == story["setup"]
            and c.get("button") in beats
            and story["payoff"] in beats
            and c.get("turn") in beats
            and beats[c["turn"]]["order"] <= beats[story["payoff"]]["order"]
            and beats[c["button"]]["shot"] == len(shots)
            and beats[c["button"]]["order"] >= beats[story["payoff"]]["order"]
            and all(len(c.get(k, "").strip()) >= 12 for k in ("device", "echo")),
            "Plant the promise, turn it through a choice, then land a payoff or silent tag that reuses it.",
        )

    cues = episode["cues"]
    events = {c["event"]: c for c in cues}
    test(
        "acting",
        "trigger coverage",
        len(events) == len(cues)
        and story["trigger"] in events
        and any(r["at"] == story["reaction"] for r in events[story["trigger"]]["reactions"]),
        "Tie the story reaction to its trigger. Combine witnesses under one cue.",
    )
    for bid, b in beats.items():
        stage = re.sub(
            r"(?:computer|wireless|gaming|plastic|toy|stuffed|rubber) (?:mouse|rat)|mouse (?:pad|cursor|button|click|pointer)",
            "",
            b["action"],
            flags=re.IGNORECASE,
        )
        for mode, pattern in SIGNALS.items():
            if not positive(pattern, stage):
                continue
            cue = events.get(bid, {})
            allowed = ("flirt", "bashful") if mode == "social" else (mode,)
            test(
                "acting",
                f"{mode} at {bid}",
                any(r["mode"] in allowed for r in cue.get("reactions", []))
                or (cue.get("reactions") and len(cue.get("contrast", "")) >= 15),
                "Add a motivated reaction at this cue or explain deliberate counterplay in contrast.",
            )
            if mode == "alarm":
                aware = {k for k, v in people.items() if not v.get("offscreen")}
                exempt = {k for k, v in cue.get("unaware", {}).items() if len(v.strip()) >= 8}
                responding = {r["actor"] for r in cue.get("reactions", [])}
                test(
                    "acting",
                    f"hazard witnesses at {bid}",
                    aware <= responding | exempt and not exempt & responding,
                    "Give each witness a physical response. Account for absent or unaware roles.",
                )
    seen = set()
    for cue in cues:
        event = cue["event"]
        require(event in beats and cue["reactions"], f"Empty or invalid acting cue {event}")
        for r in cue["reactions"]:
            actor, at, mode = r["actor"], r["at"], r["mode"]
            require(actor in people and mode in SIGNS, f"Unknown role or acting mode at {event}")
            key = f"{actor} / {mode} after {event}"
            start, end = beats[event], beats.get(at)
            owner = (
                end
                and end["actor"] == actor
                and end["order"] > start["order"]
                and end["shot"] <= start["shot"] + 1
            )
            test(
                "acting",
                key + " timing",
                owner and at not in seen and len(r["why"].strip()) >= 8,
                "Give this actor a unique motivated response here or in the next shot, after the event.",
            )
            seen.add(at)
            if not owner:
                continue
            stage = end["action"]
            channels = {c for c, p in SIGNS[mode].items() if positive(p, stage)}
            masked = r.get("mask") and positive(LEAK, stage)
            readable = (
                "voice" in channels if people[actor].get("offscreen") else bool(channels - {"voice"})
            )
            if mode == "alarm" or r.get("intense"):
                readable = "body" in channels and len(channels) >= 2
            test(
                "acting",
                key + " evidence",
                readable and (not hit(NEUTRAL, stage) or masked) and (not r.get("mask") or masked),
                "Direct observable body, face or breath in the action. For high intensity combine body with face or voice. Give a mask a visible leak.",
                ", ".join(sorted(channels)),
            )
            if mode == "alarm" or "hold" in r:
                hold = beats.get(r.get("hold", ""))
                next_beat = next(
                    (v for v in beats.values() if v["actor"] == actor and v["order"] > end["order"]),
                    None,
                )
                test(
                    "acting",
                    key + " carry",
                    hold
                    and hold == next_beat
                    and not hit(NEUTRAL, hold["action"])
                    and any(positive(p, hold["action"]) for p in SIGNS[mode].values()),
                    "Sustain the physical reaction into this actor's next beat. Supply hold before the threat resolves.",
                )
    return rows
