# Command line interface

Use `ml` to inspect an environment, evaluate code, work with logs or send a raw
HTTP request. Every command has `--help`; use `-vv` for diagnostic logs.

## Connect a project

For a new project, run `ml env init` and review the generated connection settings.
For an ml-gradle project, import the properties already present:

```sh
ml env init --from-gradle=dev
ml version -e dev
```

This merges `gradle.properties` and `gradle-dev.properties`. It reads configuration;
it does not run Gradle or deploy the project.

For a running server, discovery can populate connections from its App Servers:

```sh
ml env init local --from-host=localhost:8002 --interactive
ml env show
```

Supply the host's credentials when prompted. Discovery uses the Manage API and
needs permission to read server configuration. One environment can contain many
App Server entries; review the discovered identifiers before using them.
See [env init](env/init.md) for discovery filters and configuration details.

Manage the configuration files with the [env commands](env/index.md):

```sh
ml env list
ml env copy local dev
ml env edit dev
ml env compare local dev
ml env remove dev
```

These commands work on local files; they do not deploy or change a MarkLogic
server. Removal asks for confirmation.

## Run everyday commands

```sh
ml eval -x '"Hello World!"'
ml invoke /ext/report.xqy
ml http get /v1/documents uri=/example.json
ml sample order
ml logs -s 8002
ml log-level
ml url qc
ml health
ml version
```

The `local` environment is the default. Use `-e dev` for another environment.
`eval`, `invoke` and `sample` pretty-print XML and JSON with two-space indentation;
pass `--no-pretty` to keep the original formatting. `http` prints the original
body by default; use `--pretty` to format it.
A connection selector chooses where the request is sent; an operation target
chooses what the server acts on. The distinction is explained below and on each
command page.

## Compare environments

Repeat `-e` with `eval`, `invoke`, `http`, `sample`, `health`, `version` or `url`:

```sh
ml health -e dev -e test
ml version -e dev -e test
```

Request commands run concurrently and show a result column per environment.
Any failed environment gives exit status 1; successful peers remain visible.
Explicit names replace `local` and repeated names are used once.

## Find a command

| Task | Command |
| --- | --- |
| Upgrade MLClient and installed skills | [`ml self update`](self/update.md) |
| Install AI knowledge | [`ml install skill`](install/skill.md) |
| Create or inspect project configuration | [`ml env`](env/index.md), with [`init`](env/init.md) and [`show`](env/show.md) |
| Run XQuery or JavaScript | [`ml eval`](eval.md) |
| Run a module installed in MarkLogic | [`ml invoke`](invoke.md) |
| Send an HTTP request | [`ml http`](http.md) |
| Inspect sample XML or JSON content | [`ml sample`](sample.md) |
| Read server logs | [`ml logs`](logs.md) |
| Inspect or change a log level | [`ml log-level`](log-level.md) |
| Inspect or change diagnostic trace events | [`ml trace-events`](trace-events.md) |
| Print, copy or open a browser URL | [`ml url`](url.md) |
| Check server health, once or continuously | [`ml health`](health.md) |
| Read the MarkLogic version | [`ml version`](version.md) |

Use `ml` or `ml --help` to list the commands and global options, and
`ml env init --help` (or another command) for its arguments. The pages above explain workflows, defaults and examples.

## Connection and target selection

`http`, `eval`, `invoke`, `sample`, `version`, `log-level` and `trace-events` use `-c / --connection` to select a configured connection identifier or a TCP port. A numeric port changes the default REST connection's port and retains its other settings.

`logs -s / --server` selects whose logs to read by an environment identifier or port. `log-level -s / --server` instead takes the actual App Server name in MarkLogic. It does not select the connection used for the request.

Server commands default to the `local` environment; `-e / --environment` selects another environment.

`-e / --environment`, `-c / --connection` and `-d / --database` mean the same in every command that takes them, including `env show -e`. Other short flags are specific to their command.



## Output streams

In a terminal, requests show a waiting indicator on stderr. When waiting ends,
the blue request label stays in place with three solid dots and a separated
time, for example `●●● Request to http://localhost:8000 | Elapsed: 0.800 s`,
before the result or error. Redirected stderr,
`--no-ansi` and quiet mode suppress the indicator and timing line.

stdout carries only the command's result: eval and invoke results, the response
body of `http`, the MarkLogic log lines of `logs`, and so on. Everything about
the tool itself goes to stderr: warnings and errors. A result can be redirected or piped without extra lines:

```bash
ml eval -x 'fn:current-dateTime()' > now.txt
ml http get /v1/documents uri=/orders/1.json | jq .
```

## Global options

These options apply to every command. Command-specific flags are described on
the corresponding command page.

### `--help`, `-h`

Display help for a command, for example `ml env init --help`. Alone, `ml --help`
lists the commands, like `ml`.

### `--version`, `-V`

Print the MLClient package version. Use [`ml version`](version.md) for the
MarkLogic Server version.

### `--quiet`, `-q`

Suppress command output.

### `--verbose`, `-v`

Increase verbosity; repeat as `-vv` or `-vvv` for more detail. `-v` also prints on
stderr which App Server a request is sent to.

### `--ansi` and `--no-ansi`

Force or disable terminal styling. Disabling ANSI also prevents in-place
repainting in [`ml health`](health.md).

### `--no-interaction`, `-n`

Do not prompt for input. Supply the required values explicitly when scripting.
