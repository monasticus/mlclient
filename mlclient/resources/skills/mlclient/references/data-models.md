# Route a data-model task through MLClient

MLClient has no dedicated Optic, SPARQL, temporal or vector methods. Run native
code with `eval` and use REST endpoints for the rest.

```sh
ml eval -e dev -d Documents ./rows.xqy --var view=orders
ml http -e dev POST /v1/graphs/sparql Content-Type:application/sparql-query \
  Accept:application/sparql-results+json -b 'SELECT * WHERE { ?s ?p ?o } LIMIT 1'
```

```python
rows = ml.eval.file('rows.xqy', variables={'view': 'orders'}, database='Documents')
```

Put the Optic (or `sem:sparql`, `temporal:*`, `cts:*`) code in a `.xqy`/`.sjs`
file, declare its inputs as external variables and run it with `eval.file`
([xquery-recipes.md](xquery-recipes.md)). Do not look for an `ml.optic` method.

| Need | Route through MLClient | Learn the model |
| --- | --- | --- |
| Search snippets, facets, saved options | `ml.search.report`, `opt`; raw `/v1/config/query` | [search.md](search.md) |
| Rows, joins, aggregates (TDE views) | `eval.file` with Optic; REST rows endpoints | [Optic](https://docs.marklogic.com/guide/optic) |
| RDF and SPARQL | REST `/v1/graphs/sparql`, `/v1/graphs`; or eval `sem:` | [Semantics](https://docs.marklogic.com/guide/semantics) |
| Temporal documents | REST document/temporal contract; or eval `temporal:` | [Temporal](https://docs.marklogic.com/guide/temporal) |
| Geospatial, vector | CTS builders where present, otherwise eval | function pages below |
| Resource extensions and transforms | REST `/v1/resources/NAME` | [extensions.md](extensions.md) |
| Backup, forests, cluster | Named Manage APIs, then raw endpoints | [administration.md](administration.md) |
| Bulk data movement | bounded document batches ([documents.md](documents.md)) | Flux or MLCP for established pipelines |

## Rules that prevent mistakes

- Pick the REST verb, body and `Content-Type`/`Accept` for SPARQL and graphs
  from the version's contract in [endpoints.md](endpoints.md); query and update
  use different forms.
- Pass RDF values, view names and dates as external variables so IRIs,
  literals and datatypes keep their types; never format them into query text.
- Check the TDE template and temporal axes deployed in the content database's
  associated schemas and range indexes, not only the source files.
- Ordinary document writes do not create temporal versions: use the temporal
  APIs.
- XCC/XDBC is a different protocol, not another port for MLClient's HTTP.

Function pages: `https://docs.marklogic.com/12.0/FUNCTION`, for example
[sem:sparql](https://docs.marklogic.com/12.0/sem:sparql).
