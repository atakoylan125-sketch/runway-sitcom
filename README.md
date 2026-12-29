# Sitcom Studio

**Turn one room and a disagreement into a recurring sitcom.** Created by [Ata Koylan](https://github.com/atakoylan125-sketch).

[![A cat confidently volunteers to catch a mouse, then leaps into the arms of his terrified roommate.](docs/media/reaction.gif)](docs/media/the-mouse.mp4)

[Watch the 22-second scene with sound](docs/media/the-mouse.mp4) · [Download the skill ZIP](https://github.com/atakoylan125-sketch/runway-sitcom/releases/latest/download/runway-sitcom.zip) · [Read a pilot](examples/seam-allowance/pilot.md)

Bring a photograph or start from scratch. This [Agent Skill](https://agentskills.io/specification) helps you design a cast, map a room, write a pilot and turn the script into timed shots. Three checks look for missing visual details, broken continuity and unconvincing reactions before you spend Runway credits.

The clip above comes from the original series that inspired the tool. Your show starts with your own people, place and comic premise. **The first writing session needs no Runway account.**

## Try it in your assistant

Choose one installation path. The repository and its downloads follow GitHub access permissions. If you received the portable ZIP directly, you can use it without cloning the repository.

| Assistant | Install | Start |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/plugin-marketplaces) | Enter `/plugin install sitcom --marketplace atakoylan125-sketch/runway-sitcom` in Claude Code. [Local alternatives](docs/install.md#claude-code) | `/sitcom:runway-sitcom` |
| [Claude on the web](https://support.claude.com/en/articles/12512180-use-skills-in-claude) | In [Plugins](https://claude.ai/plugins), use **Add → Upload plugin** and choose the [skill ZIP](https://github.com/atakoylan125-sketch/runway-sitcom/releases/latest/download/runway-sitcom.zip). | Ask Claude to use Sitcom Studio. |
| [Codex](https://developers.openai.com/codex/skills/) | From this repository run `python3 skills/runway-sitcom/scripts/install.py codex`. | `$runway-sitcom` |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | From this repository run `python3 skills/runway-sitcom/scripts/install.py gemini`. | Ask for Sitcom Studio. Check `/skills list`. |
| Other assistants | [Use the portable skill or paste the writing brief](docs/install.md#other-assistants). | Request a script and a handoff folder. |

[Full setup, one-command installs and updates](docs/install.md) · [Runway account and CLI setup](docs/production.md)

### Start a conversation

> I have no photos yet. Help me invent a workplace and three people who need each other. Pitch three pilots in the rhythm of a ’90s American sitcom. Make the last joke visual. Stop after the script.

Or bring your own material.

> Here are my barbershop and two character sheets. Write a 25-second pilot with dry humor and no laugh track. Keep the mirror and chairs fixed. Show me the script and credit estimate before filming.

English is the default for examples and staging. Talk to the assistant in your language and choose the spoken dialogue separately. A hosted chat can develop the show and hand it off. Rendering requires a machine with local file access, the Runway CLI and your authorized profile.

## How the joke gets on screen

| 1 · Establish the room | 2 · Make a promise | 3 · Break it |
| --- | --- | --- |
| ![Master shot with both roommates on a green couch](docs/media/room.jpg) | ![The cat leans forward, poised to hunt](docs/media/promise.jpg) | ![Both roommates recoil on the same couch](docs/media/reversal.jpg) |
| Fix the sofa, table, eyelines and escape route. | “Relax, Eddie. I was born for this.” | One squeak sends the hunter into the arms of the person he promised to protect. |

The three frames illustrate the workflow. The portable skill contains no footage or preset cast.

### Choose the comic rhythm

| Style | How the scene plays |
| --- | --- |
| [American ’90s multi-camera](skills/runway-sitcom/references/us90s.md) | Plant a promise, let a character break it, then hold the witness's reaction for the laugh. |
| Dry contemporary | Play the absurdity straight. Let the listener take an extra beat before answering. |
| Physical or silent | Establish a prop, a clear line of sight and a consequence the audience can follow with sound off. |

Choose the decade, language, camera format and audience laughter independently. Read [Night Rates](skills/runway-sitcom/assets/pilot/01.json), a two-person hotel farce, or [Seam Allowance](examples/seam-allowance/pilot.md), a family comedy in a Queens tailor shop.

### Three judges, one pass before filming

| Judge | Weak direction | A playable revision |
| --- | --- | --- |
| Prompt and framing | “Show the stain.” | “Hold two seconds on three blue streaks across the clerk's white right cuff.” |
| Story and continuity | “She finishes the call and whispers.” | “She taps End, lowers the phone to the counter, then whispers to her brother.” |
| Acting and motivation | “They panic.” | “At the squeak, he jerks both feet up and gasps. She recoils, eyes wide, still trembling on her next line.” |

The local checks inspect the timed prompt. The assistant also does a [creative review](skills/runway-sitcom/references/judges.md). Watch the rendered take to judge actual sync, continuity and comic timing.

## Try a pilot locally

From a fresh clone, run the following in a macOS or Linux shell with Python 3.10+. The example uses only the standard library. Choose an empty show folder outside the repository.

```sh
studio="$PWD/skills/runway-sitcom/scripts/studio.py"
python3 "$studio" init ../night-rates --demo
cd ../night-rates
python3 "$studio" design
python3 "$studio" check 01
```

Open `plans/ep-01.txt` to read the 23-second shooting prompt and `reports/ep-01.json` for the checks. The three `plans/ref-*.txt` files describe the room and cast. These commands create text files and spend zero credits.

## Starter · A familiar opening

Give the audience a second to recognize the building before the first joke. Match a window, awning or doorway to the room inside. Choose the lighting for each episode. Reuse a 3–5 second shot, title and sound cue across the season, or cut straight to the action.

> Use the tailor shop window as our opening. Start across the street, then move in on the green shade above the sewing machine. Keep the same storefront at night. Use my audio cue and let the last beat finish before anyone speaks.

The demo writes a night exterior for the motel. Try `python3 "$studio" starter 01` from the show folder to see both prompts. With a matching local plate, FFmpeg and ffprobe, `starter 01 --preview` makes an opening and `starter 01 --attach` creates a separate finished episode. Both edits run offline. [Starter setup and optional generation](skills/runway-sitcom/references/starter.md)

## What does filming cost?

An illustrative 720p pilot with two characters, one room and 23 seconds of HappyWan video costs **245 credits (US$2.45)** at the [Runway Dev rates](https://docs.dev.runwayml.com/guides/pricing/) used below. Supplying all three images brings the estimate to **230 credits (US$2.30)**.

| Item | Calculation | Credits |
| --- | --- | ---: |
| Gen-4 Image reference designs | 3 images × 5 | 15 |
| HappyWan video with image references | 23 seconds × 10 | 230 |

Estimate for one take, excluding any separately generated opening, before tax, without input video or retries. Model access and prices can change. [Set up Runway and quote your own episode](docs/production.md). Only `render` submits new generations. A credit ceiling applies to one command. The assistant tracks the remaining project budget across commands.

## For contributors

Run `python3 -B -m unittest discover -s tests` for local regression tests. They simulate the paid client. Build a clean upload ZIP with `python3 -B tools/package_skill.py`. [Project format](skills/runway-sitcom/references/format.md) · [Runway commands](skills/runway-sitcom/references/runway.md)

## Credits and license

Created by **[Ata Koylan](https://github.com/atakoylan125-sketch)**. The code, skill, documentation and example scripts are available under the [MIT License](LICENSE). Keep the copyright and permission notices with copies or substantial portions.

The video, GIF and stills in [docs/media](docs/media) are separate demonstration materials. They are excluded from the MIT grant. Contact the creator before reusing them. Bring your own authorized references to every production.
