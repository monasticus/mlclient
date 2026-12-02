# REST extensions and custom application clients

| Endpoint | Interface | Meaning |
| --- | --- | --- |
| `/v1/resources/{name}` | `ml.resources`, raw `ml.rest.resources` | Invoke an installed REST resource extension |
| `/v1/config/resources/{name}` | `ml.http` or a deployment tool | Install, update or remove extension code |
| An application's own module or rewriter route | `ml.http` once, a named API/service for reuse | Endpoint of the application's HTTP App Server |

GET/POST/PUT/DELETE on `/v1/resources/{name}` run the extension's functions; they
never install or remove it, and there are no installation methods yet. Invoke an
installed extension with `ml.resources`; do not write a new Call for it.

## Call an installed REST resource

```python
from mlclient import MLClientManager

with MLClientManager('dev').get_client('content') as ml:
    product = ml.resources.post(
        'catalog', {'name': 'Coffee', 'stock': 10}, {'sku': 'A-1'}, timeout=5,
    )
    product = ml.resources.get('catalog', {'sku': 'A-1'}, accept='json')
    product = ml.resources.put('catalog', {'name': 'Coffee', 'stock': 7}, {'sku': 'A-1'})
```

- The extension must implement the method you call. What `delete` does is up to
  the extension's DELETE function.
- `post` and `put` take the body second and the params third. `AsyncMLClient`
  offers the same calls with `await`.
- The name is one path segment, encoded by the library: pass parameters
  separately.
- Parameters get the `rs:` prefix once; keys already prefixed stay as they are.
  Lists and tuples become repeated parameters, `None` is omitted, booleans become
  true/false, `0` and `''` are kept. Nested containers, or the same name with and
  without `rs:`, raise `WrongParametersError` before any request.

| Body | Sent as |
| --- | --- |
| dict or list of JSON values | JSON |
| str or bytes | JSON or XML when detected, otherwise text/plain (str) or binary (bytes) |
| Document | its content, with the content type of its URI extension or type |
| list of Documents | multipart/mixed, one document per part |
| None | no body; the extension still runs |

- Do not mix Documents with JSON values in one list, and do not send a
  `MetadataDocument` as content. An explicit `content_type` skips str/bytes
  detection.
- `accept='json'` (also xml, html, text, csv) or a full media type sets the
  `Accept` header only; it does not convert output or add a format parameter.
  Results: JSON values, XML ElementTree, text str, binary bytes; multipart becomes
  a list, an empty result `[]`. Native errors raise `MarkLogicError`; bodyless
  HTTP failures can raise `httpx.HTTPStatusError`.

Scope a database or transaction (synchronous, also on `AsyncResourcesService`):

```python
with MLClientManager('dev').get_client('content') as ml:
    catalog = ml.resources(database='Products')
    product = catalog.get('catalog', {'sku': 'A-1'})
    with ml.transaction(database='Products') as txn:
        product = ml.resources(**txn).get('catalog', {'sku': 'A-1'})
```

- An omitted database or txid is inherited; an explicit `None` clears it. A scoped
  copy does not change its parent.
- `timeout` is per request, independent of server variables and of the
  transaction lifetime.
- Raw `ml.rest.resources` returns `httpx.Response`: pass already encoded `rs:`
  parameters and an already serialized str/bytes body, and call
  `ml.parser.raise_for_status(response)` before using the result.

## Domain service for an extension

Copy [custom_resources.py](../assets/custom_resources.py): sync and async
`CatalogService` (`create`, `update`, `read`) on top of `ResourcesService` /
`AsyncResourcesService`, plus an `AppClient` that exposes it as a cached property.
`AppClient` subclasses `MLClient` and takes its constructor arguments (`host`,
`port`, `auth`, credentials); `MLClientManager` builds plain clients, so a
subclass does not read `.mlclient` environments - pass the settings explicitly.

```python
from custom_resources import AppClient

with AppClient(port=8000) as ml:
    catalog = ml.catalog(database='Products')
    catalog.create('A-1', 'Coffee', 10)
    catalog.update('A-1', 'Coffee', 7, timeout=5)
```

`Products` must be an existing database. Subclass the service rather than building
another HTTP client or parser in each domain method.

## Domain service for an independent HTTP route

Copy [custom_api.py](../assets/custom_api.py): the same operations for
`/app/catalog?sku=A-1` on a separate HTTP App Server (GET/POST/PUT).

1. `ApiCall` subclasses describe the request without I/O and are shared by sync
   and async.
2. `CatalogApi` / `AsyncCatalogApi` send the Calls and return `httpx.Response`;
   keyword-only `timeout` goes to the transport, not into the parameters.
3. `AppRestApi` / `AsyncAppRestApi` group it beside the built-in wrappers.
4. `CatalogService` / `AsyncCatalogService` map domain arguments to JSON and parse
   responses with `MLResponseParser`.
5. `AppClient` / `AsyncAppClient` build the custom RestApi from
   `ApiClient(self.http)` / `AsyncApiClient(self.http)` in a cached property and
   expose the service in another; the parent context manager owns authentication,
   pooling and cleanup.

```python
from custom_api import AsyncAppClient

async def update_product():
    async with AsyncAppClient(port=8100) as ml:
        product = await ml.catalog.update('A-1', 'Coffee', 7, timeout=5)
        response = await ml.rest.catalog.get('A-1')
        response.raise_for_status()
        return product
```

- Built-in `/v1/*` wrappers work only if that server serves those routes. This
  example uses the server's content database and has no database/txid routing.
- `ApiCall.add_param` drops falsey values. For `0`, `False` or `''` on a custom
  endpoint, keep the native representation yourself and check the sent request,
  or use raw HTTP.
- Encode dynamic path segments one by one.

## Deploy the matching server code (only when asked)

[catalog-server](../assets/catalog-server/) holds the XQuery for both variants.
Stored product: `sku` string, nonblank `name` string, nonnegative integer `stock`.
POST of an existing product returns 409, PUT of a missing one 404.

- Both variants: deploy `constants.xqy` and `catalog-lib.xqy` to the modules
  database under `/catalog-example/`. Module and document permissions must allow
  the user that runs the code, not only the admin that deployed it.
- REST extension: install `catalog-extension.xqy` as `catalog`:

```python
from pathlib import Path
from mlclient import MLClientManager

with MLClientManager('dev').get_client('content') as ml:
    response = ml.http.put(
        '/v1/config/resources/catalog',
        Path('catalog-extension.xqy').read_bytes(),
        headers={'Content-Type': 'application/xquery'},
    )
    ml.parser.raise_for_status(response)
```

- JavaScript source uses `application/vnd.marklogic-javascript`. Installing needs
  `rest-admin`; invoking needs `rest-reader` / `rest-writer`. DELETE on
  `/v1/config/resources/catalog` removes the code; DELETE on
  `/v1/resources/catalog` runs the extension's DELETE function.
- Independent route: deploy `catalog.xqy` under `/catalog-example/` and call it on
  an HTTP App Server with content and modules databases. For `/app/catalog` also
  deploy `rewriter.xqy` and set it as the URL rewriter (an internal rewrite that
  keeps method, query and body, not a redirect).

Guides: [custom endpoints](https://monasticus.github.io/mlclient/dev/advanced/custom-api/),
[resource service](https://monasticus.github.io/mlclient/dev/guides/rest-extensions/),
[raw methods](api-methods.md).
