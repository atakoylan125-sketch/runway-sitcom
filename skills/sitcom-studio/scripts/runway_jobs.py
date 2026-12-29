"""One Runway task per target. Quotes and previews never submit media."""

import hashlib
import json
import os
import re
import shutil
import subprocess
import uuid
from decimal import Decimal
from pathlib import Path

from scriptbook import load, require, save, slug, units


def cli(profile, *args, timeout=120):
    command = ["runway", *args]
    if profile:
        command.extend(["--profile", profile])
    out = subprocess.run(
        command + ["--json"],
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
        env=dict(os.environ, RUNWAY_NO_UPDATE_CHECK="1"),
    )
    if out.returncode:
        if "no runway api key found" in out.stderr.lower():
            raise ValueError(
                "The Runway CLI needs a local profile even for preview. "
                "Run runway auth login --profile NAME in your terminal and pass --profile NAME. "
                "For offline work, use design and check."
            )
        raise ValueError(
            f"Runway {' '.join(args[:2])} exited {out.returncode}. Check the profile, model, schema and network locally."
        )
    return json.loads(out.stdout) if out.stdout.strip() else {}


def credits(value):
    n = Decimal(str(value))
    require(n.is_finite() and n >= 0, "Expected a nonnegative credit amount.")
    return n


def price(profile, endpoint, model):
    rows = cli(profile, "models", "describe", model, "--endpoint", endpoint)
    matches = [
        m
        for m in rows
        if m["model"] == model and m["state"] == "available" and m["endpoint"] == endpoint
    ]
    require(len(matches) == 1, f"{model} unavailable or ambiguous. Check the catalog.")
    p = matches[0]["price"]
    unit = "credits_per_second" if endpoint == "text-to-video" else "credits_per_image"
    require(p["unit"] == unit and not p.get("charges"), "Unknown pricing. Stop to review.")
    rates = [x for x in p["rates"] if x.get("resolution") == "720p"]
    require(len(rates) == 1, "No single 720p rate.")
    row = rates[0]
    require(
        set(row) <= {"resolution", "credits", "charges"}
        and all(
            c.get("unit") == "input_video_second" and endpoint == "text-to-video"
            for c in row.get("charges", [])
        ),
        "Review new surcharges before spending.",
    )
    amount = credits(row["credits"])
    require(amount > 0, "Cannot determine the active rate.")
    return amount


def image_type(path):
    require(path.is_file() and not path.is_symlink(), f"Expected regular image {path}")
    with path.open("rb") as f:
        data = f.read(16)
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    if data.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return ".webp"
    raise ValueError(f"Unsupported or invalid image {path}")


def ref(key, required=True):
    root = Path("refs")
    require(root.is_dir() and not root.is_symlink(), "Use a local refs directory.")
    paths = [root / (slug(key) + ext) for ext in (".png", ".jpg", ".jpeg", ".webp")]
    found = [p for p in paths if p.exists() or p.is_symlink()]
    if not found and not required:
        return None
    require(len(found) == 1, f"Need exactly one refs/{key} image in PNG, JPEG or WebP.")
    p = found[0]
    require(image_type(p) == p.suffix.replace(".jpeg", ".jpg"), f"Incorrect extension for {p}")
    return p


