# Adaptable templates

Copy the smallest relevant asset into the project and replace the environment,
connection, collection and database values. The Python templates are functions to
call from your script; none runs by itself.

```python
import asyncio
from concurrent_eval import evaluate

results = asyncio.run(
    evaluate('dev', 'content', ['Documents', 'Modules'], 'query.xqy', concurrency=8)
)
```

| Template | Use it for | Call |
| --- | --- | --- |
| [concurrent_eval.py](../assets/concurrent_eval.py) | One query file in many databases; a pool of `concurrency` workers, Python 3.10+ | `await evaluate('dev', 'content', databases, query_file, concurrency=8)` |
| [export_documents.py](../assets/export_documents.py) | Export known URIs and their metadata in batches | `await export('dev', 'content', uris, './export', batch_size=100)` |
| [uri_pages.py](../assets/uri_pages.py) | URI-lexicon pages through a cursor, with builders | `async for page in uri_pages(ml, query, batch_size=1000)` |
| [forest_partitions.xqy](../assets/forest_partitions.xqy) | Primary-forest scopes per host, for privileged host workers | `await ml.eval.file(path, database=database)` |
| [search_page.xqy](../assets/search_page.xqy) | A page of URIs of a collection without the URI lexicon | `ml eval search_page.xqy --var collection=products --var start=1 --var size=25` |
| [custom_resources.py](../assets/custom_resources.py) | A service over an installed REST resource | `ml.catalog.create/read/update(...)` |
| [custom_api.py](../assets/custom_api.py) | The same catalog at its own HTTP route, sync and async | `ml.catalog.create/read/update(...)` or `ml.rest.catalog.get/post/put(...)` |
| [catalog-server/](../assets/catalog-server/) | XQuery library, resource adapter, module and rewriter | Deploy only when asked; [extensions](extensions.md) |
| [suggestion.md](../assets/suggestion.md) | A CLI or Python feature proposal | Fill in via [suggest](suggest.md) |

What each template guarantees:

- `concurrent_eval.py`: at most `concurrency` evaluations and connections; a
  repeated database runs once; results come back in input order. On the first
  failure it cancels and awaits the other workers before closing the client
  (`run_all`, reusable for other work). Pattern:
  [Async](python-cli.md#async-fewer-requests-first-then-concurrency).
- `export_documents.py`: `DocumentsWriter` writes `/dir/doc.xml` and `dir/doc.xml`
  alike to `output/dir/doc.xml`. A document whose content or metadata sidecar path
  would leave the output directory (symlinks included) raises `ValueError`;
  documents before it are already written. Large documents need a smaller
  `batch_size`; existing files are replaced.
- `uri_pages.py`: takes a CTS builder expression, not XQuery text; the client stays
  open and owned by the caller. Pages come in lexicon order.
- `forest_partitions.xqy`: needs cluster-topology privileges; run it in the target
  content database. Replica forests are excluded. See [URI workflows](uri-workflows.md).
- `search_page.xqy`: returns `{"estimated-documents": N, "uris": [...]}`; `size`
  must be 1 to 1000. It is a filtered document-order search.

Run these as `asyncio.run(main())` at an entry point, or await them inside a running
loop; wrap in `asyncio.wait_for` for an overall deadline. For bulk writes and
transactions see [documents](documents.md), for index references and aggregates
[search](search.md), for transport policy [configuration](configuration.md). Keep an
existing project abstraction rather than replacing it with a template.
