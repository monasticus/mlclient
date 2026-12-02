# Plan a query from the requested result

Pick the cheapest MLClient call that returns what was asked, then check the index
and fragment assumptions in [search](search.md).

| Need | MLClient call |
| --- | --- |
| A known URI | `ml.documents.read(uri)` / `ml.documents.exists(uri)` |
| Documents, URIs or a report for a query | `ml.search(...).documents/uris/report` |
| Approximate size | `ml.eval.expression(cts.estimate(query))` |
| Exact number of matches | `ml.eval.expression(fn.count(cts.search(query=query, options=['filtered'])))` |
| URI candidates, cursor paging | `cts.uris(...)` via eval, see [URI workflows](uri-workflows.md) |
| Distinct values, facets, sum/avg | `ml.search(...).values/aggregate` or `cts.values(...)` |
| Joined rows across entities | Optic/TDE through `ml.http` (`/v1/rows`) or eval |

## Estimate or exact count

```python
from mlclient.xquery import cts, fn

query = cts.and_query([cts.collection_query('orders'), cts.word_query('coffee')])
estimate = ml.eval.expression(cts.estimate(query))
exact = ml.eval.expression(
    fn.count(cts.search(query=query, options=['filtered']))
)
```

- `cts:estimate` is fast but counts index candidates (fragments); it can exceed
  the exact count. `filtered` is exact but reads the documents.
- State which one you report; never present an estimate as the exact count.
- Use filtered search by default. Unfiltered is correct only when the indexes
  and fragment model resolve the whole predicate without false positives.
- Count a union with one `or_query`, not by adding separate counts (overlaps
  are counted twice).

## Index, fragment and value pitfalls

- Range queries, `values` and aggregates fail without a matching range index
  (scalar type, QName or path, collation), and word queries fail with
  `Searches not enabled` when the database (or field) has `word-searches` off;
  a missing word position or similar only makes filtering more expensive. Check the database properties first:
  [index discovery](search.md#discover-before-choosing-a-query).
- Two conditions in one AND can match different sibling objects of the same
  fragment. For same-element correlation use an element-scoped query on a
  filtered subtree, and test it on a counterexample.
- Lexicon frequencies are fragment or item frequencies (`frequency=` on
  `values`), not document counts or array lengths. Check an aggregate against a
  small dataset with duplicates and missing values.
- `cts.element_query` matches inside any element of that name, not the document
  root. For a document root use a searchable XPath in `expression` or, on
  MarkLogic 11+, `cts:document-root-query`.

General background: MarkLogic "Query Performance and Tuning" and "Search
Developer's Guide".

## Order, pages and cost

- Fetch a bounded page (`pos=[1, 25]`) and project only the needed data; use
  `score-zero` when relevance does not matter.
- A nonunique sort key needs a tie-breaker; live pages can shift between
  requests, so page a stable view with a snapshot `timestamp`
  ([search](search.md)) or with a URI cursor.
- Deep offsets rescan the preceding results; their cost grows with the offset.
- Server cost is not client cost: measure `xdmp:plan` and query meters (REST
  search with `opt.return_metrics(True)`) for the server side, and wall-clock
  time for the whole call. Compare equivalent results under the same data,
  permissions and cache state.
- Concurrent copies of an expensive query load the server more, not faster;
  bound them with the worker-pool template (see
  [Async](python-cli.md#async-fewer-requests-first-then-concurrency)).

For huge URI sets see [URI workflows](uri-workflows.md); for data that does not
fit fragments see [data models](data-models.md).
