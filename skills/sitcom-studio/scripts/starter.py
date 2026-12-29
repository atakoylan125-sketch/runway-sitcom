"""Optional reusable establishing shot, kept outside the episode's paid runtime."""

import json
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from scriptbook import cast, load, present, require, slug, units
from runway_jobs import ref


def plan(show, variant):
    people = cast(show)
    cfg = show.get("starter")
    require(isinstance(cfg, dict), "Describe the show's starter in series.json.")
    key = "exterior-" + slug(variant)
    require(len(key) <= 59 and key not in people, "Use a shorter variant or a distinct cast ID.")
    present(cfg, "exterior", "match", "move", "sound")
    duration = cfg.get("duration", 4)
    require(type(duration) is int and 3 <= duration <= 5, "Choose 3, 4 or 5 opening seconds.")
    require(cfg["sound"] in ("silent", "location", "cue"), "Choose silent, location or cue.")
    lights = cfg.get("light")
    require(isinstance(lights, dict) and variant in lights, f"Missing light for {variant}.")
    present(lights, variant)
    setting = " ".join([cfg["exterior"], cfg["match"], lights[variant], show["look"]])
    still = (
        f"One wide exterior establishing frame. {setting} "
        "Keep the destination visible and the verticals straight. No titles, panels or cast."
    )
    require(units(still) <= 1000, "Shorten the exterior image prompt to 1000 UTF-16 units.")
    prompt = (
        f"One continuous {duration}-second exterior sitcom opening, {show['ratio']}. "
        f"Image 1 locks the building, openings, and lens position. {setting} "
        f"{cfg['move']} Keep the same geometry and plausible perspective. "
        "Settle on the destination for the final half second. Stay outside. "
        "Natural location ambience only. No dialogue, music, titles or cuts."
    )
    return dict(prompt=prompt, duration=duration, refs=[key], still=still, sound=cfg["sound"])


def episode_plan(show, episode):
    variant = episode.get("starter")
    if variant is None or variant is False:
        return None
    shot = plan(show, variant)
    key = shot["refs"][0]
    folder = Path("plans")
    folder.mkdir(exist_ok=True)
    (folder / f"ref-{key}.txt").write_text(shot["still"] + "\n", encoding="utf-8")
    (folder / f"opening-{variant}.txt").write_text(shot["prompt"] + "\n", encoding="utf-8")
    print(f"Starter · {variant} · {shot['duration']}s · {shot['sound']} · separate from scene")
    return shot


def inspect(path):
    require(path.is_file(), f"Missing local media {path}.")
    run = subprocess.run(
        ["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-show_streams",
         "-of", "json", str(path)], capture_output=True, check=True, timeout=30
    )
    return {s["codec_type"]: s for s in json.loads(run.stdout)["streams"]}


