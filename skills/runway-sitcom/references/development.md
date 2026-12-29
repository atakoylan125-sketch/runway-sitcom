# From an empty room to a recurring show

## Start with a collision

Start an undecided creator with two contrasting choices. One example is an optician who insists on brutal honesty working beside a sibling who earns commissions on frames. Another is a night shift at a ferry kiosk where a compulsive rule follower relies on a colleague who invents exceptions. Generate fresh options for each brief. Ask which relationship they want to follow. Keep the recurring pressure cheap enough to film in one room.

If the creator has a photograph, inspect it before describing wardrobe, identity marks or layout. Separate visible facts from choices you propose. If only a room is supplied, design people whose routines collide at a specific bottleneck in it. If only characters are supplied, design the smallest room that makes their disagreement visible. If everything is supplied, go straight to a continuity summary and scripts. Never require a reference to brainstorm.

## Cast one role at a time

Write a concise card for every role. Cover silhouette and relative scale, recognizable feature, everyday clothing and material, habitual movement, voice register and rhythm, immediate want, public pose and involuntary tell. Add what the person never admits, and how someone else exploits it. A recurring character must have a reason to stay. Include who can hear whom and what is offscreen. An animal, object or voice needs plausible anatomy or mechanics. Give characters different tactics even when both fear the same thing.

Offer two casting directions when a look is unresolved, e.g. immaculate shoes with worn cuffs versus a work apron precisely ironed down its center. Keep only the chosen design in the bible. Use one role per sheet. For unusual bodies specify joint limits, support points and scale. A supplied portrait can serve directly as a reference. Do not redraw it without a reason.

## Build the room from the master shot

Sketch in words, screen left to right. Name two or more unmistakable fixed landmarks, one piece of furniture with count, shape, material and orientation, a practical light source and a clear walking lane. Map openings, a safe side of the camera axis, eyelines and actor marks. Specify which objects are movable. If a door matters, inspect its mechanism from this viewpoint. If a wall is unseen, avoid depending on it.

Describe the chosen era through the objects people touch. For realism use touch marks, irregular fabric, real contact shadows, consistent depth, gravity and motivated fill. Keep the visual medium chosen by the creator. Test that the composition still works in their aspect ratio.

## Prepare the references

Write `series.json` and run `design`. This produces one empty master prompt and one casting prompt per visible role. Review them for identity drift, contradictory lighting and unfilmable positions. The image prompt limit is 1,000 UTF-16 units each. Keep the look concise. Move behavior to `want` or `performance`.

Use authorized local files directly under `refs/` named `set` and each role ID, with one matching lowercase extension per ID. Preserve original files elsewhere. Inspect the actual images. Never pass the same group shot as several different characters. When no separate views exist, use it as creative guidance and offer to generate the missing sheets. Discuss any ambiguity that changes identity. Missing images do not block script work.

For paid designs, quote only missing images. Check each returned sheet for a single consistent person and each master for geography. Make the written description match the selected images. If the phone ended up on the other side, reconcile that before filming. Replace rejected files only with approval in a separate versioned folder. Preserve the ledger.

## Keep it going

Maintain a short `season.md` in the show folder. Record each episode ID, title, conflict, character who loses status, final image, object state, relationship changes and approved take. Before a new episode change the tactic, the source of pressure or who wins. Use new episode IDs for new takes. Preserve approved reference files. For longer stories organize short self-contained scenes and specify exact entry and exit states at each boundary.
