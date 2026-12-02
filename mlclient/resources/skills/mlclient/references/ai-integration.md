# Install and update the skill

```sh
ml install skill codex
ml install skill codex claude
ml install skill claude --global
ml install skill cursor
ml install skill copilot --force
```

| Agent | Project skill | User skill (`--global`) |
| --- | --- | --- |
| Codex | `.agents/skills/mlclient` | `~/.agents/skills/mlclient` |
| Claude Code | `.claude/skills/mlclient` | `~/.claude/skills/mlclient` |
| Cursor | `.cursor/skills/mlclient` | `~/.cursor/skills/mlclient` |
| Copilot | `.github/skills/mlclient` | `~/.copilot/skills/mlclient` |

The skill ships in the standard package; installing the package writes no agent
files. Start a new agent session after installing or updating.

- Several agent names install all of them (repeats run once). All destinations are
  checked before anything is written. Without names the command asks for one
  agent; non-interactive calls require names.
- Interactive default: the single agent whose marker directory exists, otherwise
  Codex. Markers: `.agents/`, `.claude/`, `.cursor/`, `.github/skills/` (not
  `.github/` alone); with `--global`, home is inspected and `.copilot/` marks
  Copilot.
- Copilot also reads `.claude/skills/` and `.agents/skills/`, so a Claude Code or
  Codex installation already serves it.
- Output lists each written and removed file and the unchanged count. Identical
  files are not rewritten; changed files need `--force`.
- `.mlclient-files` in the skill directory lists what MLClient installed. `--force`
  replaces changed files and removes listed files the new version no longer
  bundles; files you added stay. Symbolic links below the project or home
  directory are refused.
- Put customizations in the project's own instructions, not inside the installed
  skill, if they must survive updates.

## Update

`ml self update` upgrades MLClient from its package index, then runs
`install skill AGENT --force` for every recorded installation. It refuses
editable, local, VCS and Poetry/uv project installs; see [setup](setup.md). It
finds installations through `~/.mlclient/ai-installations.json`, and for older
ones in user paths and the current and ancestor projects. It never installs a skill
that is not already present. After a source or project-managed upgrade run
`ml install skill AGENT --force` yourself.

## Use the installed skill

Invoke the skill through the host agent with `setup`, `demo`, `suggest` or `star`
as the first instruction, for example "use the MLClient skill with demo". These
are skill workflows, not shell commands (`ml demo` does not exist); invocation
syntax depends on the agent. A task without a mode gets ordinary MLClient help; a
bare invocation lists the four workflows.

See [setup](setup.md), [demo](demo.md), [suggest](suggest.md), [star](star.md).