def assemble(show, ep, shot, attach, clean_track=False):
    """Render an offline preview or prepend it to a clean 24 fps scene."""
    require(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Install FFmpeg and ffprobe.")
    variant = shot["refs"][0].removeprefix("exterior-")
    folder = Path("videos")
    folder.mkdir(exist_ok=True)
    dest = folder / (f"ep-{ep}-with-starter.mp4" if attach else f"starter-{variant}.mp4")
    require(not dest.exists(), f"Keep or rename {dest} before making a new cut.")
    require(not clean_track or attach, "--clean-track requires --attach.")
    n = shot["duration"]
    w, h = map(int, show["ratio"].split(":"))
    clip = folder / f"opening-{variant}.mp4"
    still = not clip.exists()
    if still:
        clip = ref(shot["refs"][0])
    media = inspect(clip)
    picture = media.get("video", {})
    require(picture.get("width", 0) * h == picture.get("height", 0) * w
            and picture.get("width"), f"Match {clip} to {w}:{h} without cropping the landmark.")
    if not still:
        require(float(picture.get("duration", 0)) >= n - 0.1, f"{clip} is too short for this starter.")
    args = ["ffmpeg", "-nostdin", "-v", "error", "-n"]
    count = 0

    def add(path, *options):
        nonlocal count
        args.extend([*options, "-protocol_whitelist", "file", "-i", str(path)])
        count += 1
        return count - 1

    add(clip)
    # A still allows an offline timing rehearsal with a subtle, eased lens zoom.
    scale = f"scale={w}:{h}:flags=lanczos,setsar=1"
    move = (
        f"scale={w*2}:{h*2},zoompan=z='1.03-0.03*cos(PI*min(1,on/{n*24-12}))':"
        f"x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n*24}:s={w}x{h}:fps=24,setsar=1"
        if still else f"setpts=PTS-STARTPTS,fps=24,{scale},tpad=stop_mode=clone:stop=3"
    )
    graph = [f"[0:v]{move},trim=end_frame={n*24},setpts=N/(24*TB),format=yuv420p[exterior]"]
    v = "exterior"
    title = Path("refs/starter-title.png")
    if title.is_file():
        overlay = inspect(title).get("video", {})
        require((overlay.get("width"), overlay.get("height")) == (w, h),
                "Use a transparent title PNG at the exact show resolution.")
        idx = add(title, "-loop", "1", "-framerate", "24", "-t", str(n))
        graph += [
            f"[{idx}:v]format=rgba,fade=in:st=0.25:d=0.25:alpha=1,"
            f"fade=out:st={n-.55}:d=0.25:alpha=1[logo]",
            "[exterior][logo]overlay=0:0[titled]",
        ]
        v = "titled"
    sound = shot["sound"]
    stereo = "aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,asetpts=N/SR/TB"
    if sound == "silent":
        source = f"anullsrc=r=48000:cl=stereo:d={n},"
    elif sound == "cue":
        cue = Path("refs/starter.wav")
        require("audio" in inspect(cue), "Provide a cleared audio cue in refs/starter.wav.")
        source = f"[{add(cue)}:a]"
    else:
        require("audio" in media, "Location sound requires an opening video with audio.")
        source = "[0:a]"
    graph.append(f"{source}{stereo},apad,atrim=end_sample={n*48000},"
                 f"afade=t=out:st={n-.35}:d=0.25[cue]")
    a = "cue"
    if attach:
        scene = folder / f"ep-{slug(ep)}.mp4"
        tracks = inspect(scene)
        video = tracks.get("video", {})
        require((video.get("width"), video.get("height")) == (w, h),
                "Provide the clean episode at the show resolution.")
        i = add(scene)
        j = i
        if clean_track:
            wav = folder / f"ep-{ep}-dialogue.wav"
            tracks = inspect(wav)
            j = add(wav)
        require("audio" in tracks, "Supply a scene soundtrack.")
        require(abs(float(video.get("start_time", 0)) -
                    float(tracks["audio"].get("start_time", 0))) < .042,
                "Resolve the existing episode sync offset before joining.")
        require(abs(float(video["duration"]) - float(tracks["audio"]["duration"])) < .08,
                "The scene and its audio must be the same length.")
        graph += [
            f"[{i}:v]setpts=PTS-STARTPTS,fps=24,setsar=1,format=yuv420p[scene]",
            f"[{j}:a]{stereo}[dialogue]",
            f"[{v}][cue][scene][dialogue]concat=n=2:v=1:a=1[outv][outa]",
        ]
        v, a = "outv", "outa"
    args += ["-filter_complex", ";".join(graph), "-map", f"[{v}]", "-map", f"[{a}]",
             "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "24",
             "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]
    with TemporaryDirectory(dir=folder) as temp:
        tmp = Path(temp) / "cut.mp4"
        subprocess.run([*args, str(tmp)], check=True, timeout=300)
        tracks = inspect(tmp)
        expected = n + (float(video["duration"]) if attach else 0)
        require(all(abs(float(tracks[k]["duration"]) - expected) < .1 for k in ("video", "audio")),
                "Unexpected cut length. Check source audio and video alignment.")
        dest.hardlink_to(tmp)
    print(f"{dest} · {expected:g}s · {'still zoom' if still else 'motion plate'} · offline")


def run(show, ep, preview, attach, clean_track=False):
    require(not clean_track or attach, "--clean-track requires --attach.")
    episode = load(Path("episodes", slug(ep) + ".json"))
    shot = episode_plan(show, episode)
    require(shot, "Select the starter variant for this episode first.")
    if preview or attach:
        assemble(show, ep, shot, attach, clean_track)
