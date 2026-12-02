---
name: mlclient
description: Work with MarkLogic through the MLClient Python library and its ml CLI, synchronously or asynchronously - evaluate XQuery or server-side JavaScript, find documents, URIs and indexed values, read, write and export documents, configure environments and connections, check health and logs, administer servers, and call or build REST extensions. Also use to install MLClient and set up environments. Maps every MarkLogic 10-12 REST endpoint to its MLClient method and documentation page.
---

# MLClient: MarkLogic from the terminal and from Python

```sh
ml env show                          # environments in the nearest .mlclient directory
ml health -e dev && ml version -e dev
ml eval -e dev -x 'xdmp:database-name(xdmp:database())'
```

```python
from mlclient import MLClientManager

with MLClientManager('dev').get_client() as ml:      # first REST connection of 'dev'
    print(ml.eval.xquery('fn:count(fn:collection("orders"))'))
```

```python
import asyncio
from mlclient import MLClientManager

async def main():
    async with MLClientManager('dev').get_async_client() as ml:
        return await ml.documents.read(['/a.json', '/b.json'])

asyncio.run(main())
```

Use the CLI for terminal work and one-off checks, sync Python for small
sequential scripts, and async Python for bulk work, independent requests and
code already running an event loop. Bounded concurrency follows one pattern:
[Async](references/python-cli.md#async-fewer-requests-first-then-concurrency).

## Workflow

1. Find the invocation the project uses (`ml`, `poetry run ml`, a virtualenv)
   and its version; check `ml list` and `ml COMMAND --help` when unsure.
2. Inspect environments with `ml env show` and `ml env show -e NAME --defaults`
   (secrets masked). Note which `.mlclient` directory and database are in use.
   For code using `MLClientManager`, check for a
   [home-only configuration](references/configuration.md#project-code-that-depends-on-personal-environments).
3. Pick the highest layer that fits: a CLI command or a service (`ml.documents`,
   `ml.search`, `ml.eval`, `ml.resources`), then a named REST wrapper
   (`ml.rest.*`, `ml.manage.*`, `ml.admin.*`), then raw `ml.http`. Batch reads and
   writes before adding parallel requests.
4. Load only the reference for the task (table below). When a signature differs,
   the installed library wins: `inspect.signature(...)`.
5. Verify with a narrow real request and report unreachable servers as such.

## Modes

When the user invokes the skill explicitly with one of these words first, run
that workflow. They are agent workflows, not `ml` commands.

| Word | Workflow |
| --- | --- |
| `setup` | [Install MLClient and configure environments](references/setup.md) |
| `demo` | [Guided CLI demonstration on real environments](references/demo.md) |
| `suggest` | [Prepare a feature proposal, publish only after approval](references/suggest.md) |
| `star` | [Star the MLClient repository](references/star.md) |

An explicit invocation with no word and no task briefly offers these four and
asks for a task. Ordinary use goes straight to the user's task.

## References

| Need | Load |
| --- | --- |
| Task -> simplest CLI or Python route | [Use cases](references/use-cases.md) |
| Environments, credentials, connections, auth/TLS, retry/timeout/limits | [Configuration](references/configuration.md) |
| Eval, invoke, multi-environment CLI, raw HTTP, async, errors | [Python and CLI](references/python-cli.md) |
| Documents, metadata, transforms, export/import, transactions | [Documents](references/documents.md) |
| REST search, structured/CTS queries, options, values, CTS services | [Search](references/search.md) |
| Counts, estimates, filtered vs unfiltered, where cost sits | [Query planning](references/query-planning.md) |
| URI cursors and large exports | [URI workflows](references/uri-workflows.md) |
| Pure Python query builders (`mlclient.xquery`) | [Python builders](references/python-builders.md) |
| XQuery and JavaScript sent through MLClient | [XQuery recipes](references/xquery-recipes.md), [MarkLogic code](references/marklogic-code.md) |
| TDE/Optic, SPARQL, temporal, geo/vector | [Data models](references/data-models.md) |
| Logs across hosts, rotations, log level, trace events | [Logs](references/logs.md) |
| Health, cluster health, running requests, Manage/Admin changes | [Administration](references/administration.md) |
| REST extensions, custom Calls, API classes and services | [Extensions](references/extensions.md) |
| ml-gradle projects, indexes and modules | [ml-gradle](references/ml-gradle.md) |
| Public namespaces, signature inspection | [API map](references/api-coverage.md) |
| Every named wrapper with its signature | [API methods](references/api-methods.md) |
| REST endpoint -> MLClient method and MarkLogic docs page | [Endpoints](references/endpoints.md) |
| Ready-to-adapt scripts and XQuery | [Templates](references/templates.md) |
| CLI command list | [CLI reference](references/cli-reference.md) |
| Installing and updating this skill | [AI integration](references/ai-integration.md) |

For one endpoint, search the version's index instead of loading it:
`rg 'GET /v1/documents' references/endpoints/v12.md`. Paths are relative to this
skill, not the user's project.

## Rules that prevent real mistakes

- Import clients from `mlclient` and other types from their public namespaces
  (`mlclient.models`, `mlclient.services`, ...); never from private modules.
- Content goes to a REST App Server, management to Manage (`ml.manage`,
  `-c manage`), bootstrap to Admin, probes to Health. A `/manage/v2/...` path on
  the REST connection is not rerouted.
- `ml.search` covers REST document, URI and value search without eval
  privileges; CTS services cover native and subtree search. Both page: an
  omitted `pos` returns the first page, not everything.
- Bind external values (`variables=`, `--var`) instead of concatenating them
  into XQuery, JavaScript or URLs. Namespaced variables use `{namespace}name`.
- Estimates and lexicon frequencies are not exact document counts; filtered
  search is. Check index type, namespace and collation before range queries.
- Keep metadata and content type when rewriting documents; never write a search
  projection or preview back as the document.
- Before changing configuration, read the current state, send only the intended
  change, and check whether it restarts servers or reindexes.
- Change only what the user asked for: do not install modules, change indexes or
  create data to make an example work.

MLClient documentation: https://monasticus.github.io/mlclient/
