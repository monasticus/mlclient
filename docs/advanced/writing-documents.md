# How `write` sends documents

`ml.documents.write` keeps every metadata category a document does not give
(see [Documents](../guides/documents.md)). To do that with as few requests as
possible, it picks one of a few request patterns from the documents alone,
before sending anything.

## Which requests a call sends

<div class="write-routes">
<svg viewBox="0 0 760 420" role="img" aria-labelledby="write-routes-title" xmlns="http://www.w3.org/2000/svg">
  <title id="write-routes-title">Requests sent by write for each kind of call</title>
  <style>
    .write-routes svg { width: 100%; height: auto; font-family: var(--md-text-font-family, sans-serif); }
    .wr-case { fill: var(--md-code-bg-color, #f5f5f5); stroke: var(--md-default-fg-color--lighter, #999); }
    .wr-req { fill: var(--md-primary-fg-color, #3f51b5); }
    .wr-tx { fill: none; stroke: var(--md-accent-fg-color, #ff9800); stroke-width: 2; stroke-dasharray: 6 4; }
    .wr-text { fill: var(--md-default-fg-color, #222); font-size: 14px; }
    .wr-note { fill: var(--md-default-fg-color--light, #555); font-size: 12px; }
    .wr-req-text { fill: var(--md-primary-bg-color, #fff); font-size: 13px; font-weight: 600; }
    .wr-head { fill: var(--md-default-fg-color, #222); font-size: 13px; font-weight: 700; letter-spacing: 0.04em; }
    .wr-arrow { stroke: var(--md-default-fg-color--light, #555); stroke-width: 1.5; marker-end: url(#wr-tip); }
  </style>
  <defs>
    <marker id="wr-tip" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M0,0 L10,5 L0,10 z" fill="var(--md-default-fg-color--light, #555)"/>
    </marker>
  </defs>

  <text class="wr-head" x="10" y="20">WHAT THE CALL GIVES</text>
  <text class="wr-head" x="420" y="20">REQUESTS</text>

  <rect class="wr-case" x="10" y="35" width="360" height="56" rx="8"/>
  <text class="wr-text" x="24" y="59">metadata_reset_ok=True</text>
  <text class="wr-note" x="24" y="78">omitted categories go back to defaults</text>
  <line class="wr-arrow" x1="372" y1="63" x2="415" y2="63"/>
  <rect class="wr-req" x="420" y="47" width="110" height="32" rx="16"/>
  <text class="wr-req-text" x="475" y="68" text-anchor="middle">bulk POST</text>

  <rect class="wr-case" x="10" y="105" width="360" height="56" rx="8"/>
  <text class="wr-text" x="24" y="129">Every document gives all five categories</text>
  <text class="wr-note" x="24" y="148">nothing to keep, nothing read</text>
  <line class="wr-arrow" x1="372" y1="133" x2="415" y2="133"/>
  <rect class="wr-req" x="420" y="117" width="110" height="32" rx="16"/>
  <text class="wr-req-text" x="475" y="138" text-anchor="middle">bulk POST</text>

  <rect class="wr-case" x="10" y="175" width="360" height="56" rx="8"/>
  <text class="wr-text" x="24" y="199">One document: content, maybe collections,</text>
  <text class="wr-text" x="24" y="218">quality or metadata values</text>
  <line class="wr-arrow" x1="372" y1="203" x2="415" y2="203"/>
  <rect class="wr-req" x="420" y="187" width="110" height="32" rx="16"/>
  <text class="wr-req-text" x="475" y="208" text-anchor="middle">PUT</text>

  <rect class="wr-case" x="10" y="245" width="360" height="56" rx="8"/>
  <text class="wr-text" x="24" y="269">One metadata-only document</text>
  <text class="wr-note" x="24" y="288">temporal: one PATCH instead</text>
  <line class="wr-arrow" x1="372" y1="273" x2="415" y2="273"/>
  <rect class="wr-req" x="420" y="257" width="110" height="32" rx="16"/>
  <text class="wr-req-text" x="475" y="278" text-anchor="middle">PUT</text>

  <rect class="wr-case" x="10" y="315" width="360" height="90" rx="8"/>
  <text class="wr-text" x="24" y="339">Anything else: several documents to keep,</text>
  <text class="wr-text" x="24" y="358">permissions or properties given, temporal</text>
  <text class="wr-note" x="24" y="380">emptied properties or metadata-only</text>
  <text class="wr-note" x="24" y="395">collections add one emptying request</text>
  <line class="wr-arrow" x1="372" y1="360" x2="415" y2="360"/>
  <rect class="wr-tx" x="415" y="322" width="340" height="76" rx="10"/>
  <text class="wr-note" x="425" y="338">one transaction, committed at the end</text>
  <rect class="wr-req" x="425" y="348" width="140" height="32" rx="16"/>
  <text class="wr-req-text" x="495" y="369" text-anchor="middle">read metadata</text>
  <line class="wr-arrow" x1="567" y1="364" x2="597" y2="364"/>
  <rect class="wr-req" x="600" y="348" width="140" height="32" rx="16"/>
  <text class="wr-req-text" x="670" y="369" text-anchor="middle">bulk POST</text>
</svg>
</div>

A call that mixes documents combines the patterns: documents giving all five
categories travel in the same bulk `POST` as the merged ones. Any call that
needs more than one request runs in one transaction, so it is all or nothing.

The "read metadata" request fetches the stored metadata of every document to
keep, many URIs per request. The library then merges what each document gives
into what is stored and posts the result.

## Cost

| Call | Requests |
|---|---|
| `metadata_reset_ok=True` | 1 bulk `POST` |
| documents giving all five categories | 1 bulk `POST` |
| one document: content, maybe collections, quality or metadata values | 1 `PUT` |
| one metadata-only document | 1 `PUT` (temporal: 1 `PATCH`) |
| anything else | open, one read per batch of URIs, one bulk `POST`, commit |

MarkLogic determines content format from a known URI extension first, for both
PUT and bulk POST. Choose a URI whose extension matches the document type. When
there is no known extension, the client sends the document type's default MIME
type (XML, JSON, text or binary).

On top of the last row, emptied properties, and emptied collections of
metadata-only documents, cost one request per batch of URIs, or one per
document for temporal documents. Everything a call posts travels in one
`POST` body, so very large calls are better split. A bulk load that keeps
metadata uses `WriteDocumentsJob(metadata_reset_ok=False)`, which sends its
batches in parallel.

## Transactions and concurrency

- MarkLogic runs the requests of one transaction one at a time, even when an
  async client sends them together. Parallel writes need separate calls, each
  with its own transaction, as `WriteDocumentsJob` does with its batches.
- Two calls keeping metadata of the same documents at once can deadlock.
  MarkLogic fails one with `XDMP-DEADLOCK`; the library retries its own
  transaction up to 3 times. Inside your own transaction (`txid`) the error
  reaches you, as only you can repeat that transaction.
- A commit that times out leaves the outcome unknown: the write may have
  been applied.
- The library's own transaction has a time limit: the number of requests
  times the explicit per-call read timeout, at most one hour. An unset timeout
  or a disabled read timeout uses one hour, without assuming the client's
  configured timeout. A write that runs longer fails
  and is rolled back (`XDMP-NOTXN`); split it, or use `WriteDocumentsJob`.

## Temporal documents

Pass `temporal_collection=` on every write of a temporal document; without it
MarkLogic rejects the write. Every request creates a new version, so a write
that empties properties leaves two versions (the write and the emptying). The
collections MarkLogic maintains (the temporal collection, the URI and
`latest`) are kept.

## Read permission

Keeping metadata relies on reading it. A user who may update a document but
not read it does not see it at all, so `write` treats it as new and the
categories it does not give are reset. Give such users read permission, or
write documents with all five categories.

## Seeing the requests

Enable debug logging for `mlclient.services.documents` to see the pattern each
call used:

```python
import logging

logging.basicConfig(level=logging.WARNING)
logging.getLogger("mlclient.services.documents").setLevel(logging.DEBUG)
```

```text
write: 1 documents -> RMW-B (2 requests, own transaction)
write: 1 documents -> empty properties (1 requests, own transaction)
```

| Name in the log | Request pattern |
|---|---|
| `POST-B` | bulk `POST` of documents sent as given |
| `PUT-C` | one `PUT` of content only |
| `PUT-CP` | one `PUT` of content with collections, quality or metadata values as parameters |
| `PUT-M` | one `PUT` of a metadata-only document |
| `PATCH-M` | one `PATCH` of a temporal metadata-only document |
| `RMW-B` | read of the stored metadata, then one bulk `POST` with it merged |
| `empty properties`, `empty collections` | the emptying requests after the `POST` |

## Many documents, one request each

`patch_metadata` sends one request per document. For many URIs use the
[async client](../guides/async.md): its `patch_metadata` runs up to
`concurrency` documents at a time.
