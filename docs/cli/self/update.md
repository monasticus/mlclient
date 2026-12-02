# self update

Upgrade the running MLClient release from its package index, then refresh previously
installed agent skills using the upgraded package.

```sh
ml self update
```

The command uses pipx or uv for their managed tool environments, and pip in the
running Python environment otherwise. An environment without pip can use uv.
Managed tools retain their installation settings, including version constraints,
and every package manager uses its own index configuration, so a private mirror
set in `pip.conf` or uv settings keeps working. The last line reports the old and
new version, or that the installed release is already the latest.

Self-update only upgrades a release installed from a package index. It stops
before running anything when that upgrade would replace or bypass how MLClient
was installed:

| Installation | What to do instead |
| --- | --- |
| Editable install of a checkout | Update the checkout |
| Local directory, archive or VCS URL | Reinstall from that source |
| Dependency of a Poetry project | `poetry update mlclient` |
| Dependency of a uv project (`uv.lock`) | `uv lock --upgrade-package mlclient` and `uv sync` |

Then refresh the skills with [`ml install skill AGENT --force`](../install/skill.md).

`install skill` records successful installation destinations
in `~/.mlclient/ai-installations.json`. Self-update checks those destinations,
including other projects, and also looks for skills in the current project,
its ancestors and your home directory, which finds installations missing from
the record.
It skips removed skills and does not search every directory on disk.

The plan lists the package-manager command and integration destinations.
Refresh installers report individual file changes. Skill refresh replaces bundled
files; keep local additions in separate files.

A package upgrade failure leaves agent files untouched. A later integration
failure reports a partial update and returns a nonzero status; correct the
reported issue and rerun the command. Restart the agent or start a new session
after completion. The command does not edit project dependency/lock files.

Package-manager references: [pipx upgrades](https://pipx.pypa.io/stable/reference/cli.html#pipx-upgrade)
and [uv tool upgrades](https://docs.astral.sh/uv/concepts/tools/#upgrading-tools).
