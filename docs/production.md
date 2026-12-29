# From pilot to a Runway take

This guide follows the hotel example. Use a terminal on the machine that holds your references. If an assistant is doing the work, ask it to show the exact files and total before every new paid batch.

## Check the project

From the repository root set the script path once and keep this shell open. For the portable ZIP, run the same steps from the extracted `runway-sitcom` directory with `studio="$PWD/scripts/studio.py"`.

```sh
studio="$PWD/skills/runway-sitcom/scripts/studio.py"
python3 "$studio" init ../night-rates --demo
cd ../night-rates
python3 "$studio" design
python3 "$studio" check 01
```

For an existing show, skip `init` and enter the show directory. For a handoff from a hosted chat, omit `--demo`, then replace the blank `series.json` and add `episodes/01.json` from the chat before running `design` and `check`.

Read the timed script in `plans/ep-01.txt` and the evidence in `reports/ep-01.json`. Review the draft for meaning, timing and physical continuity. These steps work offline. The scripts leave your creative decisions in [plain JSON](../skills/runway-sitcom/references/format.md).

## Connect Runway

1. Sign in to [Runway Dev](https://dev.runway.com/). Select or create your project, open **API Keys** and create a named key. Save it privately. Check billing and the project's available credits before filming. [Runway setup guide](https://docs.dev.runwayml.com/guides/setup/)
2. Install the [official CLI](https://github.com/runwayml/cli) and [FFmpeg](https://ffmpeg.org/download.html) including `ffprobe`. For macOS with Homebrew use the first block. If you prefer npm with Node.js 20 or later, use the second block and install FFmpeg separately.
3. Authenticate in your local terminal using the interactive key prompt. Use a new profile name or select your own existing profile. Skip login if the profile is already configured. Never paste an API key into a chat, script or Git commit.

```sh
brew install runwayml/tap/runway ffmpeg
```

```sh
npm install -g @runwayml/cli
```

```sh
runway --version
ffprobe -version
profile="my-show"
runway auth login --profile "$profile"
runway auth status --profile "$profile"
```

Review status locally. Keep account details private. The Runway CLI may require a signed-in profile even for a dry run. Only the local design and script checks work without a Runway account.

## Get a quote

Already have approved files? Copy one image each for the master, Jo and Len into `refs/set.png`, `refs/jo.png` and `refs/len.png`. JPEG and WebP are also supported with their true extensions. An offscreen voice needs no image. Each visual slot needs its own file. For other casts use the IDs in `series.json`.

For missing images only, review `plans/ref-*.txt` and list the targets to create. These commands preview requests and check current rates without starting a generation.

```sh
python3 "$studio" preview ref-set ref-jo ref-len --profile "$profile"
python3 "$studio" quote ref-set ref-jo ref-len --profile "$profile"
```

A quote prints the model, credit amount and a code tied to this request. Check the amounts against your remaining budget. Use the next step for images only if approved. After you inspect the actual images for identity, layout, scale and orientation, preview and quote the movie.

```sh
python3 "$studio" preview ep-01 --profile "$profile"
python3 "$studio" quote ep-01 --profile "$profile"
```

Gen-4 Image creates the designs. HappyWan uses the ordered stills and a timed script for a 720p scene with audio. The wrapper supports horizontal and vertical shots. Plan a whole number of seconds from 2 to 45 and let the live CLI validate the request. Check [current pricing](https://docs.dev.runwayml.com/guides/pricing/) and model availability before committing.

## Submit only after approval

**The following command can spend credits.** Replace the three example values with the approved target, cap and quote code. Use only one approved batch at a time. For a set of images replace `ep-01` with exactly the image targets from their quote and use that batch's cap and code.

```sh
python3 "$studio" render ep-01 --profile "$profile" --max-credits APPROVED_CAP --approval QUOTE_CODE
```

The wrapper rebuilds the request and verifies its quote and available balance. A changed input or price requires another quote. A ceiling applies to one command. Deduct any earlier charges from the project budget. The provider determines the final bill.

## Collect and review

Under `jobs/` each target has a local reservation. An interrupted wait can be resumed using its existing task ID. This command cannot start a new generation.

```sh
python3 "$studio" resume ep-01 --profile "$profile"
```

Check `refs/` for designs and `videos/ep-01.mp4` for the episode. Review playback, the character voices, mouth sync, contact with props and the final reaction. The media probe checks basic file properties. Record timecodes before deciding whether an edit or another take is needed.

| Problem | Next step |
| --- | --- |
| Missing model or price | Inspect the current Runway model catalog and profile access. Stop before spending. |
| Rejected script | Open `reports/ep-01.json`, repair the conflicting beat and rerun `check`. |
| Quote changed | Review the new inputs, account and rate. Obtain a fresh quote. |
| Reserved target without a task ID | Reconcile the project task list before doing anything billable. Keep the reservation. |
| Terminal failure | Review [task failure codes](https://docs.dev.runwayml.com/errors/task-failures/). A retake requires a fresh ID and approval. |

Keep personal material in the separate show folder. [More on recovery and privacy](../skills/runway-sitcom/references/runway.md)
