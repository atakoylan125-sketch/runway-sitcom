# Runway CLI operations

Use the [official Runway CLI](https://github.com/runwayml/cli). The offline design and script checks need only Python 3.10+ and the skill. Media work uses `runway`, a local Runway Dev profile and `ffprobe` for downloaded outputs. Check availability before charging. If authentication is missing, guide the creator through `runway auth login --profile NAME` in their own terminal. Keys stay in the CLI. Never print tokens, account payloads or signed URLs. Do not copy a project's ledger or references into the skill.

Run from the separate show folder. Set `STUDIO="$SKILL/scripts/studio.py"` and `PROFILE` to the chosen local profile name. Examples assume a shell and the demo IDs. Adapt them. The user can stay in conversation throughout.

## Local preparation

```sh
python3 "$STUDIO" design
python3 "$STUDIO" check 01
python3 "$STUDIO" preview ref-set ref-jo ref-len --profile "$PROFILE"
```

`preview` uses the CLI schema dry-run and sends no generation. The CLI may require a signed-in profile to preview. Use `preview ep-01 --profile "$PROFILE"` only after the actual references exist. `design` and `check` are fully offline. A show with supplied references can skip paid images entirely. Only quote the missing targets.

For an optional [Starter](starter.md), `ref-exterior-<variant>` and `opening-<variant>` are independent targets. Review the exterior image before quoting the shot. An episode quote never includes either target.

## Quote the exact batch

```sh
python3 "$STUDIO" quote ref-set ref-jo ref-len --profile "$PROFILE"
```

After the approved visuals are in place, check and quote the film separately.

```sh
python3 "$STUDIO" check 01
python3 "$STUDIO" quote ep-01 --profile "$PROFILE"
```

`quote` does a fresh catalog lookup, validates the exact dry-run payload and ordered local inputs, prints a credit estimate and returns a quote code bound to the project, profile name, targets, media hashes, prompts and prices. Show the creator the assets to be uploaded, price, profile and precise scope. Only a paid request with an agreed ceiling may proceed. Do not treat a quote code as user consent. If a profile is shared, honor the user's stated authorization and remaining cap. The provider determines actual billing.

## Authorized production

Replace the shell variables with the agreed credit cap and matching quote code. Repeat the exact target list from the quote. Change `ep-01` to the quoted image targets for reference generation.

```sh
python3 "$STUDIO" render ep-01 --profile "$PROFILE" --max-credits "$CAP" --approval "$CODE"
```

The wrapper submits single-image Gen-4 Image designs or HappyWan text-to-video with ordered image references, 720p and synced audio. It checks the whole batch, current balance and quote before the first submission. It reserves targets in `jobs/` and waits sequentially. If one fails, later targets stay unsubmitted. A cap covers this invocation. Subtract prior spending from any project-wide limit. Stop on changed pricing, missing model access or unknown charges. Investigate schema changes using `runway models describe happywan --endpoint text-to-video --json` or `runway generate text-to-image --model gen4_image --help`. Do not substitute providers.

## Recovery

```sh
python3 "$STUDIO" resume ep-01 --profile "$PROFILE"
```

`resume` waits for an existing task and collects its file. It cannot submit a new generation. For a missing task ID after an interrupted submission, reconcile the Runway Dev task list by profile, target tag and time before any further action. Keep the reservation. A terminal failure or moderation block gets no automatic retry. Report the failure code and consult [Runway task errors](https://docs.dev.runwayml.com/errors/task-failures/). Do not claim a refund. Keep new takes under different episode IDs and quote them explicitly. Never bypass a failed safety check. Generated outputs land in `refs/` or `videos/`. Review them using the post-render checklist.
