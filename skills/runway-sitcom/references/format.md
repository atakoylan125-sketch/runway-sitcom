# Script contract

Use the working example in `assets/pilot/` for exact JSON. Run `init` once. Keep the user's cast, set and stories outside the skill. Never ask a newcomer to edit JSON.

## series.json

- Write `title`, `premise`, `language`, `ratio` (`1280:720` or `720:1280`), `comedy` (`original` or `us90s`), `look` and `sound`. Put audience and room sound decisions in `sound`. Keep directions single-line and use no double quotes inside values.
- `set` has `room`, `anchors` (array of at least two visual landmarks) and `axis`. When a person passes through a door, add `set.door` as explained in [the judges](judges.md).
- Optional `starter` defines a recurring exterior, the inside/outside match, camera move, lighting variants and audio policy. Select the variant in each episode with `"starter": "day"` or `"starter": "night"`. Omit it or use `false` for a cold open. See [Starter](starter.md).
- `cast` is an ordered array. Each role has `id`, `name`, `look`, `voice`, `want` (default playing intention) and `mark` (position and eyeline). Add `offscreen: true` to voice-only roles and omit their image. IDs are short lowercase ASCII slugs using letters, numbers, dash or underscore. Start with a letter or number. Reserve `set`. Names and dialogue may use other alphabets.
- `forbid` is an optional array of case-insensitive regular expressions indicating visual contradictions. Reusable `rules` can live in the show. Derive constraints from approved references.
- Assign image 1 to the empty master and subsequent images to visible roles in cast order. The compiler and CLI use the same order. Use exactly one `refs/set.png` and `refs/<id>.png` per visible role, or matching `.jpg`, `.jpeg` or `.webp` files. The script stage works with empty refs.

## episodes/01.json

Write a new file for each episode or revision. Use the same slug in `check 01` and `preview ep-01`. The episode includes the following fields.

- `title` and `logline` for the creator, `priority` for what the audience absolutely must see, `direction` for scene-specific performance, pace and sound. Optional `performance` maps actor IDs to a replacement for their habitual behavior when the situation changes.
- `shots` is an ordered list. Each has cumulative `end` seconds, `camera` with angle, size, lens or composition, and ordered `beats`. End on an integer from 2 to 45. Prefer 3–7 shots for a short scene. Avoid cutting in the middle of a line or crucial contact.
- Each beat has a unique `id` and a natural English `action`. Specify `actor` for owned actions. Begin that action with a verb because the compiler prefixes the display name. Unowned beats describe events. Add `line` on the speaking beat only. The exact action precedes the line. Split a later gesture into its own beat. Use single-line values with no double quotes inside them.
- `dialogue` locks the approved ordered pairs of role ID and exact line text, e.g. `[["boss","You paid him?"],["clerk","In exposure."]]`. Use an empty array for silence. Preserve this list independently through staging edits. Word density is only a first pass, especially across languages.
- `story` names `setup`, `trigger`, `reaction`, `payoff` as four separate beat IDs, in order. Supply `props` as an array of critical object transitions, empty for a purely verbal scene. Each has `name` and `steps` of at least four ordered beat IDs showing initial state, contact, settled position and later proof. Add `forbidAfter` pairs of beat ID and forbidden later action pattern. Optional `flows` hold additional ordered `steps` with `name` and optional `forbid` entries containing `pattern`, `fix` and `after` or `before` beat IDs.
- `cues` maps each dramatic event to witnessed reactions. `rules` locks visibility and timing. See [the judges](judges.md) before writing these.
- For `us90s` add `comedy` with `plant` equal to setup, `turn`, `button` at or after payoff, plus descriptive `device` and `echo` sentences. These are internal writing notes.

## A beat, a cue and a rule

```json
{
  "beats": [
    {"id":"offer","actor":"guest","action":"slides over a handwritten phone number."},
    {"id":"tell","actor":"clerk","action":"fumbles with his collar and looks down, then stammers","line":"That's my number."}
  ],
  "cues": [
    {"event":"offer","reactions":[{"actor":"clerk","mode":"bashful","at":"tell","why":"Someone finally noticed him at work."}]}
  ],
  "rules": [
    {"name":"Readable exchange","scope":"some","all":["handwritten phone number","collar"],"minSeconds":3,"fix":"Frame the note and the involuntary tell together."}
  ]
}
```

This fragment illustrates nested fields. Place `beats` within a shot, `cues` and `rules` at episode level. Run `check` and inspect the actual `plans/ep-01.txt` after every change. The local report is evidence about the prompt only.
