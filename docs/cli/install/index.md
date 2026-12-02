# install skill

Install the bundled MLClient skill for a coding agent:

```sh
ml install skill codex claude
ml install skill claude
```

See [skill installation](skill.md) and [AI agents](../../ai-agents.md).
Successful installations record their destinations in
`~/.mlclient/ai-installations.json` so [`ml self update`](../self/update.md) can refresh
them after upgrading the package.
