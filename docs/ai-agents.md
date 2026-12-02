# AI agents

MLClient ships a skill for coding agents. Once installed, your agent knows the
`ml` CLI and the Python API: which command or method fits a task, how to
configure connections, how to write correct synchronous and asynchronous code,
and which MLClient method covers each MarkLogic REST endpoint.

```sh
ml install skill claude
```

Start a new agent session afterwards, then ask for MarkLogic work as usual, for
example "show the errors in the dev logs from the last hour" or "write an async
script that exports the orders collection with metadata".

## Choose the agent

| Agent | `ml install skill ...` | Project directory | With `--global` |
| --- | --- | --- | --- |
| Claude Code | `claude` | `.claude/skills/mlclient` | `~/.claude/skills/mlclient` |
| Codex | `codex` | `.agents/skills/mlclient` | `~/.agents/skills/mlclient` |
| Cursor | `cursor` | `.cursor/skills/mlclient` | `~/.cursor/skills/mlclient` |
| GitHub Copilot | `copilot` | `.github/skills/mlclient` | `~/.copilot/skills/mlclient` |

Install for several agents at once with `ml install skill claude codex`. Without
a name, the command asks, suggesting the agent whose directory it finds.
Copilot also reads `.claude/skills/` and `.agents/skills/`, so a Claude Code or
Codex installation already serves it.

A project installation can be committed so the whole team gets it; `--global`
installs it for you in every project. See [`ml install skill`](cli/install/skill.md)
for conflicts, `--force` and what the command reports.

## What the agent learns

- Choosing the highest-level fit: a CLI command, a service such as
  `ml.documents` or `ml.search`, a named REST wrapper, or raw HTTP.
- Environments and connections: discovery of `.mlclient`, credentials, TLS,
  retry, timeouts and pool limits.
- Documents, metadata, transactions, search and query builders, logs,
  health and administration, REST extensions and custom application clients.
- Async workflows with bounded concurrency and clean cancellation, plus
  ready-to-adapt templates.
- For MarkLogic 10, 11 and 12, an index of every REST endpoint with the
  MLClient method covering it and a link to its MarkLogic documentation page.

The agent reads only the part it needs for the task and checks the installed
library when a signature differs from the skill.

## Workflows

Ask your agent to use the MLClient skill with one of these words first. How you
invoke a skill depends on the agent.

| Word | What the agent does |
| --- | --- |
| `setup` | Installs MLClient and prepares connection environments, for example from ml-gradle properties. |
| `demo` | Walks through the CLI on your real environments, one command at a time. |
| `suggest` | Drafts a feature proposal for MLClient and publishes it only after you approve the text. |
| `star` | Stars the MLClient repository on GitHub with your account. |

These are agent workflows, not `ml` commands.

## Keep it up to date

The skill belongs to the installed MLClient version. After upgrading a release
installed with pip, pipx or uv, refresh every installed skill with one command:

```sh
ml self update
```

It upgrades MLClient, then reinstalls the skills it recorded. For a source
checkout or a project dependency, update MLClient the usual way and run
`ml install skill AGENT --force`. See [`ml self update`](cli/self/update.md).
