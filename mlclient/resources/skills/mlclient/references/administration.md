# Administration and monitoring

## Pick the connection

| Operation | Default port | Use |
| --- | --- | --- |
| Content, eval, queries | REST 8000 | documents, search, eval, invoke services |
| Hosts, forests, databases, security, logs | Manage 8002 | `ml.manage.*` |
| Cluster bootstrap and join | Admin 8001 | `ml.admin.*` |
| Health | Health 7997 | `ml.healthcheck()` |

Host, port and auth can differ per tier in an environment. Choose the connection
with `get_client('manage')` or `get_client('admin')`; this works without a
configured REST server. Calls on `.http` never switch tier by themselves.

```python
from mlclient import MLClientManager

with MLClientManager('dev').get_client('manage') as ml:
    response = ml.manage.databases.get('Documents', view='status', data_format='json')
    response.raise_for_status()
    status = response.json()
    healthy = ml.healthcheck()
    version = ml.version
```

- The async client awaits request methods, `healthcheck()` and `version()`.
  Sync `.version` is cached; async `await ml.version()` resolves every time.
- `version` is a `MarkLogicVersion` with the full string and four padded `parts`.
  It is resolved through eval, or through Manage/Admin when eval is unavailable.
- `healthcheck()` returning false is a probe result; auth, config and transport
  problems raise. A fast probe does not prove that every forest or replica is ready.
  Put an overall deadline around any polling loop.

## Cluster health

```sh
ml health --cluster -e dev
ml health --cluster -e dev -e qa
ml health --cluster -e dev -e qa --watch -i 1 -o --lines 5
```

```python
with MLClientManager('dev').get_client('content') as ml:
    health = ml.cluster_healthcheck()
    print(health.healthy, health.hosts)
    if health.hosts is not None:
        missing = [host for host, healthy in health.hosts.items() if not healthy]
```

- `ClusterHealth(healthy, hosts)`: its truth value is the cluster verdict.
- Hosts are discovered through eval and probed from inside the cluster with eval
  requests (five seconds each), so Python needs no route to the internal host
  names. This needs eval and `xdmp:http-get` privileges.
- If eval fails on MarkLogic 11+, a Manage healthcheck is used instead. It reports
  only the responding host and sets `hosts=None`: do not present it as per-host
  coverage. On older versions the eval error is raised. Transport and Manage HTTP
  errors always propagate.
- `health_config` applies to the single-host probe, not to the cluster flow.
- CLI: unhealthy hosts are printed; `-v` adds healthy ones in a single check. A
  one-shot check exits 1 unless every target is healthy. `--watch` runs until
  interrupted and `-o` repaints the last `--lines` statuses. UNREACHABLE is a
  transport failure, not a host verdict.

## Admin and Manage wrappers

- `ml.admin`: `get_timestamp()`, `head_timestamp()` (readiness, restart time),
  `get_server_config()`. `post_init`, `post_instance_admin`, `post_cluster_config`
  and `delete_host_config` are for authorized bootstrap, join and remove only.
- `ml.manage.groups`, `ml.manage.hosts` and the other Manage resources offer
  list, get, properties and configuration methods; exact names and parameters are
  in [API methods](api-methods.md), other endpoints in [endpoints](endpoints.md).
- For an endpoint without a wrapper use raw HTTP: escape resource names in path
  segments and pass query values separately.
- Logs: see [logs.md](logs.md).

## Change configuration

```python
with MLClientManager('dev').get_client('manage') as ml:
    response = ml.manage.databases.get_properties('Documents', data_format='json')
    properties = response.json()
    ml.manage.databases.put_properties('Documents', {'triggers-enabled': True})
```

- Read the properties first and send only the fields you change. `put_properties`
  accepts a dict (JSON) or an XML string; check which fields the endpoint merges
  and accepts for your server version.
- Some changes restart the server or reindex. Use
  `ml.wait_for_restart(response, timeout=...)` (awaited on the async client) only
  when a restart is expected, then confirm status and health. HTTP 200 does not
  mean reindexing finished: check the database's reindex progress.
- Keep the environment's authentication settings; digest is not the only option
  (basic, certificates, OAuth and Cloud exist). To tell a missing privilege from a
  network failure, a wrong tier or an unavailable index, read the error first.

Docs: [health/admin](https://monasticus.github.io/mlclient/dev/advanced/health-and-administration/).

## Requests still running after a timeout

```python
with MLClientManager('dev').get_client('manage') as ml:
    response = ml.manage.requests.get_list(seconds_min=10, data_format='json')
    ml.parser.raise_for_status(response)
    running = response.json()
```

Inspect running requests like this instead of executing the slow query again.

- `get_list` accepts `group_id`, `host_id`, `server_id`, `seconds_min`, `full_refs`,
  `view` and `data_format`. A server name needs `group_id`. `seconds_min` is a
  nonnegative whole number; the schema view requires XML.
- Detail: `ml.manage.requests.get(request_id, data_format='json', ...)`, with the
  same raw-response convention in sync and async. Take the numeric `idref` from a
  list item: `uriref` and other non-numeric ids gave XDMP-CAST on checked 10/11/12
  servers, although the vendor docs allow them.
- A request can finish between list and detail: a 200 without properties is not
  an active request.
- There is no REST cancellation here and no `requests.delete`; cancel through the
  native MarkLogic workflow with the right host and request ids.
