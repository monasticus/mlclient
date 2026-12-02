# Documents, metadata and transactions

## Read and write

```python
from mlclient import MLClientManager
from mlclient.models import Document, Metadata

with MLClientManager('dev').get_client('content') as ml:
    one = ml.documents.read('/products/one.json', category=['content', 'metadata'])
    many = ml.documents.read(['/products/one.json', '/products/two.json'])
    print(one.uri, one.doc_type, one.content, one.metadata)
    replacement = Document.json(
        '/products/one.json', {'name': 'Coffee'},
        metadata=Metadata(collections=['products']),
    )
    ml.documents.write(replacement)
```

- A string URI returns one `Document`; a list returns a URI-keyed dict. The async
  service takes the same parameters.
- `.content` is parsed by document type (XML via ElementTree, JSON to Python
  values, binary stays bytes); `.content_bytes` keeps bytes; `.content_string` is
  for display. A metadata-only `category` yields no content.
- Build documents with `Document.xml/json/text/binary` (or `Document.create` to
  infer the type). `Document.metadata_update(uri, metadata)` writes metadata only.
- A list passed to `read` or `write` is one request, so prefer it to a loop.
- `Metadata` accessors are methods: `collections()`, `permissions()`,
  `properties()`. Permissions are `Permission('role', {'read', 'update'})` from
  `mlclient.models`. A `Document` is a value: `document.metadata` returns a copy,
  and changing it does not change the document.
- `write` goes through the bulk endpoint, which resets what a part leaves out: a
  content part without metadata resets collections, permissions and quality, and
  `Document.metadata_update` with a partial `Metadata` resets quality and clears
  metadata values. Properties survive both. To change one category, patch it; to
  rewrite metadata, read all of it, change it and write all of it back.

```python
add = {'patch': [{'insert': {
    'context': "/array-node('collections')", 'position': 'last-child',
    'content': 'reviewed',
}}]}
response = ml.http.request(
    'PATCH', '/v1/documents', params={'uri': uri, 'category': 'metadata'},
    body=add, headers={'Content-Type': 'application/json'},
)
ml.parser.raise_for_status(response)
```

- A metadata patch is atomic per document and keeps every other category;
  `PUT /v1/documents?uri=...&category=collections` replaces just that category
  (an empty list is ignored; clear one with `delete(uri, category='collections')`).

## Patch a document (raw HTTP)

```python
patch = {'patch': [
    {'replace': {'select': '/name', 'content': 'Coffee beans'}},
    {'insert': {'context': "/array-node('tags')", 'position': 'last-child', 'content': 'new'}},
]}
response = ml.http.request(
    'PATCH', '/v1/documents', params={'uri': uri}, body=patch,
    headers={'Content-Type': 'application/json'},
)
ml.parser.raise_for_status(response)
```

The body uses MarkLogic's patch format; `select` and `context` are XPath over the
JSON document; insert into an array through `array-node('name')`, since `/tags`
selects its items. An RFC 6902 body (`{"op": "replace", "path": ...}`) also returns
204 but changes nothing, so read the document back after a new patch.

Use `application/xml` for an XML patch. Without the header a dict body is sent as
form data. The named documents API has no PATCH (get/head/post/delete only); the
same raw route gives access to ETag / If-Match headers for optimistic
concurrency. A read-modify-write outside a transaction or an If-Match guard can
overwrite another writer. Patch format: MarkLogic "Partially Updating Documents".

## Check existence

```python
ml.documents.exists('/products/one.json')   # True on 200, False on 404
```

`exists` sends one HEAD. Only 404 means absent; permission, unknown-database,
transport and other errors propagate, so an unreachable server is never "absent".
Database and txid scope and the per-call `timeout` work as in `read`; inside a
transaction, uncommitted writes exist only for that transaction. Async:
`await ml.documents.exists(uri)`. For headers such as ETag or
ML-Effective-Timestamp use `ml.rest.documents.head(uri, ...)`, which returns a raw
response.

## Reuse a database and transaction scope

