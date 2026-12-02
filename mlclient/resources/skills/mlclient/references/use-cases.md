# Choose the operation

Find the row, then read the linked file before writing code. The CLI defaults to
environment `local`. Python manager factories use the nearest `.mlclient` ancestor
and the first configured REST connection unless you pass an identifier.

| Need | CLI | Python | Notes |
| --- | --- | --- | --- |
| Environments and settings | `ml env show -e dev --defaults` | `MLClientManager('dev').config`, `MLEnvironment.load_file` | [Configuration](configuration.md); the raw file shows secrets |
| Create environment YAML | `ml env init dev` (`--global` for personal) | `MLEnvironment` | Keep secrets local |
| Alternate credentials | `ml env copy dev dev-alt --edit`, `ml env edit dev` | Manager connection overrides | Edit the copy; do not parse and re-dump the file |
| Compare environments | `ml env compare dev prod` | Compare copied models | Secrets masked by default |
| Server URL | `ml url -e dev` | `ml.http.base_url` | Check the tier |
| Eval inline code | `ml eval -x '1+1'`, `ml eval -j '1+1'` | `ml.eval.xquery`, `.javascript` | [Eval](python-cli.md#evaluate-code) |
| Eval local file | `ml eval query.xqy` | `ml.eval.file('query.xqy')` | Sends file contents, not a module path |
| Invoke installed module | `ml invoke /ext/report.sjs -e dev` | `ml.invoke.module(...)` | Module on the App Server; `xdmp-invoke` |
| Raw request | `ml http get /v1/config/indexes` | Named wrapper, else `ml.http.get/request` | Right connection; check status |
| Many independent requests | - | `AsyncMLClient` | [Async](python-cli.md#async-fewer-requests-first-then-concurrency), [templates](templates.md) |
| Read documents | `ml http get /v1/documents uri=/a.json` | `ml.documents.read('/a.json')` or a URI list | [Documents](documents.md); one model vs URI-keyed dict |
| Stream parsed documents | - | `ml.documents.read_stream` | Response is still buffered; not unlimited memory |
| Sample structure | `ml sample invoice`, `ml sample -j` | `CtsService` search with a limit | A sample is not a full document |
| Create or replace documents | - | `Document.*` + `ml.documents.write` | Bulk list keeps type and metadata; `ml.rest.documents.post`; PUT replaces the body |
| Partial update | `ml http patch ...` | `ml.http.request("PATCH", ...)` | No named wrapper; PATCH contract, namespaces, concurrency headers |
| Metadata-only update | - | metadata `PATCH` via `ml.http`; or read all metadata, change it, `Document.metadata_update` + `.write` | A partial `metadata_update` resets quality and metadata values; [documents](documents.md) |
| Export documents | - | `.read` + `DocumentsWriter.write` | Writer rejects paths leaving the output; sidecars; binary bytes |
| Upload local files | - | `DocumentsLoader.load` + `.write` | URI mapping, format, sidecars; bounded batches |
| Delete documents | - | `ml.documents.delete` | URI list and category must match |
| Existence check | - | `ml.documents.exists(uri)` | One HEAD; false only for 404 |
| Several operations atomically | - | `with ml.transaction()` / `async with await ml.transaction()` | Pass `**txn` to every call |
| Find documents | - | `ml.search.documents(query, pos=[1,25])` | No eval privilege; [search](search.md) |
| Find URIs | - | `ml.search.uris(query, pos=[1,100])` | Metadata only; first page by default |
| Search XML subtrees | - | `CtsService.search(expression=..., query=..., pos=[1,25])` | Eval privileges; `SearchHit`, not `Document` |
| Native URI lexicon | - | `CtsService.uris`, `.uri_match` | Needs the URI lexicon; candidates |
| Export millions of URIs | - | [URI workflow](uri-workflows.md), `uri_pages` template | Privileged per-host forest scopes; no limit/offset |
| Distinct values, facets | - | `.values`, `.element_values`, `.field_values` | Needs a range or field index; `ValueHit` has frequency |
| Count candidates | - | `.estimate` | Fragment estimate, not an exact count |
| Aggregates | - | `.sum_aggregate`, `.avg_aggregate`, `.count_aggregate` | Index reference; fragment vs item frequency |
| Discover indexes | - | `ml.manage.databases.get_properties` | `/v1/config/indexes`, `view=describe-indexes`; [search](search.md) |
| Health | `ml health -e dev` | `ml.healthcheck()` | Uses its own configuration and deadline |
| Cluster health | `ml health --cluster -e dev -e qa` | `ml.cluster_healthcheck()` | Per-host verdicts; [administration](administration.md) |
| Server version | `ml version -e dev` | sync `ml.version`, async `await ml.version()` | Match major-version REST contracts |
| Logs | `ml logs -e dev --all-hosts` | `LogsService(ml.manage)`, `AsyncLogsService(ml.manage)` | [Logs](logs.md); narrow time, regex, host |
| Log level, trace events | `ml log-level`, `ml trace-events` | `LogLevelService`, `TraceEventsService` | Sync-only services |
| Database, forest, host status | - | `ml.manage.databases.get(..., view='status', data_format='json')`; document count `view='counts'`; forest size per forest `ml.manage.forests.get(name, view='status')` (sum `stand[].disk-size`) | [Endpoints](endpoints.md) |
| Change database or server config | - | Manage `.put_properties` | Read, send a narrow body, check; may restart or reindex |
| Bootstrap or join a host | - | `ml.admin.post_init`, `.post_instance_admin`, `.post_cluster_config` | Operator workflow; no auto-provisioning |
| Running requests | - | `ml.manage.requests.get_list(seconds_min=10, data_format="json")` | [Administration](administration.md); no cancel method |
| Call a REST extension | - | `ml.resources.get/post/put/delete` | [Extensions](extensions.md) |
| Install a REST extension | Deployment tool | `ml.http.put("/v1/config/resources/name", source, headers=...)` | Deployment privileges; not `ml.resources.put` |
| Custom app endpoint | `ml http` for a one-off | ApiCall, wrapper, custom RestApi or client | [Extensions](extensions.md) |

Fallback for anything not listed: pick the connection, build the request, send it,
call `raise_for_status` (or `MLResponseParser`), then parse. Use the configured
client, not `requests` or hand-written digest auth.
