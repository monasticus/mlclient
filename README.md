<p align="center">
  <a href="#gh-light-mode-only"><img alt="MLClient logo" src="docs/assets/branding/wordmark-black.svg" width="200"></a>
  <a href="#gh-dark-mode-only"><img alt="MLClient logo" src="docs/assets/branding/wordmark-white.svg" width="200"></a>
</p>

[![License](https://img.shields.io/github/license/monasticus/mlclient?label=License&style=plastic)](https://github.com/monasticus/mlclient/blob/main/LICENSE)
[![Version](https://img.shields.io/pypi/v/mlclient?color=blue&label=PyPI&style=plastic)](https://pypi.org/project/mlclient/)
[![Python](https://img.shields.io/pypi/pyversions/mlclient?logo=python&label=Python&style=plastic)](https://www.python.org/)
[![Documentation](https://img.shields.io/badge/docs-Material-blue)](https://monasticus.github.io/mlclient/)
[![Build](https://img.shields.io/github/actions/workflow/status/monasticus/mlclient/unit-test.yml?label=Test%20MLClient&style=plastic)](https://github.com/monasticus/mlclient/actions/workflows/unit-test.yml?query=branch%3Amain)
[![Code Coverage](https://img.shields.io/badge/Code%20Coverage-100.00%25-brightgreen?style=plastic)](https://github.com/monasticus/mlclient/actions/workflows/coverage-badge.yml?query=branch%3Amain)

# MLClient

A Python client and command-line interface for MarkLogic Server. Use parsed
Python values for everyday work, resource wrappers for explicit REST operations,
or raw HTTP for custom application endpoints. Sync and async clients share the
same approach to configuration and connection management.

## Install and connect

```sh
pip install mlclient
```

Python 3.10–3.14 is supported. You need a running MarkLogic REST App Server and
credentials authorized for the operation. Defaults are `http://localhost:8000`,
Digest auth and `admin` / `admin`.

```python
from mlclient import MLClient

with MLClient() as ml:
    print(ml.eval.xquery('"Hello World!"'))  # Hello World!
```

Start with the [quickstart](https://monasticus.github.io/mlclient/latest/quickstart/)
for async usage and the next steps.

## Choose your level of control

```python
# Alternatives for reading an existing document, inside a client context:
document = ml.documents.read("/example.json")
response = ml.rest.documents.get(uri="/example.json")
response = ml.http.get("/v1/documents", params={"uri": "/example.json"})
```

- Services for documents, search, eval, invoke, REST extensions and transactions, with composable queries.
- REST, Manage and Admin APIs with explicit routing and raw responses.
- HTTP/HTTPS, TLS client certificates, Cloud and configurable authentication.
- Runtime retry, timeout and pool limits; independent auxiliary connections.
- Public extension points for your application's endpoints and services.

See the [Python guide](https://monasticus.github.io/mlclient/latest/guides/clients/)
and [connection options](https://monasticus.github.io/mlclient/latest/advanced/connections/).
Supported wrappers are listed in the generated reference; full REST coverage is
an ongoing goal.

## Use the CLI

### Initialize and evaluate code

Create a local environment, run XQuery, then get the current date and time
with JavaScript.

![Initialize an environment, evaluate XQuery and get the current date and time with JavaScript](docs/assets/gifs/env-init-eval.gif)

### Send HTTP requests

Read XML and JSON responses as returned by the server, then format them with `--pretty`.

![Retrieve XML and Manage API JSON, then recall each command and add --pretty](docs/assets/gifs/http-pretty.gif)

### Read logs across a cluster

Select an application server by name, then merge filtered logs from three
hosts using its port.
These are server-generated logs from requests to a demo bookstore application.

![Read application logs by name, then merge logs from three cluster nodes by port](docs/assets/gifs/cluster-logs.gif)

### Check a server and open QConsole

Import Gradle settings, check health and version, then open Query Console.

![Import dev settings, check health and MarkLogic 12 version, then open QConsole](docs/assets/gifs/gradle-health-version-url.gif)

### More examples

```sh
ml env init                               # Create and review project configuration
ml env list                               # List environments
ml env show                               # Inspect the local environment
ml env copy local dev                     # Copy a configuration
ml env edit dev                           # Edit it locally
ml env compare local dev                  # Compare inherited settings
ml env remove dev                         # Remove it after confirmation
ml eval -x '"Hello World!"'               # Evaluate code
ml invoke /ext/report.xqy                 # Invoke an installed module
ml http get /v1/documents uri=/doc.json   # Send a raw request
ml sample order                           # Inspect sample XML content
ml logs -s 8002                           # Read a server's logs
ml logs --all-hosts --regex 'Forest M.*'  # Merge error logs across the cluster
ml log-level                              # Inspect the group log level
ml trace-events                           # Inspect the group's trace events
ml url qc                                 # Print and copy the QConsole URL
ml health                                 # Check HealthCheck readiness
ml version                                # Read the server version
ml install skill claude                   # Teach a coding agent MLClient
ml self update                            # Upgrade MLClient and its skills
```

You can import an ml-gradle configuration or discover App Servers from a host.
Store multiple connections in one environment and select one with
`-c/--connection` where supported. `logs -s/--server` selects logs by identifier
or port; `log-level -s/--server` selects an actual MarkLogic App Server name.
`eval`, `invoke`, `http` and `sample` pretty-print XML and JSON with two-space indentation.
Use `--no-pretty` to keep the original formatting.

Repeat `-e` to compare environments with `eval`, `invoke`, `http`, `sample`, `health`,
`version` or `url`, for example `ml health -e dev -e test`.

Read the [CLI guide](https://monasticus.github.io/mlclient/latest/cli/).

## Use it from a coding agent

```sh
ml install skill claude    # or codex, cursor, copilot
```

The installed skill teaches the agent the CLI and Python API, correct sync and
async usage, and which MLClient method covers each MarkLogic REST endpoint.
`ml self update` upgrades MLClient and refreshes installed skills. See
[AI agents](https://monasticus.github.io/mlclient/latest/ai-agents/).

## Background and stability

I started MLClient roughly eight months before the
[MarkLogic Python Client](https://github.com/marklogic/marklogic-python-client),
initially unaware of that project. After a break, I continued to offer another
approach, particularly for async code, layered APIs and CLI workflows. If the
requests-based MarkLogic client fits your needs, it is also worth considering.
More background and future directions are in the
[project notes](https://monasticus.github.io/mlclient/latest/community/about/).

Starting with 1.0.0, stable public APIs and CLI commands follow SemVer.
`mlclient.jobs` remains explicitly experimental and may change in minor releases.
See the [stability policy](https://monasticus.github.io/mlclient/latest/community/stability/)
and [release notes](https://github.com/monasticus/mlclient/releases).

MLClient is independently maintained and licensed under MIT. It is not affiliated
with or endorsed by Progress Software Corporation; MarkLogic is a trademark of
Progress Software Corporation. Contributions are welcome: see
[CONTRIBUTING.md](CONTRIBUTING.md).
