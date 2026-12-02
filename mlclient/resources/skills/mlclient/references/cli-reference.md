# CLI reference

The installed help is authoritative for arguments, aliases and defaults:

```sh
ml --help
ml help eval
ml logs --help
```

| Command | Operations |
| --- | --- |
| `env` | `list`, `show`, `init`, `edit`, `copy`, `compare`, `remove` |
| `eval`, `invoke`, `sample` | Run XQuery or JavaScript (inline or file); run an installed module; sample document structure |
| `http`, `url` | Generic request; browser URLs |
| `health`, `version`, `logs`, `log-level`, `trace-events` | Monitoring and diagnostics |
| `self update` | Upgrade the package and refresh installed skills |
| `install skill` | Install this skill for `codex`, `claude`, `cursor` or `copilot` |

- `eval`, `invoke` and `sample` pretty-print by default (`--no-pretty` to
  disable); `http` prints the original response (`--pretty` to format).
- Repeat `-e` for `eval`, `invoke`, `http`, `sample`, `url`, `version` and
  `health`; see [multiple environments](python-cli.md#multiple-cli-environments).
  `logs`, `log-level` and `trace-events` take one `-e`.
- `ml health --cluster` checks every host; add `--watch -i 1 -o --lines 5` for a
  compact live view. See [administration](administration.md).
- Which command for which task: [use cases](use-cases.md). Log examples and
  limits: [logs](logs.md).
