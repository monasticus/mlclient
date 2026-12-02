<div class="mlclient-home-logo">
  <img src="assets/branding/wordmark-black.svg#only-light" alt="MLClient logo" width="260">
  <img src="assets/branding/wordmark-white.svg#only-dark" alt="MLClient logo" width="260">
</div>

# MLClient

Python client and CLI for MarkLogic Server.

Start with a query or a document operation, then choose how much control your
application needs.

## Start here

```sh
pip install mlclient
```

```python
from mlclient import MLClient

with MLClient() as ml:
    print(ml.eval.xquery('"Hello World!"'))  # Hello World!
```

This uses the local REST server at `http://localhost:8000` with Digest auth
and `admin` / `admin` credentials. The [quickstart](quickstart.md) explains prerequisites, different
hosts, async usage and CLI setup.

## One library, several ways to work

| Interface | Purpose |
| --- | --- |
| Python API | Connect to MarkLogic, administer servers and work with data from Python scripts, services and custom tools. |
| CLI | Access connection, administration and development tools from the terminal or shell scripts. |
| AI agents | Teach your coding agent MLClient and MarkLogic's REST API with `ml install skill`. |

[The Python guide](guides/clients.md) helps choose between `ml.documents`,
`ml.rest.documents` and `ml.http`. [The CLI guide](cli/index.md) gets a project
connected without writing Python. [Recipes](recipes.md) show metadata cleanup,
concurrent evaluations and a custom application API. [AI agents](ai-agents.md)
installs MLClient knowledge for Claude Code, Codex, Cursor or GitHub Copilot.
Repeat `-e` to compare environments with `eval`, `invoke`, `http`, `sample`, `health`,
`version` or `url`, for example `ml health -e dev -e test`.

CLI `eval`, `invoke`, `http` and `sample` pretty-print XML and JSON with two-space indentation;
`--no-pretty` keeps the original formatting.

## From simple usage to application-specific control

Use [environments](guides/environments.md) to share connection settings across scripts and
commands. Configure [authentication and TLS](advanced/connections.md), then
add HTTP retry, timeout and pool limits where the application needs them.
Manage, Admin and your custom App Servers can have independent connection settings.

For your own application routes, [extend the client](advanced/custom-api.md)
with a Call, an API wrapper and a higher-level method. The
[API reference](reference/mlclient/index.md) is generated from the implementation
and describes all available modules and public signatures.

## An independent alternative

MLClient began roughly eight months before the MarkLogic Python Client and
continued as an independent project after a development break. Its focus includes
async usage, composable client layers and command-line workflows. The
[background page](community/about.md) explains the motivation and links to the MarkLogic
client as another option. MLClient is not affiliated with or endorsed by Progress
Software Corporation; MarkLogic is a trademark of Progress Software Corporation.

To help improve the project, read the [contribution guide](community/contributing.md).
