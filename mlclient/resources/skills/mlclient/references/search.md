# Search, values and CTS

## Search documents over REST

```python
from mlclient import MLClient
from mlclient.search import opt, sq
from mlclient.services import SearchScope
from mlclient.xquery import cts

query = sq.collection('products') & sq.term('coffee') & ~sq.term('decaf')
options = opt.options(opt.page_length(20), opt.return_metrics(True))
with MLClient() as ml:
    products = ml.search(collection='products', options=options)
    documents = products.documents(query, pos=[1, 10], category=['content', 'metadata'])
    uris = products.uris(cts.word_query('coffee'), pos=[1, 10])
    report, documents = products.documents_with_report('coffee', pos=[1, 10])
    print(report.total, report.facets, report.metrics)
    snapshot = products(timestamp=report.effective_timestamp)
    next_page = snapshot.report('coffee', pos=[11, 20])
    archived = products.uris(query, scope=SearchScope(collection='archive'))
```

`ml.search` / `AsyncMLClient.search` uses `/v1/search` and `/v1/values` and
evaluates no code. It needs `rest-reader`; another database also needs
`xdmp-eval-in`. Use CTS eval (below) only for searchable XML subtrees or native
XQuery composition.

| Operation | Result |
| --- | --- |
| `documents(query)` | `list[Document]`, first page |
| `uris(query)` | `list[str]`, first page, no content requested |
| `report(query)` | `SearchReport`: native JSON results and snippets, facets, metrics, total |
| `documents_with_report(query)` | `(SearchReport, list[Document])`, one request |
| `values(name, query)` | `list[ValueHit]` (typed value, frequency) |
| `tuples(name, query)` | `list[TupleHit]` |
| `aggregate(name, function, query)` | parsed scalar |

- `pos` is one-based and inclusive: `1`, `[1, 10]`, `[11, 20]`. Without it a page
  is the inline `page-length`, else 10. The `page-length` of installed options is
  ignored for multi-document reads, so always pass `pos`.
- Report snippets are not the original documents.
- Pages without a `timestamp` can drift while content changes. A snapshot reuses
  the same criteria, options and `effective_timestamp`; the server must retain
  that timestamp.
- A scope override does not remove filters inside the query: `products.uris(query,
  scope=SearchScope(collection='archive'))` still applies a collection filter
  that `query` itself contains.
