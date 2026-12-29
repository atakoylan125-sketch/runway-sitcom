# Install Runway Sitcom Studio

You can use the writing workflow before setting up Runway. Choose one route for your assistant. All local scripts use Python 3.10+ and the standard library. Run commands in a terminal. The examples use a POSIX shell. On Windows with the Python launcher, use `py -3` in place of `python3`.

## Claude Code

In [Claude Code](https://code.claude.com/docs/en/plugin-marketplaces), install the plugin from its GitHub marketplace.

```text
/plugin install sitcom --marketplace atakoylan125-sketch/runway-sitcom
```

You can also install it directly from a terminal.

```sh
claude plugin install sitcom --marketplace atakoylan125-sketch/runway-sitcom
```

If your client uses the two-step flow, run the following. For a local checkout use the absolute repository path in the first command in place of the GitHub name. Private repositories require GitHub access.

```sh
claude plugin marketplace add atakoylan125-sketch/runway-sitcom
claude plugin install sitcom@ata-koylan
```

Run `claude plugin list`, open a fresh session and enter `/sitcom:runway-sitcom`. A standalone skill installed from the ZIP uses the shorter `/runway-sitcom` command. Choose one route to avoid duplicate entries.

## Claude web and Cowork

Download [runway-sitcom.zip](https://github.com/atakoylan125-sketch/runway-sitcom/releases/latest/download/runway-sitcom.zip) or use a copy shared directly by the author. Keep it zipped. The GitHub source archive contains the entire repository and has a different folder structure.

In [Claude Plugins](https://claude.ai/plugins), choose **Add → Upload plugin**, select the skill ZIP and enable it. Ask Claude to use Runway Sitcom Studio in a fresh conversation. If the upload option is missing, check your workspace's skill and code execution settings. See [Anthropic's upload instructions](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

For a local handoff ask for `series.json`, `episodes/01.json` and a reference filename list. Create a new show directory on the machine that will render the scene. Copy in those files, run the [local checks](production.md#check-the-project), then request a quote there. Keep API keys out of chat and project archives.

## Codex and Gemini CLI

If you already have the ZIP, extract it. From the folder **containing** `runway-sitcom/` run the command for your assistant.

```sh
python3 runway-sitcom/scripts/install.py codex
```

```sh
python3 runway-sitcom/scripts/install.py gemini
```

Alternatively, use one of these commands from a parent folder with no existing `runway-sitcom` checkout. Install [GitHub CLI](https://cli.github.com/) and authenticate with an account that has repository access first.

```sh
gh repo clone atakoylan125-sketch/runway-sitcom && python3 runway-sitcom/skills/runway-sitcom/scripts/install.py codex
```

```sh
gh repo clone atakoylan125-sketch/runway-sitcom && python3 runway-sitcom/skills/runway-sitcom/scripts/install.py gemini
```

With a local clone, run the corresponding command from the repository root.

| Assistant | Local command | Discovery |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `python3 skills/runway-sitcom/scripts/install.py codex` | Open a fresh conversation and type `$runway-sitcom`. |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `python3 skills/runway-sitcom/scripts/install.py gemini` | Use `/skills list`, then request Runway Sitcom Studio by name. |
| [Claude Code, standalone](https://code.claude.com/docs/en/skills) | `python3 skills/runway-sitcom/scripts/install.py claude` | Start a fresh session and use `/runway-sitcom`. |

The installer prints the exact destination. New Codex installs use `~/.agents/skills` and preserve the location of an existing Codex copy. Gemini CLI uses `~/.gemini/skills` or reuses the shared `~/.agents/skills` copy. Standalone Claude Code uses `~/.claude/skills`. Other agents may discover shared skills.

### Updates

For a standalone skill, obtain the new release and run the same installer with `--update`. It saves the previous copy under `skill-backups` next to the skills directory. Keep show projects separate. For a Claude Code plugin use the plugin manager to update `sitcom@ata-koylan`.

## Other assistants

For clients that support [Agent Skills](https://agentskills.io/specification), install the complete `runway-sitcom/` directory in the client's documented skill location. Confirm that `SKILL.md` is directly inside that folder. The package includes its scripts, examples, license and reference guides.

For a text-only assistant, attach [SKILL.md](../skills/runway-sitcom/SKILL.md), the [project format](../skills/runway-sitcom/references/format.md), [judge instructions](../skills/runway-sitcom/references/judges.md) and the [pilot files](../skills/runway-sitcom/assets/pilot). Include the [’90s writing guide](../skills/runway-sitcom/references/us90s.md) if desired. Start with this brief.

> Use the supplied Runway Sitcom Studio instructions. Help me choose a cast, room and recurring conflict. Pitch three episodes and wait for my pick. Then write a timed script and export a show bible and episode JSON. Tell me which checks were manual. I will use the local scripts for executable checks and rendering.

Assistants vary in their access to files and terminals. Without execution support, keep the session in writing mode and validate on a local machine before any spending.
