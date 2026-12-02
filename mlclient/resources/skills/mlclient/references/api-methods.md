# Named API methods

Use the same methods with `await` on AsyncMLClient. Parameters below are actual Python signatures; `timeout` controls transport, not endpoint query data.

## `ml.admin.delete_host_config`

`DELETE /admin/v1/host-config`

```python
self, *, remote_host: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/DELETE/admin/v1/host-config)

## `ml.manage.databases.delete`

`DELETE /manage/v2/databases/[id-or-name]`

```python
self, database: str, *, forest_delete: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/DELETE/manage/v2/databases/[id-or-name])

## `ml.manage.forests.delete`

`DELETE /manage/v2/forests/[id-or-name]`

```python
self, forest: str, *, level: str, replicas: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/DELETE/manage/v2/forests/[id-or-name])

## `ml.manage.groups.delete`

`DELETE /manage/v2/groups/[id-or-name]`

```python
self, group: str, *, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/DELETE/manage/v2/groups/[id-or-name])

## `ml.manage.roles.delete`

`DELETE /manage/v2/roles/[id-or-name]`

```python
self, role: str, *, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/DELETE/manage/v2/roles/[id-or-name])

## `ml.manage.servers.delete`

`DELETE /manage/v2/servers/[id-or-name]`

```python
self, server: str, group_id: str, *, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/DELETE/manage/v2/servers/[id-or-name])

## `ml.manage.users.delete`

`DELETE /manage/v2/users/[id-or-name]`

```python
self, user: str, *, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/DELETE/manage/v2/users/[id-or-name])

## `ml.rest.documents.delete`

`DELETE /v1/documents`

```python
self, uri: str | list, *, database: str | None=None, category: str | list | None=None, txid: str | None=None, temporal_collection: str | None=None, system_time: str | None=None, wipe_temporal: bool | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/DELETE/v1/documents)

## `ml.rest.resources.delete`

`DELETE /v1/resources/[name]`

```python
self, name: str, *, params: dict | None=None, accept: str | None=None, database: str | None=None, txid: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/DELETE/v1/resources/[name])

## `ml.rest.search.delete`

`DELETE /v1/search`

```python
self, *, database: str | None=None, txid: str | None=None, collection: str | None=None, directory: str | None=None, clear_database: bool=False, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/DELETE/v1/search)

## `ml.admin.get_server_config`

`GET /admin/v1/server-config`

```python
self, *, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/admin/v1/server-config)

## `ml.admin.get_timestamp`

`GET /admin/v1/timestamp`

```python
self, *, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/admin/v1/timestamp)

## `ml.manage.databases.get_list`

`GET /manage/v2/databases`

```python
self, *, data_format: str | None=None, view: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/manage/v2/databases)

## `ml.manage.databases.get`

`GET /manage/v2/databases/[id-or-name]`

```python
self, database: str, *, data_format: str | None=None, view: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/manage/v2/databases/[id-or-name])

## `ml.manage.databases.get_properties`

`GET /manage/v2/databases/[id-or-name]/properties`

```python
self, database: str, *, data_format: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/manage/v2/databases/[id-or-name]/properties)

## `ml.manage.forests.get_list`

`GET /manage/v2/forests`

```python
self, *, data_format: str | None=None, view: str | None=None, database: str | None=None, group: str | None=None, host: str | None=None, full_refs: bool | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/manage/v2/forests)

## `ml.manage.forests.get`

`GET /manage/v2/forests/[id-or-name]`

```python
self, forest: str, *, data_format: str | None=None, view: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/manage/v2/forests/[id-or-name])

## `ml.manage.forests.get_properties`

`GET /manage/v2/forests/[id-or-name]/properties`

```python
self, forest: str, *, data_format: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/manage/v2/forests/[id-or-name]/properties)

## `ml.manage.groups.get_list`

`GET /manage/v2/groups`

```python
self, *, data_format: str | None=None, view: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/manage/v2/groups)

## `ml.manage.groups.get`

`GET /manage/v2/groups/[id-or-name]`

```python
self, group: str, *, data_format: str | None=None, view: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/manage/v2/groups/[id-or-name])

## `ml.manage.groups.get_properties`

