# Choose and inspect the public Python API

Check exact signatures in the installed version before writing code:

```python
import inspect
from mlclient import AsyncMLClient
from mlclient.services import AsyncCtsService

print(inspect.signature(AsyncCtsService.search))
print(inspect.getdoc(AsyncCtsService.search))
print(inspect.signature(AsyncMLClient))
```

- Inspect only the method or model you need. Public namespaces list their
  contents in `__all__`.
- On a configured client, `inspect.signature(type(ml.rest.documents).post)` shows
  a wrapper's signature without sending a request.
- Import from public namespaces, not private modules.

[Published API reference](https://monasticus.github.io/mlclient/dev/reference/).

| Namespace | Use it for |
| --- | --- |
| `mlclient` / `mlclient.clients` | Sync and async clients, manager, connection lifecycle |
| `mlclient.env` | Environment discovery, loading and connection models |
| `mlclient.http` | Retry, timeout and limits configuration; `UNSET` |
| `mlclient.auth` / `mlclient.connection` | Auth schemes and transport modes (configured clients first) |
| `mlclient.api` | Named REST, Manage and Admin wrappers; custom API subclasses |
| `mlclient.calls` | Request contracts and custom Calls |
| `mlclient.services` | Eval, invoke, documents, resources, REST search, CTS; the stable first choice |
| `mlclient.services.diagnostics` | Logs, log level, trace events; [logs](logs.md) |
| `mlclient.search` / `.structured` / `.options` | REST query contracts, `sq` factories, immutable `opt` options |
| `mlclient.xquery` | XQuery builders: cts, fn, xdmp, xs, paths, sequences, namespaces |
| `mlclient.models` | Documents, metadata, SearchReport, ClusterHealth, hits, formats, typed config |
| `mlclient.responses` / `mlclient.multipart` | Error and result parsing; multipart bodies |
| `mlclient.io` | Document loading and writing, metadata sidecars |
| `mlclient.exceptions` | Configuration, transport-facing and server errors |
| `mlclient.logging` | Python logging setup and server forwarding (not server-log reads) |
| `mlclient.jobs` | Experimental batch read and write jobs with reports |

## XQuery builders

- Builders only compose expressions. `expression.compile()` returns the code and
  its external variables; `ml.eval.expression()` runs one.
- Strings are literal data; use `xpath()` for a path.
- Ranges are one-based and inclusive, unlike Python slices.
- Take argument names from the method signature; do not guess them. See
  [builders](python-builders.md).

## Jobs and models

- `ReadDocumentsJob` and `WriteDocumentsJob` have fluent configuration,
  `run` / `run_sync` and a report. A finished batch can contain failed items:
  check the report. Prefer the document services unless you need the report.
- After editing a `JSONDocument` or `XMLDocument` in place, write
  `doc.invalidate()` so the cached serialized content is rebuilt.
