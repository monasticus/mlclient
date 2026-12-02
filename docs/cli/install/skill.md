# install skill

Copy MLClient's skill, references and templates into a coding agent's skill
directory. This works with the standard package, without optional extras.

```sh
ml install skill codex
ml install skill codex claude
ml install skill claude --global
ml install skill cursor
ml install skill copilot --force
```

The command reports each written or removed file and how many were unchanged.
It checks all destinations before writing, refuses symbolic links inside the
project or home directory (a symlinked home or project directory itself is
fine), and retains unrelated files. Reinstalling an identical skill does not
rewrite it. After upgrading MLClient, use `--force` to replace the previous
bundled files. Start a new agent session afterwards.

The skill directory holds `.mlclient-files`, the list of files MLClient installed
there. With `--force`, a listed file that the new version no longer bundles is
removed; files you added yourself are never listed and stay. New files get the
default permissions of your umask.

## Arguments

### `agent`

Optional. One or more of `codex`, `claude`, `cursor`, `copilot`, separated by
spaces. Repeated names install once. Omit to choose a single agent interactively;
noninteractive use requires at least one name. All selected destinations are
checked for conflicts before any skill files are written.

The interactive menu always asks for one choice. If exactly one recognized
directory exists in the installation root, its agent is the default: press
Enter to accept it or choose another. Detection uses `.agents/`, `.claude/`,
`.cursor/` and `.github/skills/`; `.github/` alone does not identify Copilot.
With `--global`, detection uses your home directory and `.copilot/` for Copilot.
When none or several match, Codex remains the default.

`claude` means Claude Code, `copilot` means GitHub Copilot (`.github/skills/`
in a project, `~/.copilot/skills/` for your user). Copilot also reads
`.claude/skills/` and `.agents/skills/`, so a Claude Code or Codex installation
already serves it; installing for Copilot as well gives it two copies.

## Options

### `--global`, `-g`

Install into your home directory rather than the current project's directory.
See [AI agents](../../ai-agents.md) for each destination.

### `--force`, `-f`

Replace changed MLClient files and remove the ones the new version no longer
bundles. Unrelated skill directories and files you added inside the destination
are retained. The skill should be customized in the
project's own instructions rather than edited in place if updates must preserve it.
