# Starter

Use this step when a series needs an opening that people recognize. A cold open is a valid choice. Preserve the creator’s decision and skip the opening when the joke needs to start immediately.

## Design once

Inspect the room first. Find one thing the audience can see from both sides. Match the floor, window count, blinds, sightline and light direction. A brick apartment might end on the one window with a bent blind. A bakery might end at the striped awning above its side door. Choose a threshold that belongs to this show. For a moving vehicle or a ship, use a distinctive exterior landmark.

Offer one compact direction and a still before animating. For a four-second opening, let the audience read the location for a second, pan or push toward the landmark, then hold for half a second. Cut to the corresponding interior on the last beat. Keep the same geography, camera, run time and title placement when changing light. Check a night version against the approved day frame before using it. Derive the time of day from the first scene and confirm any conflict with the creator.

## Save the decision

Add this object under `starter` in `series.json`, adapting all the details. Use an integer duration of 3, 4 or 5 seconds. The default is 4.

```json
{
  "duration": 4,
  "exterior": "A narrow two-story tailor shop with a green awning and a single display window left of the red door.",
  "match": "The cream sewing machine is visible through the left pane below the green shade.",
  "move": "Hold a wide street view for one second, then ease in toward the left pane.",
  "light": {
    "day": "Soft morning light from street left.",
    "night": "Blue dusk outside. The work lamp glows behind the same shade."
  },
  "sound": "cue"
}
```

Set `"starter": "day"` in the episode, or select another key in `light`. Use short lowercase IDs like `night` or `rain`. Reserve `exterior-<variant>` for each plate. Omission or `false` starts directly with the scene. The opening adds to the final runtime. For a strict 30-second delivery with a four-second Starter, script a 26-second scene. Keep opening directions out of the dialogue prompt.

## Preview and attach offline

Run from the show folder, with `STUDIO` set to the full path of `scripts/studio.py`. The assistant handles these steps when it has local access.

1. Run `python3 "$STUDIO" check 01`. For an opted-in episode it writes the usual scene plan plus `plans/ref-exterior-day.txt` and `plans/opening-day.txt` for the selected variant. Use `python3 "$STUDIO" starter 01` to plan only the opening.
2. Prefer a reusable, approved video in `videos/opening-day.mp4`. Match the show aspect ratio and the configured duration. A single `refs/exterior-day.png` (also JPG, JPEG or WebP) works for a local rehearsal with a gentle centered zoom. Frame the destination near the center for this version. Use actual footage for street activity or a moving camera.
3. Choose one sound policy. `cue` uses the same creator-supplied, cleared `refs/starter.wav` across variants. `location` uses the opening movie's own ambience. `silent` mutes the opening. Never layer two themes. Prepare the cue with its final beat before the last 350 ms. The mix fades before the scene and keeps the first syllable intact. For titles, optionally prepare a transparent `refs/starter-title.png` at the exact show resolution. Keep lettering clear of the landmark. The overlay fades in and out locally.
4. With FFmpeg (libx264) and ffprobe, run `python3 "$STUDIO" starter 01 --preview`. Review `videos/starter-day.mp4` once per variant. Keep source assets fixed after approval. Supply a clean scene in `videos/ep-01.mp4` without a previous intro or theme. Run `python3 "$STUDIO" starter 01 --attach` to create `videos/ep-01-with-starter.mp4` at 24 fps. It uses the same source assets, leaves the original alone and refuses to replace an existing cut. Rename the old cut before a deliberate revision. Shift any separate subtitle timestamps by the opening length once.

If the old intro music overlaps the first line, use a synchronized, full-length clean mix in `videos/ep-01-dialogue.wav` and run `starter 01 --attach --clean-track`. Include dialogue, effects and room tone. This replaces only the episode soundtrack in the new cut. It never edits the source. If you have only a mixed recording, audition it and recover a clean take first. Cutting a fixed number of frames can lose a breath or a syllable.

## Optional generation

When an asset is missing, offer an original design or accept the creator's own material. A new shot is a separate production decision. Follow [the same authorization, quote and recovery steps](runway.md) for each target. Use `ref-exterior-day` for the still, then review it against the interior. For an approved motion shot use `opening-day`, which uploads only that exterior image as the HappyWan reference. The prompt describes the interior match in words. The image model does not see the room. For alternate lighting, prefer a matched version of the approved facade over independently generated buildings. Never assume two generations line up.

If a take already works, reuse it. Never generate an opening for every episode by default. No account, API call or credits are required to plan, preview or attach supplied assets.

## Check the cut

Use the [three judges](judges.md) on the transition. Verify the outside and inside align, that the same time and sound carry across the cut, and that the first reaction has a visible or audible cause. Watch for changing architecture and duplicated signs. Play the last second of the opening through the first full line with sound on. Listen for a clipped consonant, a repeated sting or an abrupt level change. For standalone voice samples, keep a short room-tone lead and test playback from a stopped player.
