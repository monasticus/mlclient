# REST extensions

`ml.resources` is the [ResourcesService][mlclient.services.ResourcesService]: it
calls a resource service extension (a REST extension) installed in the REST API
instance of the connection, at `/v1/resources/{name}`, and returns the result
parsed into Python, the same way [`ml.eval`](eval.md) does.

```python
>>> from mlclient import MLClient

>>> with MLClient() as ml:
...     report = ml.resources.get("sales-report", {"year": 2026})
>>> report
{'year': '2026', 'total': 1250}
```

The service has one operation per HTTP method an extension can implement:
`get`, `post`, `put` and `delete`. Each runs the extension function of that
method, so calling a method the extension does not implement fails. The
extension must already be installed; mlclient only calls it. Select the
[connection](clients.md) whose REST App Server has it installed.

The result is parsed by its content type: JSON becomes a `dict` or `list`, XML an
element tree, text a `str` and binary content `bytes`. An extension returning
several documents answers with `multipart/mixed`, which becomes a list with one
item per document; no content becomes `[]`.

Calling requires the `rest-reader` privilege, and `rest-writer` for `post`,
`put` and `delete`.

## Pass parameters

Pass the extension's parameters as a dict, by the names the extension reads.
MarkLogic expects them with the `rs:` prefix, which the service adds; a name that
already starts with `rs:`, for example copied from a URL, is sent unchanged.

| Python value | Sent as | The extension receives |
| --- | --- | --- |
| `{"year": 2026}` | `rs:year=2026` | `"2026"` |
| `{"draft": True}` | `rs:draft=true` | `"true"` |
| `{"tag": ["a", "b"]}` | `rs:tag=a&rs:tag=b` | the sequence `("a", "b")` |
| `{"rs:year": 2026}` | `rs:year=2026` | `"2026"` |
| `{"year": None}` | nothing | no value |

A value is a single value or a list of single values: a dict, a set or a nested
list, and a name given both with and without `rs:`, raise
[`WrongParametersError`][mlclient.exceptions.WrongParametersError].

```python
>>> from mlclient import MLClient

>>> with MLClient() as ml:
...     ml.resources.get("sales-report", {"year": 2026, "region": ["EU", "US"]})
```

## Send a body

`post` and `put` take a body as their second argument, and parameters as their
third:

| Body | Sent as |
| --- | --- |
| `dict` or `list` | JSON (`application/json`, or the given `content_type`) |
| `str` or `bytes` | unchanged; JSON/XML is detected locally, otherwise `str` is text/plain and `bytes` application/octet-stream |
| a [`Document`][mlclient.models.Document] | its content, with the content type of its URI extension, or of its document type when the URI is missing |
| a list of `Document`s | `multipart/mixed`, one part per document |
| `None` (default) | no body; the extension still runs |

A list holds either `Document`s or JSON values, not both.

```python
>>> from mlclient import MLClient
>>> from mlclient.models import JSONDocument, XMLDocument

>>> with MLClient() as ml:
...     ml.resources.post("orders", {"sku": "A-1", "quantity": 2}, {"notify": True})
...     ml.resources.put("catalog", "<item id='A-1'/>")
...     ml.resources.post(
...         "import",
...         [JSONDocument({"sku": "A-1"}), XMLDocument("<item id='A-2'/>")],
...     )
```

The extension receives each part of a multipart body as one input document.

`content_type` overrides automatic detection. Detection parses the local body;
it adds no HTTP request, but its CPU cost grows with the body size. Pass an
explicit type for large payloads or ambiguous text to skip detection. Documents
already carry a type and do not need this detection.

## Ask for a format

An extension that answers in several formats reads the requested types from its
context (`accept-types` in XQuery). Pass `accept` as a short name (`json`,
`xml`, `html`, `text` or `csv`, case-insensitive) or a full Accept header such
as `application/vnd.catalog+json` or `text/csv;q=0.9, */*;q=0.1`. The resource endpoint has no `format` parameter,
so the value is sent only as the `Accept` header. The extension decides what it
returns, and the result is parsed by the type it returns:

```python
with MLClient() as ml:
    report = ml.resources.get("sales-report", {"year": 2026}, accept="csv")
```

Without `accept` no `Accept` header is sent, and the extension's
`accept-types` is empty.

## Reuse database and transaction settings

Call the service to create a scoped copy without sending a request:

```python
with MLClient() as ml:
    catalog = ml.resources(database="catalog")
    report = catalog.get("sales-report", {"year": 2026})
```

The scope works as in [`ml.eval`](eval.md#reuse-database-and-transaction-settings):
per-operation `database=` and `txid=` override it, and `None` clears a value.
Spread a [`TransactionService`][mlclient.services.TransactionService] with `**`
to run the extension inside a [transaction](transactions.md):

```python
with MLClient() as ml:
    with ml.transaction() as txn:
        ml.resources.post("orders", {"sku": "A-1"}, **txn)
```

## Errors

A failure MarkLogic describes raises
[`MarkLogicError`][mlclient.exceptions.MarkLogicError] with its message, for
example for an extension that is not installed (`RESTAPI-INVALIDREQ`) or a
method it does not implement. Invalid input that mlclient can see before
sending, such as a nested extension parameter value, raises
[`WrongParametersError`][mlclient.exceptions.WrongParametersError] and sends
no request.

## Timeouts and retries

Every operation accepts `timeout`, which overrides the client's
[timeout](../advanced/http/timeouts.md) for that request only. A read timeout
stops the client from waiting; the extension may still be running and an update
may still commit.

The [default retry policy](../advanced/http/retries.md#default-policy) treats
`GET`, `PUT` and `DELETE` as idempotent, so `get`, `put` and `delete` are
retried after a `429`, `502` or `503` response or a dropped connection; `post`
runs once. An extension whose `PUT` or `DELETE` must not run twice needs a client
created with `retry=0`.

## Raw responses

[`ml.rest.resources`][mlclient.api.ResourcesApi] returns a raw
[`httpx.Response`](https://www.python-httpx.org/api/#response). Its parameters
are already prepared for HTTP: include `rs:` in extension parameter names, and
serialize the body yourself. Calls and raw APIs do not prefix parameters, infer
Content-Type or encode JSON. A non-None input body requires an explicit type.
`accept` is the literal Accept header here, without expanding short names.

```python
with MLClient() as ml:
    response = ml.rest.resources.post(
        "orders",
        params={"rs:notify": "true"},
        body='{"sku": "A-1"}',
        content_type="application/json",
    )
```

## Build an application-specific client

The [custom-endpoint guide](../advanced/custom-api.md#installed-resource-extensions)
starts with a catalog service mapping create/update/read to POST/PUT/GET,
subclassing ResourcesService and inheriting its database and transaction scoping.
It then exposes the same catalog through an independent HTTP route. Resource extensions already have
Calls and raw APIs, so a custom Call is usually unnecessary.
