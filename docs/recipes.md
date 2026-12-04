# Recipes

Start with a test database and credentials allowed to perform the operations
shown. These recipes use stable document, client and XQuery APIs.

## Replace a collection without rewriting content

A data cleanup often changes classification rather than document content.
Read the document's collections, replace one, and write a metadata-only
document that gives only collections: every other category is kept. Keeping
the read and write in a transaction stops another client from changing the
collections in between.

```python
--8<-- "examples/collections.py"
```

Use it with a configured client:

```python
from mlclient import MLClient
from collections_recipe import replace_collection

with MLClient() as ml:
    changed = replace_collection(ml, "/invoices/42.json", "pending", "processed")
    print(changed)
```

Save the first block as `collections_recipe.py`. The operation preserves content
and other metadata by reading all metadata categories before updating. It returns
`False` when the old collection is absent or the names are equal. A blank new
collection name is rejected before opening a transaction.

A successful context-manager exit commits; an exception rolls back. For a large
migration, use a deliberate batch size and checkpoint strategy rather than one
unbounded transaction. See [document models](guides/documents.md) and
[transactions](guides/transactions.md).

## Evaluate queries across databases concurrently

Build a small report of document counts across databases. Each evaluation runs
in a different database context, so these are independent requests that can
overlap. Reuse one async client and allow at most four evaluations at a time:

```python
--8<-- "examples/database_counts.py"
```

Save the block as `database_counts.py`, then run it for databases accessible to
your account:

```python
import asyncio
from database_counts import count_documents

counts = asyncio.run(count_documents(["Documents", "Modules"]))
print(counts)
```

Each query counts the documents visible to the connecting user in that database.
The requests do not share a transaction or a cross-database snapshot. Use this
for independent reporting, not operations that need an atomic result.

One client means one connection pool, so `max_connections` is the concurrency
cap: `gather` schedules every task, but only four requests reach the network at
once and the rest await a free connection. That is why no semaphore is needed
here. For a large list, process bounded batches - pool limits bound in-flight
requests, not the number of scheduled tasks.

To read several documents from the same database, prefer a
[single bulk read](guides/documents.md#read) with `ml.documents.read(uris)`.

## Cap concurrency across several hosts of one cluster

Pool limits bound a single client. When the work spreads over several hosts,
each host needs its own client and therefore its own pool, so `max_connections`
can no longer bound the total. A shared `asyncio.Semaphore` is the aggregate cap.
Derive each host's client from one resolved configuration with
`HTTPConfig.clone(host=...)`, so credentials, TLS and timeouts stay identical:

```python
--8<-- "examples/cluster_hosts.py"
```

Run one read-only probe on every host:

```python
import asyncio
from cluster_hosts import eval_on_each_host

names = asyncio.run(
    eval_on_each_host(
        ["node-1.example", "node-2.example", "node-3.example"],
        "xdmp:host-name()",
    )
)
print(names)
```

`AsyncExitStack` closes every client on exit, including on error. The semaphore
caps evaluations in flight across all hosts at once; raise `max_in_flight` to
allow more overlap, or lower it to spare a loaded cluster.

## Call a custom XQuery module

Suppose your application keeps label normalization in a server-side library.
Deploy this module as `/ext/example/labels.xqy` in the connected App Server's
**modules database**, or under its configured modules root when it uses the
filesystem. Use your normal module deployment process; inserting it in the
content database does not make it a library module. The calling user needs the
appropriate module access and eval privileges.

```xquery
--8<-- "examples/labels.xqy"
```

Expose the module as a family of builders, just like `fn` or `cts`. Save this
Python block as `custom_expression.py`:

```python
--8<-- "examples/custom_expression.py"
```

`Label.normalize()` only returns a
[ModuleFunctionCall][mlclient.xquery.ModuleFunctionCall]. The `label`
singleton builds expressions; it does not execute requests. Each method supplies
the local function name, arguments, namespace URI and module path. Add further
static methods to expose the rest of your library.

`Label.join()` has two required parameters and one optional keyword parameter.
Its `optionals` tuple omits a trailing `None`, calling the two-argument XQuery
overload, which supplies the default space. An explicit separator calls the
three-argument overload; `separator=""` is passed unchanged, not omitted.

The call handles native module loading and invocation internally, through
[`xdmp:function`](https://docs.marklogic.com/xdmp:function) and `xdmp:apply`.
You do not implement `render()`, construct XQuery strings, register imports or
declare a prefix. Namespace URIs are bound explicitly: two families can use the
same local function names without sharing prefix declarations in the prolog.
This keeps module calls separate from native built-in function calls.
The namespace URI identifies the library; it is not fetched over HTTP.

Use it directly or inside another expression:

```python
from custom_expression import label
from mlclient import MLClient
from mlclient.xquery import fn

with MLClient() as ml:
    normalized = ml.eval.expression(label.normalize("  coffee   beans  "))
    print(normalized)  # COFFEE BEANS
    length = ml.eval.expression(fn.string_length(label.normalize("  coffee  ")))
    print(length)  # 6
    print(ml.eval.expression(label.join("coffee", "beans")))  # coffee beans
    print(ml.eval.expression(label.join("coffee", "beans", separator="-")))
    # coffee-beans
```

Each evaluation is one request. Runtime text is bound automatically, including
quotes or XQuery-looking input; it is never interpolated into executable source.
The namespace and module path are fixed application code, not user input.
To inspect the generated query without a connection, call
`label.normalize("coffee").compile()` and inspect its source and variable mapping.
See the [XQuery API guide](advanced/xquery-api.md#custom-xquery-expressions)
for composition and native result conventions.

## Integrate a FastAPI application with MarkLogic

This example connects FastAPI to MarkLogic with `AsyncMLClient`. One client
stays open for the application's lifespan.

It illustrates basic document caching: `GET /product` serves
`/products/coffee.json` and keeps its `Document` in memory for five seconds.
A cache hit sends no request to MarkLogic; after expiry, the next request reads
the current document. The lock makes concurrent misses share one refresh.

Save this as `cache_app.py`:

```python
--8<-- "examples/fastapi_cache.py"
```

Create the source document on your development server:

```python
from mlclient import MLClient
from mlclient.models import Document

with MLClient() as ml:
    ml.documents.write(Document.create("/products/coffee.json", {"name": "Coffee", "price": 12}))
```

Install the example's optional dependencies and run one worker:

```sh
pip install mlclient fastapi uvicorn
uvicorn cache_app:app --port 8080
curl http://localhost:8080/product
```

## Extend MLClient with custom APIs

If scripts repeatedly compose the same raw HTTP calls, give the operation a
name. The [custom API guide](advanced/custom-api.md) builds
a catalog service with `create`, `update` and `read` operations, backed either
by a REST resource extension or by an independent HTTP endpoint. The latter
also exposes `ml.rest.catalog` for raw responses, with sync and async versions. This keeps
transport details out of application scripts while retaining access to the raw
response when needed.