- Async awaits the operations, not building or scoping:
  `await ml.search(collection='products').uris('coffee', pos=[1, 20])` inside
  `async with MLClientManager(env).get_async_client(conn) as ml:` (see
  [Async](python-cli.md#async-fewer-requests-first-then-concurrency)).

## Query inputs and options

```python
combined = sq.collection('products').to_combined_query(
    options=opt.options(opt.page_length(20)), qtext='coffee',
)
documents = ml.search.documents(combined, pos=[1, 10])
```

- A query is an `sq` structured query, a CTS query object, a `qtext` string, or a
  native dict `{'query': ...}`, `{'ctsquery': ...}` or `{'search': ...}`. A
  JSON-encoded string is still `qtext`; `None` matches everything.
- Compose builders with `&`, `|`, `~`, not Python `and`/`or`. `to_json()` and
  `to_xml()` serialize locally; both vocabularies have `to_combined_query`.
- `ml.search(options=...)` takes an installed options name, an inline dict
  **without** the outer `{'options': ...}`, or `SearchOptions` built with
  `opt.options(...)` (constraints, range indexes, sorts, facets, buckets,
  snippets, extraction, grammar). Options do not create indexes.
- Scope fields: `database`, `txid`, `collection`, `directory`, `forest_name`,
  `options`, `timestamp`. `ml.search(...)` returns a new scoped service without
  I/O. Precedence: service scope < per-call `scope=SearchScope(...)` < per-call
  `database=` / `txid=`. Omitted inherits, `None` clears. Per-call options
  override combined options, which override service options; unmatched inline
  members are kept. Pass `**txn` inside a transaction.
- Every operation takes a transport `timeout`; documents and reports take
  `transform` / `transform_params` that must keep the native result shape.

## Values, tuples and aggregates

```python
price = opt.range_(sq.json_property('price'), 'xs:decimal')
options = opt.options(opt.values('price', price))
with MLClient() as ml:
    products = ml.search(collection='products', options=options)
    prices = products.values('price', sq.term('coffee'), pos=[1, 20], frequency='item')
    total = products.aggregate('price', 'sum', sq.term('coffee'))
```

- The range index must exist, and the named options must define the `values` or
  `tuples` entry you call; `values` rejects a tuples definition (use `tuples`).
- `frequency='item'` counts occurrences, `'fragment'` matching fragments.
  Values come in index order; for the most frequent first define
  `opt.values(name, index, options=['frequency-order', 'descending'])`. The
  built-in `'collection'` and `'uri'` lexicons work as the index, so
  `opt.values('colls', 'collection', options=[...])` ranks collections without eval.
  `direction` sorts the lexicon; `limit` bounds the subset before `pos` pages it.
- Aggregates include sum/avg/count/min/max and the statistical functions; native
  plugins also need `aggregate_path`.
- Pass CTS **objects**, structured queries or `qtext` to these calls. Raw CTS
  JSON (also inside a combined dict) is rejected.
- Raw responses: `ml.rest.search.get/post/delete` and
  `ml.rest.values.get_list/get/post` return `httpx.Response`. Deleting by
  collection or directory needs an explicit selector; deleting a whole database
  needs `clear_database=True` (checked before any I/O).

## CTS builders and services

```python
from mlclient.services import AsyncCtsService

# inside an open AsyncMLClient `ml`
cts = AsyncCtsService(ml.rest)
query = cts.and_query([
    cts.collection_query('products'),
    cts.word_query('coffee'),
])
hits = await cts.search(query=query, pos=[1, 25], options=['filtered'])
uris = await cts.uris(query=query, pos=[1, 25])
estimate = await cts.estimate(query=query)
```

- Builders make expressions without I/O; execution methods send the request.
  `CtsService` is the sync twin. The same pure builders live in
  `mlclient.xquery` (`cts`, `fn`, `xdmp`, `xs`, `xpath`) and run through
  `ml.eval.expression`. There is no `.cts` property on the client.
- `search` returns `list[SearchHit]` (content, score, source_uri, source_path);
  `uris` a list of strings; `values` a list of `ValueHit`. CTS methods always
  return a list (`[]` when empty), unlike eval's empty/scalar/list parsing.
- Without `pos` CTS returns every match, REST search only one page. `pos` is
  one-based and inclusive: `[1, 25]`, then `[26, 50]`.

```python
cts = AsyncCtsService(ml.rest, namespaces={'p': 'https://example.com/products'})
hits = await cts.search(
    expression='/p:catalog/p:product', query=cts.word_query('coffee'),
    xpath='p:title', pos=[1, 10],
)
reference = cts.json_property_reference('price')
values = await cts.values(reference, query=query, pos=[1, 20])
total = await cts.sum_aggregate(reference, query=query)
```

- `expression` sets the searchable subtree; `xpath` projects from the hits AFTER
  pagination and may return zero or several nodes per hit; `hit.xpath` runs
  locally on XML already returned. Keep filtering on for nested paths.
- References: `element_reference` (declare the namespace), `path_reference`,
  `field_reference`, `json_property_reference`; add collation or type options to
  select the intended index. Check the exact signatures in the installed version.
- To preserve index order after a path step, project per hit with `!` or an
  explicit FLWOR; do not re-sort in Python what a range index can sort. For
  analytics over TDE views use Optic (`/v1/rows` through `ml.http`).

## Discover before choosing a query

```sh
ml http get /manage/v2/databases/Documents/properties -c manage format=json -e dev
ml http get /manage/v2/databases/Documents -c manage view=describe-indexes format=json -e dev
```

- `/v1/config/indexes` lists only indexes referenced by installed query options,
  not the database's indexes.
- Check `word-searches` (and fields, which have their own) before word or term
  queries: without them `sq.term`, `cts.word_query` and qtext words fail with
  `XDMP-SEARCH ... Searches not enabled`, filtered or not. Use value or range
  queries, or a field with word searches, instead.
- In JSON properties an empty index list is omitted, not `[]`.

- Find the content database behind the REST connection, and read the deployed
  state with `ml.manage.databases.get_properties('Documents', data_format='json')`;
  `ml-config/databases/*.json` in an ml-gradle project shows intent only.
- Match QName, path, scalar type and collation exactly, and confirm reindexing is
  finished. Create an index only when a configuration change was requested.
- Return the smallest shape: estimate, URIs, values, projected nodes, then
  documents.
- URI and collection lexicons are needed by `cts:uris` and collection
  enumeration; range queries, values, ordering and aggregates need the range
  index, and a missing one raises an error.
- Prefer one query with a value sequence or `or_query` over adding separate
  counts, which double-count.

Operation choice, fragment correlation and counting: [query planning](query-planning.md).
URI cursors and file exports: [URI workflows](uri-workflows.md). Python-only
composition: [builders](python-builders.md).

Docs: [search](https://monasticus.github.io/mlclient/dev/guides/search/),
[XQuery builders](https://monasticus.github.io/mlclient/dev/advanced/xquery-api/),
[cts:search](https://docs.marklogic.com/12.0/cts:search),
[cts:values](https://docs.marklogic.com/12.0/cts:values),
[query performance](https://docs.marklogic.com/guide/performance).
