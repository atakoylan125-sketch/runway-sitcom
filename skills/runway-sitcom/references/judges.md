# Three checks before a take

Read the **compiled** prompt once as a viewer, before looking at the writer's explanations. List the trigger, what each witness can actually see, the joke, the evidence in frame and the final state. Compare to the intended story and the approved references. Run `check`. Diagnose the failed beat, revise its staging, then rerun. Keep the same standard even for a one-shot. Never fix a failure by removing its test or adding an unrelated matching word.

## 1. Prompt, camera and physical reality

The automatic pass checks reference order, complete shot text, quoted dialogue and speaker lock, timing, forbidden details and show or episode rules. Add a shot-specific positive test for the critical visual payoff. Put essential detail in the actual shot. Check the size, material, color contrast, exact owner, position and duration of a reveal. Verify it survives the next angle.

Rules take `name`, `scope`, `fix` and one or more of `all`, `none`, `ordered` (arrays of regular expressions), `minSeconds` and optional `select`. Patterns are case insensitive. `all` as a scope reads the full prompt, `direction` reads the episode direction, `shots` joins the timed passage for cross-cut order, `first` and `last` isolate cuts. `some` requires at least one matching shot and `each` requires every selected shot. An empty selection fails. Do not depend on dialogue to prove a visible action.

```json
{"name":"Ink evidence","scope":"some","select":"tight insert","minSeconds":2,"all":["three broad blue streaks","right cuff","white cotton"],"none":["left cuff"],"fix":"Hold the stained cuff in the light long enough to read it."}
```

All shot scopes (`shots`, `first`, `last`, `some` and `each`) search camera and staging text only. The separate dialogue lock checks spoken words. For a silent prop gesture in `other` show a change such as lifting a hanger or extending a hand. A static pose can be its later confirmation.

For a door crossing use `set.door` derived from the master. The following example assumes a hinged door. Adapt the geometry and steps for another layout, including a sliding door. Keep the action on screen for at least three seconds. Lock the next angle with a separate rule. For a door that stays closed, forbid a later opening unless the story motivates it.

```json
{"geometry":["hinges on the left","handle on the right","clear of the stool"],"steps":["grips the handle","swings inward","both feet clear","pulls it shut","latch clicks","releases"],"forbid":["hinges on the right","slides open"]}
```

## 2. Story and object continuity

Watch the action silently in your head. Can a viewer name the setup, the change, the reaction and the consequence? Test which character knows the secret at each moment. Nobody reacts before gaining information. Each action must have a physical completion. An audible click on the far end of a call cannot lower the local handset. If the next line is private, show the thumb ending the call, the phone leaving the ear and the free hand before that line. Check transitions with `story.props`, an ordered positive visual rule and a ban on resetting the state after release. For more complex reversals add a flow.

```json
{"name":"Private aside","steps":["ring","pickup","endcall","lower","aside"],"forbid":[{"after":"lower","pattern":"back to (?:her |his |their )?ear","fix":"Keep the phone on the counter through the aside."}]}
```

For American ’90s mode review the comic device separately. Verify that someone caused the reversal through their own decision. Cut the explanation following the laugh. Do a blind read of the last shot.

## 3. Acting in context

Identify significant story changes beyond automatic keyword detection. For each event write a cue with `event` equal to the stimulus beat ID and `reactions` for everyone affected. Each response needs `actor`, `at` (its own later beat in the same or next shot), `mode` and a short `why` tied to that character's goal. The judge only counts actions belonging to that role. A line saying “I'm terrified” is insufficient.

Use `alarm`, `flirt`, `bashful`, `caught`, `suspicion`, `reflex`, `anger`, `joy`, `hurt`, `care`, `surprise` or `other` for an original intention. See `assets/performance.json` for recognizable English staging patterns. Prefer precise verbs that fit this body. Require a visible tell, or vocal evidence for offscreen roles. `intense: true` demands body plus face or voice. `mask: true` needs a leak such as trembling fingers. For `alarm` always include `hold` naming that actor's later beat showing fear persists. Use a `performance` override if baseline composure conflicts.

A real pest skittering underfoot might send one person scrambling onto a stool, eyes wide, and another recoiling with a gasp. Carry panic into their next movement or line. A computer mouse needs none of that. A crush may provoke preening and a held gaze in one person, fidgeting and a broken look in another. Read the relationship and social stakes first. Gender alone says nothing about attraction. Deliberate counterplay requires a cue-level `contrast` sentence explaining the different mode. For an alarm, explain each missing witness with `unaware` keyed by role ID. Silence must read as intentional.

```json
{"event":"scurry","reactions":[{"actor":"manager","mode":"alarm","at":"leap","hold":"tremble","why":"Her polished public image has collapsed."},{"actor":"intern","mode":"surprise","at":"blink","why":"He has never seen his boss jump."}],"unaware":{"driver":"Outside the building."}}
```

## After rendering

Play the result with sound, then check the important frames. Record timecoded observations for cast and set match, prop contact and final position, each line's speaker and mouth sync, reactions and laugh placement. Verify the first second has intent and the ending has time to land. A technical media check proves dimensions, duration and the presence of audio. State any unreviewed aspect. Recommend an edit when the existing performance supports it. If the required action is absent, describe the corrected blocking and ask before another charge.
