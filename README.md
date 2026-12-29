# Runway Sitcom Studio

**Start with one room and two people who both think they're right.**

A Codex skill for making an original recurring sitcom through the Runway CLI. Bring your cast and set, supply just a photograph, or build the whole show in conversation. The writing and checks work offline. No Runway credits are needed to try the pilot.

> **Len** · If my mother calls, I'm not here.
>
> **Jo** · Of course.
>
> *The desk phone rings. Jo answers.*
>
> **Jo** · No, Mrs. Reed. He's not here.
>
> *She covers the mouthpiece and turns to Len.*
>
> **Jo** · Did you eat?
>
> **Len** · I had a sandwich.
>
> *Jo uncovers the mouthpiece.*
>
> **Jo** · He says he had a sandwich.

[Read the full 23-second hotel pilot](skills/runway-sitcom/assets/pilot/01.json) · [Explore a three-person Turkish pilot](examples/dikis-payi/pilot.md) · [See the writing guide](skills/runway-sitcom/references/us90s.md)

## Try it in Codex

Copy the [runway-sitcom folder](skills/runway-sitcom) to your Codex skills directory. From the root of this clone on macOS or Linux, the following installs a fresh copy and leaves an existing installation alone.

```sh
dest="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$dest"
test -e "$dest/runway-sitcom" || cp -R skills/runway-sitcom "$dest/"
```

Open a fresh Codex conversation in a separate workspace and try one of these.

> $runway-sitcom I have no pictures yet. Help me invent a cast and a recurring room. Give me three pilot ideas in the rhythm of a ’90s American sitcom. Keep it offline.

> $runway-sitcom I have a photo of my barbershop and two character sheets. Write a 25-second deadpan pilot with no audience laughter. Check every shot and wait before spending credits.

### Türkçe başlangıç

> $runway-sitcom Elimde hiç görsel yok. Önce karakterlerimi ve mekânımı beraber tasarlayalım. 90’lar Amerikan sitcom ritminde üç fikir öner. Diyaloglar Türkçe olsun. Önce senaryoya bakalım.

Komedi tarzı, dönem, diyalog dili ve seyirci kahkahası ayrı seçilebilir. [Dikiş Payı](examples/dikis-payi/series.json) bugünün İstanbul’unda geçiyor. Aile terzisinde patron veresiye isteyene ne yapılacağını anlatıyor. İlk uygulama kendi üstünde.

## How a scene gets made

| Stage | Output |
| --- | --- |
| Develop | A repeatable premise, distinct character wants, casting sheets and an empty master shot |
| Write | A playable script, timed camera coverage, exact dialogue and an optional American ’90s comedy pass |
| Check | Three local judges for visual evidence, cause and effect, and character reactions |
| Prepare | Runway CLI schema preview, ordered reference files and a live credit quote |
| Film | Approved Gen-4 Image designs and HappyWan 720p episodes, each tracked with a resumable task record |

The checks test what the prompt actually says. Review the final performance, continuity, sound and timing by watching the result. Character consistency and comic timing still depend on the generated take.

## Run the offline example

Use Python 3.10+ with its standard library. Run from the root of this repository. Choose a fresh folder for the example.

```sh
studio="$PWD/skills/runway-sitcom/scripts/studio.py"
python3 "$studio" init ../night-rates --demo
cd ../night-rates
python3 "$studio" design
python3 "$studio" check 01
```

Read `plans/ep-01.txt` and `reports/ep-01.json` in the show folder. To try the Turkish example, copy the `series.json` and `episodes/` from `examples/dikis-payi` into a fresh blank project created with `init`, then run `design` and `check 01` there.

## Production and privacy

Media work additionally requires the [official Runway CLI](https://github.com/runwayml/cli), a local Runway Dev profile with credits and `ffprobe`. Availability and prices depend on the live model catalog. [Production instructions](skills/runway-sitcom/references/runway.md) cover quoting, approved batches and resuming an interrupted download.

Only `render` submits new generations. It rechecks pricing, validates the quote code, checks the credit ceiling and reserves each target before submission. A quote is an estimate. Keep personal media, profiles, project ledgers and credentials outside this repo. Send only references you have permission to use.

## Tests

Run `python3 -B -m unittest discover -s tests` from the repository root. The regression suite uses a simulated Runway client. No credentials, uploads or billable calls are involved.
