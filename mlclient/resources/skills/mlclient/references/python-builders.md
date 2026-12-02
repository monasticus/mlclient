# Python query construction and execution

Build queries with `mlclient.xquery` builders instead of interpolating strings;
keep large native modules in separate `.xqy` / `.sjs` files.

```python
from mlclient import MLClientManager
from mlclient.xquery import cts, fn

async def open_order_values(environment):
    async with MLClientManager(environment).get_async_client() as ml:
        query = cts.and_query([
            cts.collection_query('orders'),
            cts.json_property_value_query('status', 'OPEN'),
        ])
        estimated = await ml.eval.expression(cts.estimate(query))
        reference = cts.json_property_reference('customerId')
        values = await ml.eval.expression(
            cts.values(reference, query=query).pos([1, 20])
        )
        return estimated, values
```

- `cts.values` needs a range index on the reference (here a `customerId` range
  index); without it the server raises `XDMP-ELEMRIDXNOTFOUND`.
- A builder does nothing until `ml.eval.expression(...)` runs it.
- A plain string is literal data. Pass `cts.collection_query('orders')`, not the
  string `"cts:collection-query(...)"`.
- Read the method's signature for argument names: they can differ from the
  native function's.

| Task | Use |
| --- | --- |
| Build expressions | `mlclient.xquery.cts`, `fn`, `xdmp`, `xs` |
| Build REST queries and options | `mlclient.search.sq`, `opt` |
| REST search | `ml.search.documents(query)`, `ml.search.report(query)` |
| Run an expression | `ml.eval.expression(expression)` |
| CTS service models | `CtsService(ml.rest)`, `AsyncCtsService(ml.rest)` |

## Paths, positions and results

```python
from mlclient.xquery import cts, fn, xpath

path = xpath('/Q{https://example.com/orders}order/Q{https://example.com/orders}amount')
name = fn.qname('https://example.com/orders', 'amount')
expression = cts.values(reference, query=query).pos([1, 20])   # one-based, inclusive
```

- `xpath()` only accepts valid extraction paths; use `fn.qname` for dynamic
  expanded names. A path reference also needs the database's path-namespace
  mapping.
- `.pos([first, last])` is one-based and inclusive, not a Python slice.
- Keep results as returned: `SearchHit` carries source and content, `ValueHit` its
  frequency; raw eval results are `[]`, a scalar or a list. Keep binary bytes
  and models until you serialize them on purpose.
- `expression.compile()` shows the code and external variables; run through
  `ml.eval.expression`, not a hand-built HTTP call.

## Combining queries

- CTS query objects are immutable and implement the REST search contract:
  `query.to_json()`, `query.to_xml()`, `query.to_combined_query(...)`.
- Combine with `&`, `|`, `~`; Python `and` / `or` do not combine queries.
- `sq` holds structured-query factories, `opt.options(...)` immutable options.
- Serialization checks the query locally, not that the server has the indexes.
  See [REST search](search.md).

## Async details

- Reuse one open async client per connection context, and use bulk document
  calls before one request per URI. Concurrency pattern:
  [Async](python-cli.md#async-fewer-requests-first-then-concurrency).
- Bound the number of tasks, not only connections: a semaphore does not limit
  millions of already-created tasks. Use the worker pool in [templates](templates.md).
- `read_stream` is an async iterator over a response that can still be buffered.
  `await AsyncLogsService.get()` returns an ordinary iterator of in-memory values.
- Use `aiofiles` for sustained file work and `asyncio.to_thread` for bounded sync
  helpers; heavy CPU parsing blocks the event loop.
- Keep input context with a failed task for retry and reports, without secrets.

See [URI workflows](uri-workflows.md), [documents](documents.md),
[configuration](configuration.md) and [extensions](extensions.md).