`GET /manage/v2/groups/[id-or-name]/properties`

```python
self, group: str, *, data_format: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/manage/v2/groups/[id-or-name]/properties)

## `ml.manage.hosts.get_list`

`GET /manage/v2/hosts`

```python
self, *, data_format: str | None=None, group_id: str | None=None, view: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/manage/v2/hosts)

## `ml.manage.hosts.get`

`GET /manage/v2/hosts/[id-or-name]`

```python
self, host: str, *, data_format: str | None=None, view: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/manage/v2/hosts/[id-or-name])

## `ml.manage.hosts.get_properties`

`GET /manage/v2/hosts/[id-or-name]/properties`

```python
self, host: str, *, data_format: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/manage/v2/hosts/[id-or-name]/properties)

## `ml.manage.logs.get`

`GET /manage/v2/logs`

```python
self, filename: str | None, *, data_format: str | None=None, host: str | None=None, start_time: str | None=None, end_time: str | None=None, regex: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/manage/v2/logs)

## `ml.manage.requests.get_list`

`GET /manage/v2/requests`

```python
self, *, data_format: str | None=None, view: str | None=None, group_id: str | None=None, host_id: str | None=None, server_id: str | None=None, seconds_min: int | None=None, full_refs: bool | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/manage/v2/requests)

## `ml.manage.requests.get`

`GET /manage/v2/requests/[id-or-uri]`

```python
self, request: str, *, data_format: str | None=None, group_id: str | None=None, host_id: str | None=None, server_id: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/manage/v2/requests/[id-or-uri])

## `ml.manage.roles.get_list`

`GET /manage/v2/roles`

```python
self, *, data_format: str | None=None, view: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/manage/v2/roles)

## `ml.manage.roles.get`

`GET /manage/v2/roles/[id-or-name]`

```python
self, role: str, *, data_format: str | None=None, view: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/manage/v2/roles/[id-or-name])

## `ml.manage.roles.get_properties`

`GET /manage/v2/roles/[id-or-name]/properties`

```python
self, role: str, *, data_format: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/manage/v2/roles/[id-or-name]/properties)

## `ml.manage.servers.get_list`

`GET /manage/v2/servers`

```python
self, *, data_format: str | None=None, group_id: str | None=None, view: str | None=None, full_refs: bool | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/manage/v2/servers)

## `ml.manage.servers.get`

`GET /manage/v2/servers/[id-or-name]`

```python
self, server: str, group_id: str, *, data_format: str | None=None, view: str | None=None, host_id: str | None=None, full_refs: bool | None=None, modules: bool | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/manage/v2/servers/[id-or-name])

## `ml.manage.servers.get_properties`

`GET /manage/v2/servers/[id-or-name]/properties`

```python
self, server: str, group_id: str, *, data_format: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/manage/v2/servers/[id-or-name]/properties)

## `ml.manage.users.get_list`

`GET /manage/v2/users`

```python
self, *, data_format: str | None=None, view: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/manage/v2/users)

## `ml.manage.users.get`

`GET /manage/v2/users/[id-or-name]`

```python
self, user: str, *, data_format: str | None=None, view: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/manage/v2/users/[id-or-name])

## `ml.manage.users.get_properties`

`GET /manage/v2/users/[id-or-name]/properties`

```python
self, user: str, *, data_format: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/manage/v2/users/[id-or-name]/properties)

## `ml.rest.documents.get`

`GET /v1/documents`

```python
self, uri: str | list, *, database: str | None=None, category: str | list | None=None, data_format: str | None=None, timestamp: str | None=None, transform: str | None=None, transform_params: dict | None=None, txid: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/v1/documents)

## `ml.rest.resources.get`

`GET /v1/resources/[name]`

```python
self, name: str, *, params: dict | None=None, accept: str | None=None, database: str | None=None, txid: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/v1/resources/[name])

## `ml.rest.search.get`

`GET /v1/search`

