# Documents

`ml.documents` is the higher-level
[DocumentsService][mlclient.services.DocumentsService] for
`/v1/documents`. It exposes `read`, `write` (create or update), `delete` and
`patch_metadata` (change metadata without reading it), all working with typed
[`Document`][mlclient.models.Document] models instead of raw multipart bodies,
and `exists` to check a single URI without downloading the document.

`read`, `write` and `delete` accept one URI or many. Every operation takes an
optional `database` and a `txid` to run inside a [transaction](transactions.md).
`read` and `write` also carry metadata and apply [content transforms](#transforms);
`read` can read [at a point in time](#point-in-time-reads); `write` and `delete`
also handle temporal collections.

Before the operations, two models are worth knowing: [`Document`][mlclient.models.Document] (what `read`
returns and `write` accepts) and [`Metadata`][mlclient.models.Metadata].

## The `Document` model

### Types

A document is one of five typed subclasses, chosen by content:

| Subclass          | Content type                    | `content_string` | `content_bytes` |
|-------------------|---------------------------------|:----------------:|:---------------:|
| [`XMLDocument`][mlclient.models.XMLDocument]     | `lxml.etree._ElementTree` / `_Element` / `str` / `bytes` | yes              | yes             |
| [`JSONDocument`][mlclient.models.JSONDocument]    | `dict` / `str` / `bytes`        | yes              | yes             |
| [`TextDocument`][mlclient.models.TextDocument]    | `str` / `bytes`                 | yes              | yes             |
| [`BinaryDocument`][mlclient.models.BinaryDocument]  | `bytes`                         | `None`           | yes             |
| [`MetadataDocument`][mlclient.models.MetadataDocument]| none (metadata only)            | `None`           | `None`          |

### Building a document

`Document.create` infers the type from the content and the URI extension:

```python
>>> from mlclient.models import Document

>>> type(Document.create("/doc-1.xml", "<root><child>data</child></root>")).__name__
'XMLDocument'

>>> type(Document.create("/doc-2.json", {"root": {"child": "data"}})).__name__
'JSONDocument'
```

The typed factories `Document.xml`, `Document.json`, `Document.text` and
`Document.binary` force a type instead of inferring one - use them when the URI
extension would mislead the inference (`.log` text, `.dat` binary):

```python
>>> type(Document.text("/notes/2024-01.log", "line one\nline two")).__name__
'TextDocument'
```

`Document.metadata_update` builds a [`MetadataDocument`][mlclient.models.MetadataDocument] for a metadata-only
change - see [Update only the metadata](#update-only-the-metadata).

`doc.copy` returns a new document with any of `content`, `uri`, `metadata` or
`temporal_collection` replaced. `doc.copy(metadata=None)` drops the metadata, so
writing the copy changes the content only - otherwise the metadata you read
is written back, undoing changes made since:

```python
>>> doc = Document.create("/doc-1.xml", "<root/>", metadata=Metadata(quality=2))
>>> doc.copy(uri="/doc-1-copy.xml").metadata.quality
2
>>> doc.copy(metadata=None).metadata.given
frozenset()
```

### Inspecting a document

Whatever the subclass, the same accessors read it back. `content` is typed per
subclass (`dict` for JSON, `lxml.etree._ElementTree` for XML); `content_string` and
`content_bytes` give the serialized forms:

```python
>>> doc = Document.create("/doc-2.json", {"root": {"child": "data"}})

>>> doc.uri
'/doc-2.json'

>>> doc.doc_type
<DocumentType.JSON: 'json'>

>>> doc.content
{'root': {'child': 'data'}}

>>> doc.content_string
'{"root": {"child": "data"}}'
```

## The `Metadata` model

[`Metadata`][mlclient.models.Metadata] holds the five categories MarkLogic keeps beside a document:
`collections`, `permissions`, `properties`, `quality` and `metadata_values`.

### Given and unknown categories

A `Metadata` knows which categories it gives. A category you do not set is
unknown: its attribute is `None`, and [`write`](#write-create-or-update) keeps
what the database has for it.

```python
>>> from mlclient.models import Metadata

>>> metadata = Metadata(collections=["some-collection"], quality=2)
>>> metadata.collections
['some-collection']
>>> metadata.permissions is None
True
>>> metadata.given
frozenset({'collections', 'quality'})
>>> metadata.to_json()
{'collections': ['some-collection'], 'quality': 2}
```

Metadata read from the database gives all five categories. Assigning an
attribute gives that category; an empty value (`[]`, `{}`) gives it empty.

### Changing categories

Verbs change one category in place: `add_collections`, `delete_collections`,
`put_properties`, `delete_properties`, `put_metadata_values`,
`delete_metadata_values`, and for permissions:

| Verb | Effect |
|---|---|
| `add_permissions({"role": "read"})` | adds the capabilities to the role, keeping its others |
| `put_permissions({"role": ["read"]})` | sets the role's capabilities exactly; `[]` removes the role |
| `delete_permissions("role")` | removes whole roles |

```python
>>> from mlclient.models import Permission

>>> metadata = Metadata(permissions=[Permission("app-reader", {Permission.READ})])
>>> metadata.add_permissions({"app-writer": "update"})
>>> metadata.put_permissions({"app-reader": ["read", "update"]})
>>> metadata.permissions
[Permission(role_name='app-reader', capabilities={'read', 'update'}), Permission(role_name='app-writer', capabilities={'update'})]
```

A verb on an unknown category raises `ValueError`: it cannot add to values it
has not seen. Read the document with its metadata first, or send the change
with [`patch_metadata`](#change-metadata-without-reading).

A [`Permission`][mlclient.models.Permission] is immutable; build a new one to
change it.

### Equality

Two `Metadata` are equal when they give the same categories with the same
values. `Metadata(collections=["a"])` is not equal to the five categories read
back from the database, even when the others are defaults.

### XML trees and local XPath

XML documents use [lxml](https://lxml.de/) trees and elements. Pass `str`, `bytes`,
`lxml.etree._Element` or `_ElementTree` when constructing an XML document;
`.content` returns `_ElementTree`. Standard-library XML trees must be serialized
to bytes before being passed to these APIs. For static checking of these XML
types, install `types-lxml` in the application's development environment.

`doc.xpath()` evaluates XPath **1.0** locally. Prefix bindings are keyword
arguments, including for documents with a default namespace:

```python
from mlclient.models import Document

product = Document.xml(
    "/product.xml",
    '<product xmlns="urn:catalog"><name>Tea</name><stock>3</stock></product>',
)
assert product.xpath("p:name/text()", p="urn:catalog") == ["Tea"]
assert product.xpath("count(p:stock)", p="urn:catalog") == 1.0
assert product.xpath("boolean(p:stock > 0)", p="urn:catalog") is True
```

Node-set expressions return lists of lxml elements, ordinary strings or namespace
bindings. Scalar expressions return `str`, `float` or `bool`; the public
[`XPathResult`][mlclient.models.XPathResult] type describes both forms. Invalid
expressions or undefined prefixes raise `lxml.etree.XPathError` subclasses.
This local XPath is separate from MarkLogic's server-side XPath/XQuery.

Serialization uses lxml's namespace and empty-element conventions. Prefix
spellings and empty-tag spacing do not define XML value equality. Raw XML bytes
retain their original encoding declaration. Decoded strings are
parsed as Unicode text. Invalid XML raises `lxml.etree.XMLSyntaxError`.
Parsers do not load external DTDs or resolve external entities. Malformed input
is rejected rather than recovered. lxml's default depth and text-node size limits
apply to parsing; the library does not enable `huge_tree`. Mutating a parsed
document still requires
`invalidate()` before writing or reading its cached serialized form.

### Raw metadata

When you already hold a JSON or XML metadata payload, pass it as `raw` - the
format is auto-detected; the categories it contains are the given ones:

```python
>>> metadata = Metadata(raw=b'{"collections": ["some-collection"]}')
>>> metadata.collections
['some-collection']
```

`Document.create(..., metadata=...)` accepts a [`Metadata`][mlclient.models.Metadata], or the raw `bytes` /
`str` payload directly - see [Write with raw metadata](#write-with-raw-metadata).
Passing a `Metadata` to a document copies it: changing the original later does
not change the document.

## Read

`read` returns a single [`Document`][mlclient.models.Document] for a string URI, or a `dict` keyed by URI
for a collection of URIs.

### Read a single document

```python
>>> from mlclient import MLClient

>>> with MLClient() as ml:
...     doc = ml.documents.read("/doc-1.xml")

>>> doc.uri
'/doc-1.xml'

>>> doc.doc_type
<DocumentType.XML: 'xml'>

>>> doc.content_string
'<root><child>data</child></root>'
```

### Read multiple documents

A list, tuple or set of URIs returns a `dict` keyed by URI, each value typed
from its own content:

```python
>>> with MLClient() as ml:
...     docs = ml.documents.read(["/doc-1.xml", "/doc-2.json", "/doc-4.zip"])

>>> {uri: type(doc).__name__ for uri, doc in docs.items()}
{'/doc-1.xml': 'XMLDocument', '/doc-2.json': 'JSONDocument', '/doc-4.zip': 'BinaryDocument'}
```

### Read as string or bytes

`content_string` and `content_bytes` give the serialized forms of any
content-bearing document:

```python
>>> with MLClient() as ml:
...     doc = ml.documents.read("/doc-1.xml")

>>> doc.content_string
'<root><child>data</child></root>'

>>> doc.content_bytes
b'<root><child>data</child></root>'
```

### Read with metadata

Pass `category` to fetch metadata. The values are [`Category`][mlclient.models.Category] enum members (or
their string equivalents). `[Category.CONTENT, Category.METADATA]` returns the
content document with its `.metadata` populated:

```python
>>> from mlclient.models import Category

>>> with MLClient() as ml:
...     doc = ml.documents.read(
...         "/doc-1.xml",
...         category=[Category.CONTENT, Category.METADATA],
...     )

>>> doc.content_string
'<root><child>data</child></root>'

>>> doc.metadata.to_json()
{'collections': [], 'permissions': [], 'properties': {}, 'quality': 0, 'metadataValues': {}}
```

### Read metadata only

Dropping `Category.CONTENT` returns a [`MetadataDocument`][mlclient.models.MetadataDocument] - no content body, just
the requested metadata categories:

```python
>>> with MLClient() as ml:
...     doc = ml.documents.read("/doc-1.xml", category=[Category.COLLECTIONS])

>>> doc
<mlclient.models.MetadataDocument object at 0x7f9200929e20>

>>> doc.content_string is None
True

>>> doc.metadata.collections
['some-collection']
>>> doc.metadata.quality is None
True
```

### Stream a large URI list

For multiple URIs, `read` returns a `dict` keyed by URI. `read_stream` returns an
iterator: process each [`Document`][mlclient.models.Document] without first collecting all document models.
Each HTTP response is buffered before its documents are yielded; this is not
network streaming. Both methods split long URI lists into request batches.

```python
>>> from mlclient import MLClientManager

>>> mgr = MLClientManager("local")
>>> with mgr.get_client() as ml:
...     for doc in ml.documents.read_stream(["/doc-1.xml", "/doc-2.json"]):
...         print(doc.uri)
```

### Read from a custom database

```python
>>> from mlclient import MLClientManager

>>> mgr = MLClientManager("local")
>>> with mgr.get_client("my-app") as ml:
...     doc = ml.documents.read("/doc-1.xml", database="Documents")
```

## Check that a document exists

`exists` sends a `HEAD` request for one URI and returns `True` or `False` - no
content is transferred. It accepts `database` and `txid` like `read`; inside a
transaction, a document the transaction wrote but has not committed exists only
when its `txid` is passed.

```python
>>> with MLClient() as ml:
...     ml.documents.exists("/doc-1.xml")
True

>>> with MLClient() as ml:
...     ml.documents.exists("/missing.xml")
False
```

An error status (400 for an unknown database, 401 or 403, for example) raises
`httpx.HTTPStatusError`: a `HEAD` response carries no MarkLogic error body. To
read the headers themselves (`Content-Type`, `vnd.marklogic.document-format`,
`ML-Effective-Timestamp`), use `ml.rest.documents.head(uri)`; pass `category`
and `data_format` to it for the headers a metadata read would return.

## Reuse database and transaction settings

Call the service to create a scoped copy without sending a request:

```python
with MLClient() as ml:
    catalog = ml.documents(database="catalog")
    document = catalog.read("/product.json")
    default_database = catalog(database=None)
```

The shared [ServiceScope][mlclient.services.ServiceScope] holds `database` and
`txid`. The original service is unchanged. Per-operation `database=` and `txid=`
arguments override the scope; omitting them inherits it, and `None` clears a value.
Use `ml.documents(**txn)` for a series of operations inside a transaction. Async
services support the same scoping syntax.

## Write (create or update)

`write` sends a state: each document's content and the metadata it gives. The
rule for every metadata category:

| The document's metadata | After `write` |
|---|---|
| does not give the category (`None`) | the database keeps what it has |
| gives it with values | the category is exactly those values |
| gives it empty (`[]`, `{}`) | the category is emptied, or reset to your defaults |

Emptied collections and permissions go back to your user's default
collections and permissions, if it has any: `permissions=[]` can grant more
access than it seems, so remove roles with `delete_permissions` instead.

For a document stored with collections `['c1', 'c2']` and quality 3:

```python
>>> doc = Document.create("/doc-1.xml", "<root/>", metadata=Metadata(collections=["a"]))
>>> with MLClient() as ml:
...     ml.documents.write(doc)
...     ml.documents.read("/doc-1.xml", category="metadata").metadata.to_json()
{'collections': ['a'], 'permissions': [...], 'properties': {...}, 'quality': 3, 'metadataValues': {...}}
```

`write` accepts one [`Document`][mlclient.models.Document] or a list of them
and returns `None`. The call is all or nothing; a write that needs more than
one request runs in a transaction. See
[How `write` sends documents](../advanced/writing-documents.md) for the
requests it sends, their cost, temporal documents and the read permission it
relies on.

### Write content

A document without metadata changes the content only:

```python
>>> doc = Document.create("/doc-1.xml", "<root><child>data</child></root>")
>>> with MLClient() as ml:
...     ml.documents.write(doc)
```

### Write content with some metadata

Attach a [`Metadata`][mlclient.models.Metadata] giving the categories to set;
the others are kept:

```python
>>> from mlclient.models import Document, Metadata

>>> metadata = Metadata(collections=["some-collection"], quality=2)
>>> doc = Document.create("/doc-2.json", {"root": {"child": "data"}}, metadata=metadata)
>>> with MLClient() as ml:
...     ml.documents.write(doc)
```

### Empty a category

Give the category empty:

```python
>>> doc = Document.create("/doc-2.json", {"root": {}}, metadata=Metadata(properties={}))
>>> with MLClient() as ml:
...     ml.documents.write(doc)
```

### Write with raw metadata

`metadata` also accepts a raw JSON/XML payload as `bytes` or `str`, skipping the
[`Metadata`][mlclient.models.Metadata] model entirely; the categories in the
payload are the given ones:

```python
>>> doc = Document.create(
...     "/doc-1.xml",
...     "<root><child>data</child></root>",
...     metadata=b'{"collections": ["some-collection"]}',
... )
>>> with MLClient() as ml:
...     ml.documents.write(doc)
```

### Update only the metadata

`Document.metadata_update` builds a [`MetadataDocument`][mlclient.models.MetadataDocument] that changes the
categories it gives without touching the content. The document must exist:

```python
>>> metadata = Metadata(collections=["some-collection"])
>>> doc = Document.metadata_update("/doc-2.json", metadata)
>>> with MLClient() as ml:
...     ml.documents.write(doc)
```

### Read, modify and write

A read and a write are two calls; another client can change the document in
between. Wrap both in a [transaction](transactions.md), or send the change
itself with [`patch_metadata`](#change-metadata-without-reading):

```python
>>> with MLClient() as ml:
...     with ml.transaction() as txn:
...         doc = ml.documents.read("/doc-2.json", category="metadata", **txn)
...         doc.metadata.add_collections("reviewed")
...         ml.documents.write(doc, **txn)
```

### Write multiple documents

```python
>>> doc_1 = Document.create("/doc-1.xml", "<root><child>data</child></root>")
>>> doc_2 = Document.create("/doc-2.json", {"root": {"child": "data"}})
>>> with MLClient() as ml:
...     ml.documents.write([doc_1, doc_2])
```

A URI given twice in one call raises `WrongParametersError` before any request.

### Bulk loads: `metadata_reset_ok`

Keeping metadata costs a read of the stored metadata. A load that does not
need it passes `metadata_reset_ok=True`: one bulk request, nothing read, and
every category a document does not give (or gives empty) goes back to the
server default. Properties are the exception: MarkLogic keeps them.
[`WriteDocumentsJob`][mlclient.jobs.WriteDocumentsJob] uses this by default.

A bare [`Metadata`][mlclient.models.Metadata] in the list is default metadata
for the documents after it that carry none of their own. It needs
`metadata_reset_ok=True`, and a document with its own metadata ignores it:

```python
>>> default_metadata = Metadata(collections=["some-collection"])
>>> doc_1 = Document.create("/doc-1.xml", "<root><child>data</child></root>")
>>> doc_2 = Document.create("/doc-2.json", {"root": {"child": "data"}})
>>> with MLClient() as ml:
...     ml.documents.write([default_metadata, doc_1, doc_2], metadata_reset_ok=True)
```

Metadata-only documents cannot be written with `metadata_reset_ok=True`.

### Write to a custom database

```python
>>> doc = Document.create("/doc-2.json", {"root": {"child": "data"}})
>>> with MLClient() as ml:
...     ml.documents.write(doc, database="Documents")
```

## Change metadata without reading

`write` sends a state; `patch_metadata` sends a change. For a document stored
with collections `['c1', 'c2']`:

| Call | Collections after |
|---|---|
| `write(Document.metadata_update(uri, Metadata(collections=["b"])))` | `['b']` |
| `patch_metadata(uri, add_collections="b")` | `['c1', 'c2', 'b']` |

`patch_metadata` takes one URI or many and keyword arguments per category: a
bare category name (`collections=`, `permissions=`, `properties=`, `quality=`,
`metadata_values=`) replaces it, the verbs (`add_collections`,
`delete_collections`, `add_permissions`, `put_permissions`,
`delete_permissions`, `put_properties`, `delete_properties`,
`put_metadata_values`, `delete_metadata_values`) modify it, with the same
meaning as on [`Metadata`](#changing-categories). A category cannot be both
replaced and modified in one call.

```python
>>> with MLClient() as ml:
...     ml.documents.patch_metadata(
...         ["/doc-1.xml", "/doc-2.json"],
...         delete_collections="pending",
...         add_collections="processed",
...         put_permissions={"app-reader": ["read"]},
...     )
```

Each document gets one request, atomic for that document, and nothing is
read. When a document fails, the call stops starting new ones and raises
[`PartialPatchError`][mlclient.exceptions.PartialPatchError]:
`patched` lists the documents changed, `failed` maps a URI to its error,
`unknown` lists documents whose outcome is unknown (no answer, or an
unexpected error), and `not_sent` the rest.
For many URIs use the [async client](async.md): it patches up to `concurrency`
documents at a time (8 by default).

## Delete

### Delete one or many documents

A string deletes one document; a list, tuple or set deletes many, split across
requests the same way `read` batches its URIs.

```python
>>> with MLClient() as ml:
...     ml.documents.delete("/doc-1.xml")

>>> with MLClient() as ml:
...     ml.documents.delete(["/doc-1.xml", "/doc-2.json", "/doc-4.zip"])
```

### Delete metadata categories

With `category`, the document stays but the listed metadata categories are
removed or reset to their defaults:

```python
>>> from mlclient.models import Category

>>> with MLClient() as ml:
...     ml.documents.delete(
...         "/doc-1.xml",
...         category=[Category.PROPERTIES, Category.COLLECTIONS],
...     )
```

### Delete from a custom database

```python
>>> with MLClient() as ml:
...     ml.documents.delete("/doc-1.xml", database="Documents")
```

## Transforms

`read`, `read_stream` and `write` take `transform` - the name of a transform
installed through `/v1/config/transforms` - and `transform_params`, a `dict`
sent as `trans:{name}` request parameters. MarkLogic applies the transform to
content only: on `read` every returned document is transformed while metadata
comes back unchanged, and on `write` the transformed content is what gets
stored. `transform_params` without `transform` raises `WrongParametersError`
before any request. `transform_params` is optional: `transform="my-transform"`
is enough when the transform does not need arguments.

```python
>>> with MLClient() as ml:
...     doc = ml.documents.read(
...         "/doc-1.xml",
...         transform="add-tag",
...         transform_params={"tag": "reviewed"},
...     )
...     ml.documents.write(doc, transform="add-tag", transform_params={"tag": "stored"})
```

## Point-in-time reads

`read` and `read_stream` take `timestamp` to read documents as they were at an
earlier point in time. Pass the `ML-Effective-Timestamp` of an earlier response,
for example a search report's `effective_timestamp`, to read the documents a
search found from the same snapshot even while other requests update them:

```python
>>> with MLClient() as ml:
...     report = ml.search().report("coffee", pos=[1, 100])
...     uris = [result["uri"] for result in report.results]
...     docs = ml.documents.read(uris, timestamp=report.effective_timestamp)
```

The same `timestamp` goes to every request of the operation, so a long URI list
split into several batches is still read from one snapshot. Without
`timestamp` each batch reads the latest state; the service does not pin a
snapshot on its own.

- The server must still retain that version. Once a merge removes it, the read
  fails with `XDMP-OLDSTAMP` - keep old versions with the database's merge
  timestamp when a snapshot has to outlive merges.
- A point-in-time read cannot run inside a transaction: `timestamp` together with
  a `txid` (passed or inherited from the service scope) raises
  `WrongParametersError` before any request.
- The timestamp applies to the REST server's default content database. MarkLogic
  12.1 ignores it when `database` names another database and returns the latest
  state.

## Temporal documents

`write`, `patch_metadata` and `delete` take `temporal_collection` to operate
on a [bitemporal](https://docs.marklogic.com/guide/temporal) document.
`patch_metadata(collections=[])` is rejected for a temporal document, as
MarkLogic would keep its collections; name them with `delete_collections`.

### Write into a temporal collection

Pass `temporal_collection` on every write of a temporal document; MarkLogic
rejects the write without it. A document's own `temporal_collection` must be
the same or `None`.

```python
>>> doc = Document.create("/doc-1.xml", "<root><child>data</child></root>")
>>> with MLClient() as ml:
...     ml.documents.write(doc, temporal_collection="temporal-collection")
```

### Set the system time

`system_time` (an ISO 8601 dateTime) overrides the system start time MarkLogic
would set for the insert or update. It requires `temporal_collection` - MarkLogic
ignores it otherwise, so the service raises `WrongParametersError` - and the
`temporal-statement-set-system-time` privilege.

```python
>>> with MLClient() as ml:
...     ml.documents.write(
...         doc,
...         temporal_collection="temporal-collection",
...         system_time="2026-01-01T00:00:00Z",
...     )
```

### Delete (close) a temporal document

Deleting within a temporal collection closes the current version - earlier
versions remain queryable:

```python
>>> with MLClient() as ml:
...     ml.documents.delete("/doc-1.xml", temporal_collection="temporal-collection")
```

### Wipe every version

`wipe_temporal=True` removes all versions instead of closing the latest:

```python
>>> with MLClient() as ml:
...     ml.documents.delete(
...         "/doc-1.xml",
...         temporal_collection="temporal-collection",
...         wipe_temporal=True,
...     )
```

## Within a transaction

`read`, `write`, `patch_metadata`, `delete` and `exists` accept a `txid` to run inside an open
multi-statement transaction. Pass the id explicitly, or spread a
[`TransactionService`][mlclient.services.TransactionService] with `**` to carry both the `txid` and its database. See
[Transactions](transactions.md) for the full lifecycle.

```python
>>> doc = Document.create("/doc-1.xml", "<root><child>data</child></root>")
>>> with MLClient() as ml:
...     with ml.transaction() as txn:
...         ml.documents.write(doc, **txn)
...         ml.documents.read("/doc-1.xml", txid=txn.id)
```