```python
with MLClientManager('dev').get_client('content') as ml:
    catalog = ml.documents(database='catalog')
    document = catalog.read('/products/one.json')
    default_database = catalog(database=None)
    with ml.transaction(database='catalog') as txn:
        scoped = ml.documents(**txn)
        document = scoped.read('/products/one.json')
```

Calling a service returns a new scoped copy without I/O. An omitted `database` or
`txid` inherits; `None` clears it; a per-call value overrides the scope. Eval and
invoke share this contract; REST search adds its own `SearchScope`.

## Transactions

```python
async with await ml.transaction(database='Documents', time_limit=60) as txn:
    await ml.documents.write([first_document, second_document], **txn)
    result = await ml.documents.read(first_document.uri, **txn)
```

Sync form: `with ml.transaction(...) as txn:`. The context manager commits on
success and rolls back on an exception. Pass `**txn` to every operation that
belongs to the transaction. `txn` holds `txid` and `database`, so do not also
pass `database=` next to `**txn`; raw `ml.http.request` takes it as `params=txn`.

- Keep the work of one transaction sequential; do not spread it over concurrent
  tasks or hold it open while waiting for a person.
- An HTTP timeout does not cancel or roll back the server work. Check the state
  before replaying a mutation whose outcome is unknown.

## Export and import

```python
from mlclient.io import DocumentsLoader, DocumentsWriter

# inside `async with MLClientManager(env).get_async_client(conn) as ml:`
docs = await ml.documents.read(uris, category=['content', 'metadata'])
await DocumentsWriter.write(docs.values(), './export')

loaded = DocumentsLoader.load('./export', uri_prefix='/archive')   # sync iterator
```

- `DocumentsWriter.write` is a coroutine; `DocumentsLoader.load` is a synchronous
  generator, so import in bounded batches.
- Binary content is preserved; metadata goes to `.metadata.json` / `.metadata.xml`
  sidecars, which the loader recognizes. A sidecar replaces the content
  extension (`/a.bin` -> `a.metadata.json`), so `/a.json` and `/a.xml` collide.
- The writer maps `/dir/doc.xml` and `dir/doc.xml` alike to `output/dir/doc.xml`
  and raises `ValueError` for a document whose path or sidecar would leave the
  output directory (`..`, `//`, symlinks); documents before it are already
  written. The loader gives both back as `/dir/doc.xml`, so URIs without a
  leading `/` need `uri.removeprefix('/')` on reimport. URIs differing only in
  case collide on a case-insensitive filesystem.
- `read_stream` yields models from one buffered HTTP response, so it is not
  unbounded streaming. For large exports chunk the URI list, flush each chunk to
  disk and cap bytes as well as count; select URIs with a narrow query
  ([URI workflows](uri-workflows.md)).
- A file export is not a database backup.

## Transforms, historical reads and temporal writes

```python
with MLClientManager('dev').get_client('content') as ml:
    product = ml.documents.read(
        '/products/one.json', transform='public-view',
        transform_params={'region': 'EU'},
    )
    snapshot_docs = ml.documents.read(uris, timestamp=report.effective_timestamp)
```

- `read`, `read_stream` and `write` accept `transform` and `transform_params`.
  The transform must be installed under `/v1/config/transforms`; parameters
  without a transform fail before any I/O. A read transform changes the returned
  content, a write transform the stored content; metadata is never transformed.
- `read` and `read_stream` accept `timestamp` (an earlier ML-Effective-Timestamp
  or a search report's `effective_timestamp`); it cannot combine with `txid` and
  targets the REST server's default content database, so use the connection of
  that database. Without a timestamp, batches do not share one snapshot. The
  server must still retain the version.
- `write` accepts `temporal_collection` and `system_time` (needs the system-time
  override and its privilege); `delete` accepts `temporal_collection` and
  `wipe_temporal`. Wiping removes all versions: use it only when the data
  lifecycle requires it.
- Named raw document Calls validate categories, formats and incompatible
  combinations locally; check each method signature instead of forwarding
  arbitrary REST parameters.

Docs: [documents](https://monasticus.github.io/mlclient/dev/guides/documents/),
[transactions](https://monasticus.github.io/mlclient/dev/guides/transactions/).