```python
self, *, q: str | None=None, structured_query: str | None=None, start: int | None=None, page_length: int | None=None, options: str | None=None, view: str | None=None, category: str | list | None=None, database: str | None=None, data_format: str | None=None, txid: str | None=None, collection: str | list | None=None, directory: str | None=None, transform: str | None=None, transform_params: dict | None=None, timestamp: str | None=None, forest_name: str | list | None=None, multipart: bool=False, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/v1/search)

## `ml.rest.transactions.get`

`GET /v1/transactions/[txid]`

```python
self, txid: str, *, data_format: str | None=None, database: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/v1/transactions/[txid])

## `ml.rest.values.get_list`

`GET /v1/values`

```python
self, *, database: str | None=None, data_format: str='xml', options: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/v1/values)

## `ml.rest.values.get`

`GET /v1/values/[name]`

```python
self, name: str, *, q: str | None=None, structured_query: str | None=None, options: str | None=None, database: str | None=None, view: str | None=None, data_format: str='xml', collection: str | list | None=None, directory: str | None=None, direction: str | None=None, frequency: str | None=None, limit: int | None=None, start: int | None=None, page_length: int | None=None, aggregate: str | None=None, aggregate_path: str | None=None, transform: str | None=None, transform_params: dict | None=None, timestamp: str | None=None, txid: str | None=None, forest_name: str | list | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/GET/v1/values/[name])

## `ml.admin.head_timestamp`

`HEAD /admin/v1/timestamp`

```python
self, *, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/HEAD/admin/v1/timestamp)

## `ml.rest.documents.head`

`HEAD /v1/documents`

```python
self, uri: str, *, database: str | None=None, category: str | list | None=None, data_format: str | None=None, txid: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/HEAD/v1/documents)

## `ml.admin.post_cluster_config`

`POST /admin/v1/cluster-config`

```python
self, *, server_config: str | None=None, group: str | None=None, zone: str | None=None, cluster_config: bytes | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/POST/admin/v1/cluster-config)

## `ml.admin.post_init`

`POST /admin/v1/init`

```python
self, *, body: str | dict | None=None, data_format: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/POST/admin/v1/init)

## `ml.admin.post_instance_admin`

`POST /admin/v1/instance-admin`

```python
self, body: str | dict, *, data_format: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/POST/admin/v1/instance-admin)

## `ml.manage.databases.create`

`POST /manage/v2/databases`

```python
self, body: str | dict, *, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/POST/manage/v2/databases)

## `ml.manage.databases.post`

`POST /manage/v2/databases/[id-or-name]`

```python
self, database: str, body: str | dict, *, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/POST/manage/v2/databases/[id-or-name])

## `ml.manage.forests.create`

`POST /manage/v2/forests`

```python
self, body: dict, *, wait_for_forest_to_mount: bool | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/POST/manage/v2/forests)

## `ml.manage.forests.post`

`POST /manage/v2/forests/[id-or-name]`

```python
self, forest: str, body: dict, *, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/POST/manage/v2/forests/[id-or-name])

## `ml.manage.groups.create`

`POST /manage/v2/groups`

```python
self, body: str | dict, *, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/POST/manage/v2/groups)

## `ml.manage.groups.post`

`POST /manage/v2/groups/[id-or-name]`

```python
self, group: str, body: str | dict, *, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/POST/manage/v2/groups/[id-or-name])

## `ml.manage.hosts.post`

`POST /manage/v2/hosts/[id-or-name]`

```python
self, host: str, body: dict, *, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/POST/manage/v2/hosts/[id-or-name])

## `ml.manage.roles.create`

`POST /manage/v2/roles`

```python
self, body: str | dict, *, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/POST/manage/v2/roles)

## `ml.manage.servers.create`

`POST /manage/v2/servers`

```python
self, body: str | dict, *, group_id: str | None=None, server_type: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/POST/manage/v2/servers)

## `ml.manage.users.create`

`POST /manage/v2/users`

```python
self, body: str | dict, *, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/POST/manage/v2/users)

## `ml.rest.documents.post`

`POST /v1/documents`

```python
self, body_parts: list[DocumentsBodyPart], *, database: str | None=None, transform: str | None=None, transform_params: dict | None=None, txid: str | None=None, temporal_collection: str | None=None, system_time: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/POST/v1/documents)

## `ml.rest.eval.post`

`POST /v1/eval`

