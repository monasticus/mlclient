# Extend the client for your application

Give application operations a Python interface while keeping authentication,
connections, retries and timeouts in MLClient. This page exposes the same product
catalog in two ways:

- A [REST resource extension](#installed-resource-extensions) at
  `/v1/resources/catalog`, using the existing ResourcesService.
- An [independent HTTP endpoint](#custom-http-routes) at `/app/catalog`, using
  custom Calls, an API wrapper and a service.

Resource extensions have a fixed `/v1/resources/{name}` route. MarkLogic also
supports ordinary XQuery or server-side JavaScript endpoints on an HTTP App
Server, including POST and PUT; a URL rewriter can give those modules application
URLs. See MarkLogic's [HTTP App Server routing guide](https://docs.progress.com/bundle/marklogic-server-develop-server-side-apps-12/page/topics/appserver-control.html)
and [HTTP method handling](https://docs.progress.com/bundle/marklogic-server-develop-server-side-apps-12/page/topics/rest.html#id_40993).
These are two deployment choices for the same catalog operations.

## The catalog contract

A product is `{"sku": "A-1", "name": "Coffee", "stock": 10}`. Both deployments
store products and implement this contract:

| Python operation | HTTP method | Query argument | JSON body | Success |
| --- | --- | --- | --- | --- |
| `create(sku, name, stock)` | POST | product SKU | `name`, `stock` | 201, created product |
| `update(sku, name, stock)` | PUT | product SKU | `name`, `stock` | 200, replaced product |
| `read(sku)` | GET | product SKU | none | 200, stored product |

The resource extension receives `rs:sku`; the independent endpoint receives
`sku`. The SKU selects the product, while `name` and `stock` go into the request
body. `create` rejects an existing SKU with 409; `update` replaces both fields
and requires an existing product. Missing products return 404; invalid SKU, name or stock
returns 400. The example requires a non-empty name and non-negative integer stock.

These operations belong to the example application. MLClient does not install
the catalog; the [server implementation](#run-the-catalog-on-marklogic) below makes
both deployments runnable.

## Installed resource extensions

Subclass [`ResourcesService`][mlclient.services.ResourcesService] and give the
extension's operations domain names. `create` prepares the query and JSON body
and calls `post`; `update` calls `put`; `read` calls `get`. The inherited service
adds `rs:`, encodes JSON, checks errors and parses responses:

```python
--8<-- "examples/custom_resources.py:sync"
```

Save the [complete example](../examples/custom_resources.py) as
`custom_resources.py`, then use domain operations without constructing HTTP
requests at each call site:

```python
from custom_resources import AppClient

with AppClient() as ml:
    created = ml.catalog.create("A-1", "Coffee", 10)
    updated = ml.catalog.update("A-1", "Coffee", 7, timeout=5)
    product = ml.catalog.read("A-1")
```

`CatalogService` inherits its constructor and `__call__`. Calling the service
returns a new **CatalogService** with the same REST connection and merged scope,
without I/O. Its domain methods automatically use that scope:

```python
with AppClient() as ml:
    catalog = ml.catalog(database="catalog")
    catalog.create("B-1", "Tea", 5)
    catalog.update("B-1", "Tea", 3)

    with ml.transaction(database="catalog") as txn:
        catalog(**txn).update("B-1", "Tea", 2)

    default_catalog = catalog(database=None, txid=None)
```

Omitted scope values inherit; `None` clears them; the original service remains
unchanged. A subclass with its own constructor must retain the `rest, scope`
constructor contract used to create scoped copies. See [REST extensions](../guides/rest-extensions.md)
for body types, parameters and scope details.

For a raw HTTP response, the existing API is already sufficient:

```python
with AppClient() as ml:
    response = ml.rest.resources.post(
        "catalog",
        params={"rs:sku": "C-1"},
        body='{"name": "Cocoa", "stock": 4}',
        content_type="application/json",
    )
    response.raise_for_status()
```

??? example "Async resource-extension service"

    The same example file includes AsyncAppClient. AsyncCatalogService inherits
    from AsyncResourcesService; scoping remains synchronous and its HTTP
    operations are awaited.

    ```python
    --8<-- "examples/custom_resources.py:async"
    ```

## Custom HTTP routes

Now expose the **same catalog** at `/app/catalog?sku=A-1` on a separate HTTP App
Server listening on port 8100. Its module reads the request method and body and
calls the same server-side catalog functions as the resource extension. It is
not registered under `/v1/config/resources` and has no `rs:` parameter convention.

A caller can use `ml.http.post` or `ml.http.put` directly for an occasional
request. To expose reusable raw and domain interfaces, extend the existing
layers:

1. Calls describe each HTTP request, including a prepared JSON body.
2. CatalogApi sends those Calls and returns raw `httpx.Response` objects.
3. AppRestApi groups the custom API beside the existing API groups.
4. CatalogService maps domain arguments to query/body values and parses responses.
5. AppClient exposes `.rest.catalog` and `.catalog`, sharing `self.http`.

The Calls perform no I/O and are shared by sync and async clients:

```python
--8<-- "examples/custom_api.py:calls"
```

The API and service keep their responsibilities separate. Raw `post` and `put`
receive an already serialized body; `create` and `update` prepare that body from
the application's arguments:

```python
--8<-- "examples/custom_api.py:sync"
```

Save the [complete example](../examples/custom_api.py) as `custom_api.py`.
Application code then uses the same domain operations as in the extension
example, with a different configured connection:

```python
from custom_api import AppClient

with AppClient(port=8100) as ml:
    created = ml.catalog.create("A-1", "Coffee", 10)
    updated = ml.catalog.update("A-1", "Coffee", 7, timeout=5)
    product = ml.catalog.read("A-1")

    response = ml.rest.catalog.get("A-1", timeout=5)
    response.raise_for_status()
```

Adding AppRestApi is useful when callers need a named raw API as well as the
parsed service. It does not install `/v1/*` routes on the server. The built-in
API groups only work if the selected App Server exposes those routes.

The independent endpoint uses its App Server's content database. It does not
implement REST API `database`/`txid` handling, so this CatalogService does not
offer the resource service's scoping syntax. Such behavior would need an explicit
server-side contract; adding those query parameters alone would not provide it.

??? example "Async independent-endpoint client"

    Reuse the Calls above. Sending and service methods become async; the complete
    example includes this counterpart:

    ```python
    --8<-- "examples/custom_api.py:async"
    ```

    ```python
    from custom_api import AsyncAppClient

    async def add_product():
        async with AsyncAppClient(port=8100) as ml:
            await ml.catalog.create("A-2", "Tea", 5)
            return await ml.catalog.read("A-2")
    ```

## Run the catalog on MarkLogic

Both versions use the same [catalog library](../examples/catalog-server/catalog-lib.xqy).
It stores JSON documents under `/catalog/`, validates inputs and locks each SKU
before checking whether a create or update is allowed. Load this module into
your modules database at `/catalog-example/catalog-lib.xqy`. Load its shared
[constants](../examples/catalog-server/constants.xqy) at
`/catalog-example/constants.xqy` as well. Internal results use XQuery maps; the
adapters serialize only the JSON response body.

??? example "Shared catalog implementation"

    ```xquery
    --8<-- "examples/catalog-server/catalog-lib.xqy"
    ```

### Deploy as a resource extension

Install [catalog-extension.xqy](../examples/catalog-server/catalog-extension.xqy)
as the `catalog` resource extension on your REST App Server. With the source
file in your current directory and credentials in `ML_USER`/`ML_PASSWORD`:

```sh
curl --digest --user "$ML_USER:$ML_PASSWORD" \
  -X PUT -H 'Content-Type: application/xquery' \
  --data-binary @catalog-extension.xqy \
  http://localhost:8000/v1/config/resources/catalog
```

The adapter exports GET, POST and PUT, with an explicit update transaction mode
for POST. It delegates persistence to the shared library and returns its status
and JSON body. See [MarkLogic's extension interface](https://docs.progress.com/bundle/marklogic-server-develop-rest-api-12/page/topics/extensions.html)
for installation and transaction-mode details.

??? example "Resource-extension adapter"

    ```xquery
    --8<-- "examples/catalog-server/catalog-extension.xqy"
    ```

### Deploy as an independent endpoint

Load [catalog.xqy](../examples/catalog-server/catalog.xqy) into the modules
database at `/catalog-example/catalog.xqy`. Create a separate HTTP App Server
with these settings:

| Setting | Example value |
| --- | --- |
| Port | `8100` |
| Root | `/` |
| Modules database | the database containing the catalog modules |
| Content database | the database in which to store products |
| Authentication | `digest` |

The module is directly callable at
`http://localhost:8100/catalog-example/catalog.xqy?sku=A-1` with GET, POST or PUT.
It uses [`xdmp:get-request-method`](https://docs.marklogic.com/xdmp:get-request-method)
and [`xdmp:get-request-body`](https://docs.marklogic.com/xdmp:get-request-body)
to dispatch requests. It runs in an update transaction so create and update can
write documents; GET only reads. Other methods return 405.

??? example "Independent endpoint module"

    ```xquery
    --8<-- "examples/catalog-server/catalog.xqy"
    ```

For the friendly `/app/catalog` URL used by the Python client, also load
[rewriter.xqy](../examples/catalog-server/rewriter.xqy) at
`/catalog-example/rewriter.xqy` and set this App Server's **URL rewriter** to that
path:

```xquery
--8<-- "examples/catalog-server/rewriter.xqy"
```

This is an internal rewrite: it preserves the original HTTP method, query
arguments and body. It does not redirect the caller to another URL. This small
rewriter only exposes the catalog route. Module and document permissions must
allow the authenticated application user to execute the code and access its
products. Configure it on the separate App Server; the REST App Server keeps
its existing rewriter.

## Keep transport configuration in one place

Both client extensions share the parent client's HTTP transport, authentication,
TLS, retries, limits and cleanup. Per-request `timeout` is forwarded to HTTP and
never added to URL parameters: `UNSET` retains the configured timeout, `None`
disables it. All examples use public library interfaces.

The default retry policy may repeat PUT, while POST is not retried. The example's
PUT replaces the product with the supplied values, so repeating it is safe;
POST is create-only. Custom 400/404/409 responses raise `httpx.HTTPStatusError`;
recognized MarkLogic errors retain the library's `MarkLogicError` handling.