def fingerprint(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def request(target, show, prompt, profile, plan=None):
    video = plan is not None
    endpoint, model = ("text-to-video", "happywan") if video else ("text-to-image", "gen4_image")
    duration = plan["duration"] if video else None
    paths = [ref(k) for k in plan["refs"]] if video else []
    require(units(prompt) <= (25000 if video else 1000), "Shorten the prompt for the selected model.")
    args = ["generate", endpoint, "--model", model, "--ratio", show["ratio"], "--prompt-text", prompt]
    body = {"model": model, "promptText": prompt, "ratio": show["ratio"]}
    if video:
        body.update(audio=True, duration=duration, references=[{"uri": str(p)} for p in paths])
        args += ["--audio", "--duration", str(duration)]
        for path in paths:
            args.extend(["--references", str(path)])
    dry = cli(profile, *args, "--dry-run")
    require(
        dry["endpoint"] == "/v1/" + endpoint.replace("-", "_")
        and dry["body"] == body
        and [Path(u["file"]).resolve() for u in dry.get("localUploads", [])]
        == [p.resolve() for p in paths],
        "CLI payload changed. Review the exact model, prompt, ratio and upload order.",
    )
    hashes = [hashlib.sha256(p.read_bytes()).hexdigest() for p in paths]
    require(
        len(set(hashes)) == len(hashes),
        "Duplicate image. Check that each slot contains its own reference.",
    )
    return dict(
        target=target,
        model=model,
        endpoint=endpoint,
        duration=duration,
        ratio=show["ratio"],
        args=args,
        key=fingerprint([profile, body, hashes]),
        refs=[str(p) for p in paths],
        hashes=hashes,
    )


def quote(profile, batch):
    require(
        profile and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", profile), "Select a local CLI profile."
    )
    for q in batch:
        target = q["target"]
        require(not jobfile(target).exists(), f"{target} already recorded. Use resume to collect it.")
        if q["duration"]:
            require(not Path("videos", target + ".mp4").exists(), f"{target} video already exists.")
        else:
            require(not ref(target[4:], False), f"{target} already has an image. Reuse it.")
    cli(profile, "models", "refresh")
    rates, signature = {}, []
    total = Decimal(0)
    for q in batch:
        if q["model"] not in rates:
            rates[q["model"]] = price(profile, q["endpoint"], q["model"])
        cost = rates[q["model"]] * (q["duration"] or 1)
        q["cost"] = str(cost)
        total += cost
        signature.append([q["target"], q["key"], str(cost)])
        print(f"{q['target']} · {q['model']} · {cost} credits")
    code = fingerprint([str(Path.cwd().resolve()), profile, signature])[:16]
    print(f"Profile {profile} · total {total} credits · quote {code}")
    return total, code


def jobfile(target):
    return Path("jobs", slug(target) + ".json")


def record(path, job):
    tmp = path.with_suffix("." + uuid.uuid4().hex + ".tmp")
    save(tmp, job)
    tmp.replace(path)


def submit(profile, batch, cap, approval):
    total, code = quote(profile, batch)
    require(
        approval == code, "Quote, project, prompt, references, profile or price changed. Review again."
    )
    require(total <= credits(cap), "The batch exceeds the credit cap.")
    require(shutil.which("ffprobe"), "Install ffprobe before rendering for local media validation.")
    status = cli(profile, "auth", "status")
    require(
        status.get("authenticated") is True and credits(status["creditBalance"]) >= total,
        "Authentication failed or insufficient credits.",
    )
    for index, q in enumerate(batch):
        target = q["target"]
        if index:
            cli(profile, "models", "refresh")
            current = price(profile, q["endpoint"], q["model"]) * (q["duration"] or 1)
            require(
                current == credits(q["cost"]),
                "Price changed mid-batch. Quote the remaining targets again.",
            )
        for filename, expected in zip(q["refs"], q["hashes"]):
            source = ref(Path(filename).stem)
            require(
                str(source) == filename and hashlib.sha256(source.read_bytes()).hexdigest() == expected,
                "A reference changed before submission. Stop and re-quote.",
            )
        if not q["duration"]:
            require(not ref(target[4:], False), "Image appeared during the batch. Stop and review.")
        path = jobfile(target)
        path.parent.mkdir(exist_ok=True)
        job = {k: q[k] for k in ("target", "key", "duration", "ratio")}
        job.update(profile=profile, status="submitting", quotedCredits=q["cost"])
        # Exclusive reservation survives a crash or lost response. Never re-POST on uncertainty.
        with path.open("x", encoding="utf-8") as fh:
            json.dump(job, fh)
            fh.flush()
            os.fsync(fh.fileno())
        response = cli(profile, *q["args"], "--no-wait", "--tag", "sitcom-" + target)
        job.update(id=str(uuid.UUID(response["id"])), status="submitted")
        record(path, job)
        print(f"Submitted {target}. Use resume if interrupted.", flush=True)
        resume(target, profile)


def inspect_media(path, duration):
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
        check=True,
        capture_output=True,
        text=True,
        timeout=45,
    )
    data = json.loads(probe.stdout)
    streams = data["streams"]
    require(
        any(
            s["codec_type"] == "video" and (s["width"], s["height"]) in ((1280, 720), (720, 1280))
            for s in streams
        ),
        "Unexpected media dimensions.",
    )
    if duration:
        require(any(s["codec_type"] == "audio" for s in streams), "Missing dialogue track.")
        require(abs(float(data["format"]["duration"]) - duration) < 0.5, "Unexpected duration.")
    return next((s["width"], s["height"]) for s in streams if s["codec_type"] == "video")


def resume(target, profile):
    path = jobfile(target)
    job = load(path)
    require(job["profile"] == profile and job["target"] == target, "Check the job and profile.")
    require(
        job.get("id"), "Unknown submission result. Reconcile Runway tasks before proceeding. No retry."
    )
    require(job["status"] not in ("failed", "canceled"), "Terminal task. No retry.")
    if job["status"] == "complete" and Path(job["file"]).is_file():
        print(f"Already collected {job['file']}")
        return
    task = str(uuid.UUID(job["id"]))
    video = bool(job["duration"])
    folder = Path("videos" if video else "refs")
    folder.mkdir(exist_ok=True)
    tmp = folder / (".download-" + uuid.uuid4().hex + (".mp4" if video else ".png"))
    try:
        cli(profile, "tasks", "wait", task, "--timeout", "5400", "-o", str(tmp), timeout=5600)
    except (ValueError, subprocess.TimeoutExpired) as err:
        remote = cli(profile, "tasks", "get", task)
        if remote.get("status") in ("FAILED", "CANCELED", "CANCELLED"):
            job.update(
                status="failed" if remote["status"] == "FAILED" else "canceled",
                failureCode=remote.get("failureCode"),
            )
            record(path, job)
            raise ValueError(f"{target} ended with {job['failureCode']}. No automatic retry.") from err
        raise ValueError(f"Task still recorded. Use resume {target} with the same profile.") from err
    dims = inspect_media(tmp, job["duration"])
    require(
        f"{dims[0]}:{dims[1]}" == job["ratio"], "Wrong output orientation. Inspect the local download."
    )
    dest = folder / (target + ".mp4" if video else target[4:] + image_type(tmp))
    require(not dest.exists() and (video or not ref(target[4:], False)), f"Refusing to overwrite {dest}")
    tmp.rename(dest)
    job.update(status="complete", file=str(dest))
    record(path, job)
    print(f"Ready {dest}")
