# URI selection and large exports

## Choose the route by result size

1. Build a CTS query and estimate its size: `ml.eval.expression(cts.estimate(query))`.
   The estimate counts candidate fragments, not distinct URIs or exact matches.
2. Modest result: one `cts.uris(...).pos([1, N])` call. Do not read documents
   just to get their URIs.
3. Many results: cursor batches, written to a file incrementally.
4. Millions: one worker per host over fixed forest partitions (needs topology
   privileges and direct host routing); otherwise the serial cursor.

There is no universal count threshold: weigh URI length, response size, latency
and resources.

```python
from mlclient.xquery import cts

query = cts.and_query([
    cts.collection_query('orders'),
    cts.json_property_value_query('status', 'OPEN'),
])
estimate = await ml.eval.expression(cts.estimate(query))
uris = await ml.eval.expression(
    cts.uris(query=query, options=['document', 'item-order', 'ascending'])
       .pos([1, 1000])
)
```

- Build queries with the Python builders, never embedded XQuery strings.
- A single result is a string, several are a list, none is `[]`; normalize to a
  list where the workflow needs one.
- `cts:uris` needs the URI lexicon and returns index candidates: it does not
  filter loaded documents and takes no `filtered` option. For exact matches use
  filtered document search (more expensive) and extract the URIs; do not
  substitute it silently or enable an index automatically.

## Cursor: inclusive start plus one lookahead

[uri_pages.py](../assets/uri_pages.py) implements it:

```python
async with MLClientManager('dev').get_async_client('content') as ml:
    async for batch in uri_pages(ml, query, batch_size=1000):
        await write_batch(batch)
```

Algorithm:

- The first `start` is the empty string.
- Read `cts.uris(start=cursor, ...).pos([1, batch_size + 1])`.
- Emit the first `batch_size` entries; the extra one is the lookahead.
- Use the unemitted lookahead as the next `start` (the native start is
  inclusive, so the next page emits it). No lookahead means finished.
- Keep query, options and forest scope identical across pages.

Rules:

- Never page with `limit=N`, `skip=N`, growing offsets or by dropping the first
  entry; each loses or duplicates the boundary URI.
- Consume and release each batch. `list(...)` over all batches, or a task per
  URI, defeats the memory bound.
- The client buffers each HTTP response, so size batches by bytes, not just by
  item count.

## Host workers over fixed forest partitions

1. Capture the topology once with
   [forest_partitions.xqy](../assets/forest_partitions.xqy):
   `await ml.eval.file(path, database=database)`. It lists, per host, the primary
   forests of the target database; replicas are excluded.
2. Validate that the partitions are nonempty, disjoint and cover the intended
   forests. An empty forest list means all forests of the database, so never
   start a worker with one.
3. One worker per host; each keeps its forest-ID list for every cursor request
   and runs `uri_pages(..., forest_ids=[int(i) for i in host['forests']])`. The
   template returns forest IDs as JSON strings (they exceed JSON number
   precision); passing them unconverted fails with `XDMP-ARGTYPE`.
4. Route each worker to its host: `get_async_client(conn, host=host_address)`
   overrides the host and keeps the configured auth, TLS and port. Check that an
   App Server with the right database exists on every host and that a load
   balancer does not send everything to one node; forest scope alone does not
   guarantee local evaluation.
5. Bound concurrency and failure with the worker-pool template
   [concurrent_eval.py](../assets/concurrent_eval.py) (`run_all`); see
   [Async](python-cli.md#async-fewer-requests-first-then-concurrency).
   Cancel and await siblings before closing files or clients.
6. Write batches with `aiofiles`, one staging file per host (or one file behind an
   async lock). Publish final files atomically only after every worker succeeded;
   otherwise record a partial status. JSONL safely encodes unusual URI
   characters.

Per-host files are ascending, but their concatenation is not globally sorted
(use an external merge if order matters). Record the count, query, database,
forest scopes and each host's last cursor so a run can resume.

Requests read live data: writes, rebalancing or failover during the run change
the result set. Freeze the content for a reproducible export; a single timestamp
is not automatically valid across forests, requests or credentials.

Native reference: [cts:uris](https://docs.marklogic.com/cts:uris).
