# Demonstrate MLClient on real environments

Show useful CLI work on the user's actual setup, narrating in their language.
Default to `local`. If it is missing or unusable, propose a concrete available
alternative; if configuration is missing, offer [setup](setup.md) and resume here.
Use the selected invocation consistently and never fabricate output.

## How to run it

Introduce each step in one sentence, run the real command, explain the result
briefly. If the host agent offers a terminal the user can see, run the demo
commands there, one command at a time, reading the real output; otherwise run
them through the shell tool and show the real output. Do not run one large
script and present it as an interactive demo.

Before step 1, inspect the nearest configuration, environment names, connection
bindings and project schema/modules with narrow read-only commands. Health and
version run against the environments actually discovered. Run each once and keep
per-environment errors instead of retrying. Detailed content examples use `local`
and its real REST connection.

## 1. Show environments

```sh
ml env show
ml env show -e local
```

Passwords stay masked.

## 2. Health, then cluster health where relevant

```sh
ml health -e local -e dev -e qa
```

Use the discovered names. For an environment with more than one host, also run
`ml health --cluster -e NAME`; if topology discovery is denied, say the host count
is unknown. Explain unhealthy versus unreachable. Do not start watch unless asked,
and then bound it.

## 3. Versions across the same environments

```sh
ml version -e local -e dev -e qa
```

Briefly explain any version differences.

## 4. URLs, then open QConsole

```sh
ml url -e local
ml url qc -e local --open
```

`ml url` without a target only displays URLs. `--open` opens the browser instead
of copying; if that fails, leave the user a usable link.

Optional: if the user wants to log in, offer to copy the password to the clipboard
just before opening QConsole, without ever echoing it:

```sh
ml env show -e local password --copy
```

Check that the copy succeeded (it can warn yet exit 0 without a clipboard
session) and never claim a copy that did not happen. If credentials are
per-server, copy the QConsole server's password (`ml env show -e local SERVER
password --copy`) rather than the root one; if that cannot be copied, say so. Do
not run anything that overwrites the clipboard before `ml url qc -e local --open`.
Never type credentials for the user.

## 5. A few eval examples, including multi-env

Inspect the REST server's content database with bounded read-only queries
(document presence and formats, collections, XML root names) and the project's
schema or fixtures before choosing examples. An empty database is a valid finding;
do not insert demo data.

```sh
ml eval -e local -x 'xdmp:database-name(xdmp:database())'
```

Then one or two short read-only queries suited to the data found. For a
comparison, propose one specific extra environment ("I'll compare local with dev.
Is dev OK?"), respecting an earlier choice:

```sh
ml eval -e local -e dev -x 'xdmp:estimate(fn:doc())'
```

This is an estimate per connected content database, not an exact count, and does
not prove both environments bind the same database; check the bindings. Bind
external values as variables and keep projections small.

## 6. One short invoke

```sh
ml invoke MODULE --var key=value -e local
```

Find an existing deployed XQuery/SJS module in the project, read what it does and
what variables it needs, and run one read-only call with real paths and arguments.
Explain that eval sends source while invoke runs installed code. If no suitable
module can be verified, say so and skip; do not install a module or pass eval
off as invoke.

## 7. Logs: single host, then all hosts plus regex

See [logs](logs.md). Choose a small recent interval in server wall-clock time.

```sh
ml logs -e local --host HOST --from START --to END
ml logs -e local --all-hosts --from START --to END --regex 'OBSERVED_PATTERN'
```

Use discovered values and a regex taken from real entries (escape literal
metacharacters). Mention the chronological merge and any missing-host footer. On
a single-node cluster, all-hosts is valid but shows one node; propose a cluster
if one is available. Empty logs are a real result; do not enable extra logging.

## 8. A short HTTP example last

```sh
ml http get /v1/config/indexes -e local --pretty
```

Or a small Manage response with `-c manage`. Explain the content-aware pretty
printing. Send only read-only requests, and keep HTTP last.

## Documentation and finish

Offer the matching docs page after the sequence or when asked, for example
[logs](https://monasticus.github.io/mlclient/dev/cli/logs/) (with a terminal
recording) or [eval](https://monasticus.github.io/mlclient/dev/cli/eval/); open it
if a browser tool exists, else give the link. Published docs can lag unreleased
source.

End with a short account of what worked and what was unavailable, then invite
[suggest](suggest.md) and [star](star.md): "Missing a CLI or Python feature? Use
suggest to prepare a proposal. If MLClient helped, use star to give the project a
GitHub star." Do not submit a suggestion or add a star as a side effect.
