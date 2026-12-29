# Install Sitcom Studio

You can use the writing workflow before setting up Runway. Choose one route for your assistant. All local scripts use Python 3.10+ and the standard library. Run commands in a terminal. The examples use a POSIX shell. On Windows with the Python launcher, use `py -3` in place of `python3`.

## Claude Code

From a terminal, add the [marketplace](https://code.claude.com/docs/en/plugin-marketplaces) and install the plugin. For a local checkout, substitute the absolute path to the repository in the first command.

```sh
claude plugin marketplace add atakoylan125-sketch/sitcom-studio
claude plugin install sitcom-studio@ata-koylan
claude plugin list
```

Start a fresh session and look up Sitcom Studio in `/skills`. The plugin command is `/sitcom-studio:sitcom-studio` using [Claude Code’s plugin namespace](https://code.claude.com/docs/en/skills). A standalone skill installed from the ZIP uses `/sitcom-studio`. Choose one route to avoid duplicate entries.

## Claude web and Cowork

Download [sitcom-studio.zip](https://github.com/atakoylan125-sketch/sitcom-studio/releases/latest/download/sitcom-studio.zip) or use a copy shared directly by the author. Keep it zipped. The GitHub source archive contains the entire repository and has a different folder structure.

In [Claude Plugins](https://claude.ai/plugins), choose **Add → Upload plugin**, select the skill ZIP and enable it. Ask Claude to use Sitcom Studio in a fresh conversation. If the upload option is missing, check your workspace's skill and code execution settings. See [Anthropic's upload instructions](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

For a local handoff ask for `series.json`, `episodes/01.json` and a reference filename list. Create a new show directory on the machine that will render the scene. Copy in those files, run the [local checks](production.md#check-the-project), then request a quote there. Keep API keys out of chat and project archives.

## Codex and Gemini CLI

If you already have the ZIP, extract it. From the folder **containing** `sitcom-studio/` run the command for your assistant.

```sh
python3 sitcom-studio/scripts/install.py codex
```

```sh
python3 sitcom-studio/scripts/install.py gemini
```

Alternatively, use one of these commands from a parent folder with no existing `sitcom-studio` checkout. Install [GitHub CLI](https://cli.github.com/) and authenticate with an account that has repository access first.

```sh
gh repo clone atakoylan125-sketch/sitcom-studio && python3 sitcom-studio/skills/sitcom-studio/scripts/install.py codex
```

```sh
gh repo clone atakoylan125-sketch/sitcom-studio && python3 sitcom-studio/skills/sitcom-studio/scripts/install.py gemini
```

With a local clone, run the corresponding command from the repository root.

| Assistant | Local command | Discovery |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `python3 skills/sitcom-studio/scripts/install.py codex` | Open a fresh conversation and type `$sitcom-studio`. |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `python3 skills/sitcom-studio/scripts/install.py gemini` | Use `/skills list`, then request Sitcom Studio by name. |
| [Claude Code, standalone](https://code.claude.com/docs/en/skills) | `python3 skills/sitcom-studio/scripts/install.py claude` | Start a fresh session and use `/sitcom-studio`. |

The installer prints the exact destination. New Codex installs use `~/.agents/skills` and preserve the location of an existing Codex copy. Gemini CLI uses `~/.gemini/skills` or reuses the shared `~/.agents/skills` copy. Standalone Claude Code uses `~/.claude/skills`. Other agents may discover shared skills.

### Updates

From a fresh checkout, use the command below to update a standalone Codex installation, including a version 1 copy. Substitute `gemini` or `claude` for the other standalone installations. The installer moves the previous copy into `skill-backups` before activating the new folder. Keep show projects separate.

```sh
python3 skills/sitcom-studio/scripts/install.py codex --update
```

Restart the assistant and use the new skill name. For an existing Git checkout, update its remote with `git remote set-url origin https://github.com/atakoylan125-sketch/sitcom-studio.git`. For the Claude Code plugin, refresh the marketplace with `claude plugin marketplace update ata-koylan`, install `sitcom-studio@ata-koylan` and disable the earlier plugin after confirming the new one loads.

## Other assistants

For clients that support [Agent Skills](https://agentskills.io/specification), install the complete `sitcom-studio/` directory in the client's documented skill location. Confirm that `SKILL.md` is directly inside that folder. The package includes its scripts, examples, license and reference guides.

For a text-only assistant, attach [SKILL.md](../skills/sitcom-studio/SKILL.md), the [project format](../skills/sitcom-studio/references/format.md), [judge instructions](../skills/sitcom-studio/references/judges.md) and the [pilot files](../skills/sitcom-studio/assets/pilot). Include the [’90s writing guide](../skills/sitcom-studio/references/us90s.md) if desired. Start with this brief.

> Use the supplied Sitcom Studio instructions. Help me choose a cast, room and recurring conflict. Pitch three episodes and wait for my pick. Then write a timed script and export a show bible and episode JSON. Tell me which checks were manual. I will use the local scripts for executable checks and rendering.

Assistants vary in their access to files and terminals. Without execution support, keep the session in writing mode and validate on a local machine before any spending.
