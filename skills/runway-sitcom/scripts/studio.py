#!/usr/bin/env python3
"""Run from a separate show directory. Only render can submit a new generation."""

import argparse
import re
import subprocess
import sys
from decimal import InvalidOperation
from pathlib import Path

sys.dont_write_bytecode = True
import runway_jobs as jobs
from judges import review
from scriptbook import (
    ASSETS,
    compile_episode,
    designs,
    load,
    require,
    save,
    slug,
    units,
)


def init(dest, demo):
    dest = Path(dest)
    require(not dest.exists() or not any(dest.iterdir()), "Choose an empty show folder.")
    for sub in ("episodes", "refs", "plans", "reports", "jobs", "videos"):
        (dest / sub).mkdir(parents=True, exist_ok=True)
    show = load(ASSETS / "pilot/series.json")
    if demo:
        save(dest / "episodes/01.json", load(ASSETS / "pilot/01.json"))
    else:
        show = dict(
            title="",
            premise="",
            language="",
            ratio="1280:720",
            comedy="original",
            look="",
            sound="",
            set=dict(room="", anchors=[], axis=""),
            cast=[dict(id="", name="", look="", voice="", want="", mark="")],
            forbid=[],
        )
    save(dest / "series.json", show)
    (dest / ".gitignore").write_text(
        "refs/\njobs/\nvideos/\nplans/\nreports/\n.env*\n", encoding="utf-8"
    )
    print(f"Show folder {dest.resolve()}. Run the other commands from there.")


def write(target, text):
    p = Path("plans", target + ".txt")
    p.parent.mkdir(exist_ok=True)
    p.write_text(text + "\n", encoding="utf-8")


def check(show, ep):
    target = "ep-" + slug(ep)
    episode = load(Path("episodes", ep + ".json"))
    plan = compile_episode(show, episode)
    rows = review(show, episode, plan)
    errors = [r for r in rows if not r["ok"]]
    write(target, plan["prompt"])
    save(Path("reports", target + ".json"), dict(passed=not errors, refs=plan["refs"], checks=rows))
    print(f"{target} · {plan['duration']}s · {len(rows) - len(errors)}/{len(rows)} checks passed")
    for row in errors:
        print(f"  {row['judge']} / {row['check']} — {row['note']}")
    require(not errors, "Revise the episode before quoting or rendering.")
    return plan


def prepare(show, targets, profile):
    batch = []
    for target in targets:
        if target.startswith("ep-"):
            plan = check(show, target[3:])
            q = jobs.request(target, show, plan["prompt"], profile, plan)
        else:
            text = designs(show)[target[4:]]
            write(target, text)
            q = jobs.request(target, show, text, profile)
        print(
            f"CLI dry-run passed · {target} · {show['ratio']} · "
            + (", ".join(q["refs"]) or "no uploads")
        )
        batch.append(q)
    return batch


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    start = sub.add_parser("init", help="Create an empty show or a working example")
    start.add_argument("directory")
    start.add_argument("--demo", action="store_true")
    sub.add_parser("design", help="Write set and casting prompts locally")
    sub.add_parser("check", help="Compile and run all three judges offline").add_argument(
        "episodes", nargs="+"
    )
    for name in ("preview", "quote", "render", "resume"):
        p = sub.add_parser(name)
        p.add_argument("targets", nargs="+", help="ref-set, ref-<role ID> or ep-<episode ID>")
        p.add_argument("--profile", required=name != "preview")
        if name == "render":
            p.add_argument("--max-credits", required=True)
            p.add_argument("--approval", required=True, help="Exact quote code after user approval")
    args = parser.parse_args()
    if args.action == "init":
        return init(args.directory, args.demo)
    if hasattr(args, "targets"):
        require(len(args.targets) == len(set(args.targets)), "Duplicate target.")
        for t in args.targets:
            require(re.fullmatch(r"(?:ep|ref)-[a-z0-9][a-z0-9_-]{0,58}", t), f"Invalid target {t}")
        if args.action == "resume":
            for target in args.targets:
                jobs.resume(target, args.profile)
            return
        require(
            len({t.split("-")[0] for t in args.targets}) == 1,
            "Review the images before filming. Separate the batches.",
        )
    show = load("series.json")
    if args.action == "design":
        for k, text in designs(show).items():
            require(units(text) <= 1000, f"Shorten ref-{k} to 1000 UTF-16 units. Got {units(text)}.")
            write("ref-" + k, text)
            status = "existing image" if jobs.ref(k, False) else "concept only"
            print(f"ref-{k} · {status} · plans/ref-{k}.txt")
    elif args.action == "check":
        failures = []
        for ep in args.episodes:
            try:
                check(show, ep)
            except (KeyError, ValueError, OSError) as err:
                failures.append(f"{ep} — {err}")
        require(not failures, "\n".join(failures))
    else:
        batch = prepare(show, args.targets, args.profile)
        if args.action == "quote":
            jobs.quote(args.profile, batch)
        if args.action == "render":
            jobs.submit(args.profile, batch, args.max_credits, args.approval)


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
        IndexError,
        InvalidOperation,
        OSError,
        subprocess.SubprocessError,
        re.error,
    ) as exc:
        # Avoid dumping command arguments, which may contain private scripts.
        msg = (
            "CLI or media probe interrupted. Check jobs before resuming."
            if isinstance(exc, subprocess.SubprocessError)
            else str(exc)
        )
        sys.exit("Stopped — " + msg)