```python
self, *, xquery: str | None=None, javascript: str | None=None, variables: dict | None=None, database: str | None=None, txid: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/POST/v1/eval)

## `ml.rest.invoke.post`

`POST /v1/invoke`

```python
self, module: str, *, variables: dict | None=None, database: str | None=None, txid: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/POST/v1/invoke)

## `ml.rest.resources.post`

`POST /v1/resources/[name]`

```python
self, name: str, *, params: dict | None=None, body: str | bytes | None=None, content_type: str | None=None, accept: str | None=None, database: str | None=None, txid: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/POST/v1/resources/[name])

## `ml.rest.search.post`

`POST /v1/search`

```python
self, body: str | dict, *, q: str | None=None, start: int | None=None, page_length: int | None=None, options: str | None=None, view: str | None=None, category: str | list | None=None, database: str | None=None, data_format: str | None=None, txid: str | None=None, collection: str | list | None=None, directory: str | None=None, transform: str | None=None, transform_params: dict | None=None, timestamp: str | None=None, forest_name: str | list | None=None, multipart: bool=False, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/POST/v1/search)

## `ml.rest.transactions.create`

`POST /v1/transactions`

```python
self, *, name: str | None=None, time_limit: int | None=None, database: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/POST/v1/transactions)

## `ml.rest.transactions.post`

`POST /v1/transactions/[txid]`

```python
self, txid: str, *, result: str, database: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/POST/v1/transactions/[txid])

## `ml.rest.values.post`

`POST /v1/values/[name]`

```python
self, name: str, body: str | dict, *, q: str | None=None, options: str | None=None, database: str | None=None, view: str | None=None, data_format: str='xml', collection: str | list | None=None, directory: str | None=None, direction: str | None=None, frequency: str | None=None, limit: int | None=None, start: int | None=None, page_length: int | None=None, aggregate: str | None=None, aggregate_path: str | None=None, transform: str | None=None, transform_params: dict | None=None, timestamp: str | None=None, txid: str | None=None, forest_name: str | list | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/POST/v1/values/[name])

## `ml.manage.databases.put_properties`

`PUT /manage/v2/databases/[id-or-name]/properties`

```python
self, database: str, body: str | dict, *, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/PUT/manage/v2/databases/[id-or-name]/properties)

## `ml.manage.forests.put`

`PUT /manage/v2/forests`

```python
self, body: dict, *, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/PUT/manage/v2/forests)

## `ml.manage.forests.put_properties`

`PUT /manage/v2/forests/[id-or-name]/properties`

```python
self, forest: str, body: dict, *, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/PUT/manage/v2/forests/[id-or-name]/properties)

## `ml.manage.groups.put_properties`

`PUT /manage/v2/groups/[id-or-name]/properties`

```python
self, group: str, body: str | dict, *, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/PUT/manage/v2/groups/[id-or-name]/properties)

## `ml.manage.hosts.put_properties`

`PUT /manage/v2/hosts/[id-or-name]/properties`

```python
self, host: str, body: str | dict, *, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/PUT/manage/v2/hosts/[id-or-name]/properties)

## `ml.manage.roles.put_properties`

`PUT /manage/v2/roles/[id-or-name]/properties`

```python
self, role: str, body: str | dict, *, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/PUT/manage/v2/roles/[id-or-name]/properties)

## `ml.manage.servers.put_properties`

`PUT /manage/v2/servers/[id-or-name]/properties`

```python
self, server: str, group_id: str, body: str | dict, *, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/PUT/manage/v2/servers/[id-or-name]/properties)

## `ml.manage.users.put_properties`

`PUT /manage/v2/users/[id-or-name]/properties`

```python
self, user: str, body: str | dict, *, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/PUT/manage/v2/users/[id-or-name]/properties)

## `ml.rest.resources.put`

`PUT /v1/resources/[name]`

```python
self, name: str, *, params: dict | None=None, body: str | bytes | None=None, content_type: str | None=None, accept: str | None=None, database: str | None=None, txid: str | None=None, timeout: httpx.Timeout | float | UnsetType | None=UNSET
```

[MarkLogic 12 documentation](https://docs.marklogic.com/12.0/REST/PUT/v1/resources/[name])
