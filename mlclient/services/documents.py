"""Higher-level Documents service (DocumentsService / AsyncDocumentsService).

Provides parsed document operations on MarkLogic.
"""

from __future__ import annotations

import asyncio
import logging
import math
from collections import deque
from collections.abc import AsyncIterator, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING, cast

import httpx

from mlclient import _constants as constants
from mlclient._options import UNSET, UnsetType

if TYPE_CHECKING:
    import httpx
    from mlclient.api.rest import AsyncRestApi, RestApi
    from mlclient.models.types import DocumentType

from mlclient.exceptions import MarkLogicError, PartialPatchError, WrongParametersError
from mlclient.models.document_parts import Category, DocumentsBodyPart
from mlclient.models.documents import Document, Metadata, MetadataDocument, Permission
from mlclient.models.mimetypes import Mimetypes
from mlclient.responses import MLResponseParser
from mlclient.services._documents_parsing import DocumentsReader, normalize_category
from mlclient.services._documents_writing import (
    SERVER_CATEGORY_NAMES,
    MetadataPatchBuilder,
    SingleWrite,
    WritePath,
    WritePlan,
    WritePlanner,
    merge_metadata,
)
from mlclient.services.scope import ServiceScope
from mlclient.services.transactions import (
    async_open_transaction_on,
    open_transaction_on,
)

_MAX_QUERY_BYTES = 48 * 1024
"""Soft limit on the total size of ``uri=...`` query parameters per request.

httpx enforces MAX_URL_LENGTH = 65536 bytes on the whole URL. Setting the
per-batch budget at 48 KiB (75% of that limit) leaves headroom for the base
URL, the endpoint path, and other query parameters (``database``, ``category``,
``format``).
"""

_URI_PARAM_OVERHEAD = len("&uri=")

_OWN_TRANSACTION_MIN_SECONDS = 30
_OWN_TRANSACTION_MAX_SECONDS = 3600
_DEADLOCK_ATTEMPTS = 3
_DOCUMENT_CONTENT_TYPES = {
    "xml": constants.HEADER_XML,
    "json": constants.HEADER_JSON,
    "text": constants.HEADER_PLAIN_TEXT,
    "binary": constants.HEADER_BINARY,
}


_EMPTY_PROPERTIES_PATCH = {"patch": [{"delete": {"select": "/properties/node()"}}]}
_TEMPORAL_SYSTEM_COLLECTION = "latest"

logger = logging.getLogger(__name__)


def _batched_uris(
    uris: str | list[str] | tuple[str, ...] | set[str],
    max_query_bytes: int = _MAX_QUERY_BYTES,
) -> Iterator[str | list[str]]:
    """Split URIs into batches whose combined query length stays under a limit.

    Each URI contributes ``&uri=<uri>`` to the query string. A batch is closed
    as soon as adding the next URI would push the running byte total past
    ``max_query_bytes``. Single-string input is yielded as-is so
    DocumentsGetCall keeps its non-multipart accept header path. A URI longer
    than the budget on its own is still yielded alone - httpx will raise an
    explicit error rather than silently truncating.
    """
    if isinstance(uris, str):
        yield uris
        return
    batch: list[str] = []
    batch_bytes = 0
    for uri in uris:
        uri_bytes = _URI_PARAM_OVERHEAD + len(uri.encode("utf-8"))
        if batch and batch_bytes + uri_bytes > max_query_bytes:
            yield batch
            batch = []
            batch_bytes = 0
        batch.append(uri)
        batch_bytes += uri_bytes
    if batch:
        yield batch


class DocumentsService:
    """Higher-level service for /v1/documents CRUD operations.

    Notes
    -----
    MarkLogic's REST API (App-Services, port 8000) and Manage API (port 8002)
    return different HTTP status codes for the same underlying errors. For
    example, RESTAPI-NODOCUMENT and XDMP-DOCNOTFOUND are returned as
    **404 Not Found** on the REST API but as **500 Internal Server Error**
    on the Manage API. This is due to different error handler mappings on
    each port.
    """

    def __init__(self, rest: RestApi, scope: ServiceScope | None = None) -> None:
        """Create a service on the supplied REST connection.

        Parameters
        ----------
        rest : RestApi
            REST transport shared by this service and its scoped copies.
        scope : ServiceScope | None, default None
            Database and transaction defaults; None uses an empty scope.
        """
        self._rest = rest
        self._scope = ServiceScope().overridden_by(scope)

    def __call__(
        self,
        *,
        database: str | UnsetType | None = UNSET,
        txid: str | UnsetType | None = UNSET,
    ) -> DocumentsService:
        """Return a scoped copy without opening a connection or a transaction.

        Parameters
        ----------
        database : str | None, default unset
            Content database; unset inherits, None clears the inherited value.
        txid : str | None, default unset
            Transaction identifier; unset inherits, None clears the inherited value.

        Returns
        -------
        DocumentsService
            A new service using the same REST transport and the merged scope.
        """
        scope = self._scope.overridden_by(ServiceScope(database=database, txid=txid))
        return DocumentsService(self._rest, scope)

    def write(
        self,
        data: Document | Metadata | Sequence[Document | Metadata],
        *,
        metadata_reset_ok: bool = False,
        transform: str | None = None,
        transform_params: dict | None = None,
        database: str | UnsetType | None = UNSET,
        temporal_collection: str | None = None,
        system_time: str | None = None,
        txid: str | UnsetType | None = UNSET,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> None:
        """Write (create or update) documents' content and metadata.

        By default a document's metadata is set as it gives it and kept where
        it gives nothing:

        - a category not given (None) keeps what the database has;
        - a category given with values becomes exactly those values;
        - a category given empty (``[]``, ``{}``) becomes empty.

        The call is all or nothing: a call that needs more than one request runs
        in a transaction (``txid``, or one the library opens and commits).
        Documents giving all five categories are written in one bulk request;
        keeping metadata costs a read of the stored metadata, done in one bulk
        request for every document that needs it. Keeping requires the read
        permission: a document the user may update but not read is invisible
        to the read and is written as a new one, its other categories reset.
        Two calls updating the same documents at once can deadlock; the
        library's own transaction is then retried, a caller's ``txid`` gets
        the ``XDMP-DEADLOCK`` error.

        Parameters
        ----------
        data : Document | Metadata | Sequence[Document | Metadata]
            One or more documents; with metadata_reset_ok also bare Metadata
            parts, the default metadata of the documents after them.
        metadata_reset_ok : bool, default False
            Consent that every metadata category a document does not give (or
            gives empty) goes back to the server default instead of being kept,
            in exchange for one bulk request with nothing read. This is
            MarkLogic's bulk write: properties are kept, also when given empty.
            Metadata-only documents are rejected with it.
        transform : str | None, default None
            Name of a transform installed through ``/v1/config/transforms``.
            MarkLogic applies it to content only and stores its output.
        transform_params : dict | None, default None
            Transform parameters, sent as ``trans:{name}``; requires transform.
        database : str | None, default unset
            Content database; unset inherits the service scope and None clears it.
        temporal_collection : str | None, default None
            Temporal collection name; the only source of it for the write: a
            document's own ``temporal_collection`` must be the same or None.
            Without it a temporal document's metadata values can be lost.
        system_time : str | None, default None
            System start time (an ISO 8601 dateTime) overriding the one set by
            MarkLogic; requires temporal_collection and the
            ``temporal-statement-set-system-time`` privilege.
        txid : str | None, default unset
            Transaction identifier; unset inherits the service scope and
            None clears it.
        timeout : httpx.Timeout | float | None, default unset
            A per-request HTTP timeout, applied to each request independently.
            A commit that times out leaves the outcome unknown: the write may
            have been applied. The library's own transaction is limited to the
            number of requests times the explicit per-call read timeout, at most
            one hour (one hour when timeout is unset or has no read timeout).
            A longer load belongs in ``WriteDocumentsJob``.

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows.
        MarkLogicError
            If MarkLogic returns an error; the call's own transaction is rolled
            back. A metadata-only document that does not exist gives 404.
        WrongParametersError
            Before any request: if a URI appears twice, a bare Metadata part is
            given without metadata_reset_ok, a metadata-only document gives no
            category or meets a transform or metadata_reset_ok, a document's
            temporal_collection differs from temporal_collection, system_time is
            given without temporal_collection, or transform_params without
            transform.
        """
        _ensure_temporal_collections_match(data, temporal_collection)
        plan = WritePlanner.plan(
            data,
            metadata_reset_ok=metadata_reset_ok,
            temporal=temporal_collection is not None,
            transform=transform,
        )
        scope = self._scope.overridden_by(ServiceScope(database=database, txid=txid))
        params = scope.request_params()
        options = _WriteOptions(
            transform,
            transform_params,
            temporal_collection,
            system_time,
            timeout,
        )
        requests = _count_write_requests(plan, options)
        own_transaction = requests > 1 and params["txid"] is None
        _log_write(plan, options, own_transaction=own_transaction)
        if not own_transaction:
            self._execute_write(plan, params, options)
            return
        for attempt in range(1, _DEADLOCK_ATTEMPTS + 1):
            if self._write_in_own_transaction(plan, params, options, attempt):
                return

    def _write_in_own_transaction(
        self,
        plan: WritePlan,
        params: dict,
        options: _WriteOptions,
        attempt: int,
    ) -> bool:
        """Send a write plan in a transaction the library opens and commits.

        Returns False when the transaction deadlocked and is to be retried.
        """
        try:
            with open_transaction_on(
                self._rest.transactions,
                time_limit=_own_transaction_time_limit(
                    options.timeout,
                    _count_write_requests(plan, options),
                ),
                database=params["database"],
                timeout=options.timeout,
            ) as transaction:
                self._execute_write(plan, {**params, "txid": transaction.id}, options)
        except MarkLogicError as error:
            if not _should_retry_deadlock(error, attempt, operation="write"):
                raise
            return False
        return True

    def _execute_write(
        self,
        plan: WritePlan,
        params: dict,
        options: _WriteOptions,
    ) -> None:
        """Send the requests of a write plan in order."""
        stored = self._read_stored_metadata(plan.merged, params, options)
        if plan.single is not None:
            self._send_single_write(plan.single, params, options)
        parts = _DocumentsSender.parse(list(plan.as_given))
        for document in plan.merged:
            stored_metadata = stored.get(cast("str", document.uri))
            merged = merge_metadata(stored_metadata, document.metadata)
            parts.extend(_DocumentsSender.parse_document(document, merged))
        if parts:
            resp = self._rest.documents.post(
                parts,
                database=params["database"],
                transform=options.transform,
                transform_params=options.transform_params,
                txid=params["txid"],
                temporal_collection=options.temporal_collection,
                system_time=options.system_time,
                timeout=options.timeout,
            )
            MLResponseParser.raise_for_status(resp)
        self._empty_category(
            Category.PROPERTIES,
            plan.emptied_properties,
            stored,
            params,
            options,
        )
        self._empty_category(
            Category.COLLECTIONS,
            plan.emptied_collections,
            stored,
            params,
            options,
        )

    def _read_stored_metadata(
        self,
        documents: tuple[Document, ...],
        params: dict,
        options: _WriteOptions,
    ) -> dict[str, Metadata]:
        """Read the stored metadata of documents to merge, keyed by URI.

        A document not in the database has no entry.
        """
        if not documents:
            return {}
        uris = [cast("str", document.uri) for document in documents]
        try:
            return {
                cast("str", doc.uri): doc.metadata
                for doc in self.read_stream(
                    uris,
                    category=Category.METADATA,
                    database=params["database"],
                    txid=params["txid"],
                    timeout=options.timeout,
                )
            }
        except MarkLogicError as error:
            if _is_single_missing_document(uris, error):
                return {}
            raise

    def _send_single_write(
        self,
        single: SingleWrite,
        params: dict,
        options: _WriteOptions,
    ) -> None:
        """Send the one request of a document whose metadata is kept."""
        document = single.document
        uri = cast("str", document.uri)
        metadata = document.metadata
        if single.path == "PATCH-M":
            self._send_patches(
                uri,
                _single_write_patches(single),
                params,
                options.temporal_collection,
                options.timeout,
            )
            return
        if single.path == "PUT-M":
            resp = self._rest.documents.put(
                uri,
                metadata.to_json(),
                category=[
                    SERVER_CATEGORY_NAMES[name] for name in sorted(metadata.given)
                ],
                database=params["database"],
                txid=params["txid"],
                timeout=options.timeout,
            )
        else:
            resp = self._rest.documents.put(
                uri,
                cast("bytes", document.content_bytes),
                content_type=_document_content_type(document),
                database=params["database"],
                collections=metadata.collections,
                quality=metadata.quality,
                metadata_values=metadata.metadata_values,
                transform=options.transform,
                transform_params=options.transform_params,
                txid=params["txid"],
                timeout=options.timeout,
            )
        MLResponseParser.raise_for_status(resp)

    def _empty_category(
        self,
        category: Category,
        uris: tuple[str, ...],
        stored: dict[str, Metadata],
        params: dict,
        options: _WriteOptions,
    ) -> None:
        """Empty a category a bulk POST leaves although given empty.

        Temporal documents refuse a category delete, so they get patches each.
        """
        if not uris:
            return
        if options.temporal_collection is not None:
            for uri in uris:
                self._send_patches(
                    uri,
                    _temporal_emptying_patches(category, uri, stored, options),
                    params,
                    options.temporal_collection,
                    options.timeout,
                )
            return
        for batch in _batched_uris(list(uris)):
            resp = self._rest.documents.delete(
                batch,
                category=category.value,
                database=params["database"],
                txid=params["txid"],
                timeout=options.timeout,
            )
            MLResponseParser.raise_for_status(resp)

    def read(
        self,
        uris: str | list[str] | tuple[str, ...] | set[str],
        *,
        category: Category | str | list[Category | str] | None = None,
        transform: str | None = None,
        transform_params: dict | None = None,
        timestamp: str | None = None,
        temporal_collection: str | None = None,
        database: str | UnsetType | None = UNSET,
        txid: str | UnsetType | None = UNSET,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Document | dict[str, Document]:
        """Return document(s) content or metadata from a MarkLogic database.

        When uris is a string it returns a single Document instance. Otherwise,
        result is a dict mapping URI to Document.

        Parameters
        ----------
        uris : str | list[str] | tuple[str, ...] | set[str]
            One or more URIs for documents in the database.
        category : Category | str | list[Category | str] | None, default None
            The category of data to fetch about the requested document.
        transform : str | None, default None
            Name of a transform installed through ``/v1/config/transforms``.
            MarkLogic applies it to content only; metadata is returned
            untransformed.
        transform_params : dict | None, default None
            Transform parameters, sent as ``trans:{name}``; requires transform.
        timestamp : str | None, default None
            Point in time to read at - the ``ML-Effective-Timestamp`` of an
            earlier response, such as ``SearchReport.effective_timestamp``.
            Every request of the operation uses it, so all documents come from
            one snapshot. The server must still retain that version
            (``XDMP-OLDSTAMP`` otherwise). Cannot be combined with a txid.
            It applies to the REST server's default content database:
            MarkLogic 12.1 ignores it without an error when database names
            another database.
        temporal_collection : str | None, default None
            The temporal collection the documents belong to, set as their
            ``temporal_collection``; the server's metadata cannot tell it apart
            from other collections.
        database : str | None, default unset
            Content database; unset inherits the service scope and None clears it.
        txid : str | None, default unset
            Transaction identifier; unset inherits the service scope and
            None clears it.
        timeout : httpx.Timeout | float | None, default unset
            A per-request HTTP timeout. Unset uses the client's configured
            timeout; None disables every HTTP timeout; a number sets all four
            components to that many seconds; an httpx.Timeout overrides them.
            When the operation issues several requests it applies to each of
            them independently, not as a shared budget, and is not persisted.

        Returns
        -------
        Document | dict[str, Document]
            A single document when uris is a string, otherwise a dict keyed by URI.

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        MarkLogicError
            If MarkLogic returns an error
        WrongParametersError
            If timestamp is combined with a txid (passed or inherited from the
            service scope), or transform_params are given without transform.
        """
        docs = self.read_stream(
            uris,
            category=category,
            transform=transform,
            transform_params=transform_params,
            timestamp=timestamp,
            temporal_collection=temporal_collection,
            database=database,
            txid=txid,
            timeout=timeout,
        )
        return (
            next(docs)
            if isinstance(uris, str)
            else {cast("str", doc.uri): doc for doc in docs}
        )

    def read_stream(
        self,
        uris: str | list[str] | tuple[str, ...] | set[str],
        *,
        category: Category | str | list[Category | str] | None = None,
        transform: str | None = None,
        transform_params: dict | None = None,
        timestamp: str | None = None,
        temporal_collection: str | None = None,
        database: str | UnsetType | None = UNSET,
        txid: str | UnsetType | None = UNSET,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Iterator[Document]:
        """Return document(s) as an iterator, suitable for batch processing.

        Unlike read(), does not materialize results into a dict. URIs are
        transparently split into batches whose combined query string stays below
        the httpx URL length limit; each batch is a separate HTTP request.

        Parameters
        ----------
        uris : str | list[str] | tuple[str, ...] | set[str]
            One or more URIs for documents in the database.
        category : Category | str | list[Category | str] | None, default None
            The category of data to fetch about the requested document.
        transform : str | None, default None
            Name of a transform installed through ``/v1/config/transforms``.
            MarkLogic applies it to content only; metadata is returned
            untransformed.
        transform_params : dict | None, default None
            Transform parameters, sent as ``trans:{name}``; requires transform.
        timestamp : str | None, default None
            Point in time to read at - the ``ML-Effective-Timestamp`` of an
            earlier response, such as ``SearchReport.effective_timestamp``.
            Every request of the operation uses it, so all documents come from
            one snapshot. The server must still retain that version
            (``XDMP-OLDSTAMP`` otherwise). Cannot be combined with a txid.
            It applies to the REST server's default content database:
            MarkLogic 12.1 ignores it without an error when database names
            another database.
        temporal_collection : str | None, default None
            The temporal collection the documents belong to, set as their
            ``temporal_collection``; the server's metadata cannot tell it apart
            from other collections.
        database : str | None, default unset
            Content database; unset inherits the service scope and None clears it.
        txid : str | None, default unset
            Transaction identifier; unset inherits the service scope and
            None clears it.
        timeout : httpx.Timeout | float | None, default unset
            A per-request HTTP timeout. Unset uses the client's configured
            timeout; None disables every HTTP timeout; a number sets all four
            components to that many seconds; an httpx.Timeout overrides them.
            When the operation issues several requests it applies to each of
            them independently, not as a shared budget, and is not persisted.

        Returns
        -------
        Iterator[Document]
            Documents from the database.

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        MarkLogicError
            If MarkLogic returns an error
        WrongParametersError
            If timestamp is combined with a txid (passed or inherited from the
            service scope), or transform_params are given without transform.
            Raised when iteration starts, before any request.
        """
        scope = self._scope.overridden_by(ServiceScope(database=database, txid=txid))
        params = scope.request_params()
        categories = normalize_category(category)
        for batch in _batched_uris(uris):
            resp = self._rest.documents.get(
                batch,
                category=categories,
                database=params["database"],
                data_format="json",
                timestamp=timestamp,
                transform=transform,
                transform_params=transform_params,
                txid=params["txid"],
                timeout=timeout,
            )
            MLResponseParser.raise_for_status(resp)
            yield from DocumentsReader.parse(
                resp,
                categories,
                uris=batch,
                temporal_collection=temporal_collection,
            )

    def exists(
        self,
        uri: str,
        *,
        database: str | UnsetType | None = UNSET,
        txid: str | UnsetType | None = UNSET,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> bool:
        """Return whether a document exists, without downloading its content.

        Sends a single HEAD request for one URI.

        Parameters
        ----------
        uri : str
            The URI of a document in the database.
        database : str | None, default unset
            Content database; unset inherits the service scope and None clears it.
        txid : str | None, default unset
            Transaction identifier; unset inherits the service scope and
            None clears it. Inside a transaction, documents it wrote and has not
            committed yet exist.
        timeout : httpx.Timeout | float | None, default unset
            A per-request HTTP timeout. Unset uses the client's configured
            timeout; None disables every HTTP timeout; a number sets all four
            components to that many seconds; an httpx.Timeout overrides them.

        Returns
        -------
        bool
            True when MarkLogic answers 200 (OK), False when it answers
            404 (Not Found).

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        httpx.HTTPStatusError
            If MarkLogic answers any other error status, such as 400 for an
            unknown database, 401 or 403; a HEAD response carries no MarkLogic
            error body.
        MarkLogicError
            If MarkLogic answers a success status other than 200 (OK).
        """
        scope = self._scope.overridden_by(ServiceScope(database=database, txid=txid))
        params = scope.request_params()
        resp = self._rest.documents.head(
            uri,
            database=params["database"],
            txid=params["txid"],
            timeout=timeout,
        )
        return _document_exists(resp)

    def delete(
        self,
        uris: str | list[str] | tuple[str, ...] | set[str],
        *,
        category: Category | str | list[Category | str] | None = None,
        database: str | UnsetType | None = UNSET,
        temporal_collection: str | None = None,
        wipe_temporal: bool | None = None,
        txid: str | UnsetType | None = UNSET,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> None:
        """Delete document(s) content or metadata in a MarkLogic database.

        URIs are transparently split into batches whose combined query string
        stays below the httpx URL length limit; each batch is a separate
        HTTP request.

        Parameters
        ----------
        uris : str | list[str] | tuple[str, ...] | set[str]
            The URI of a document to delete.
        category : Category | str | list[Category | str] | None, default None
            The category of data to remove/reset.
        database : str | None, default unset
            Content database; unset inherits the service scope and None clears it.
        temporal_collection : str | None, default None
            Temporal collection name.
        wipe_temporal : bool | None, default None
            Remove all versions of a temporal document.
        txid : str | None, default unset
            Transaction identifier; unset inherits the service scope and
            None clears it.
        timeout : httpx.Timeout | float | None, default unset
            A per-request HTTP timeout. Unset uses the client's configured
            timeout; None disables every HTTP timeout; a number sets all four
            components to that many seconds; an httpx.Timeout overrides them.
            When the operation issues several requests it applies to each of
            them independently, not as a shared budget, and is not persisted.

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        MarkLogicError
            If MarkLogic returns an error
        """
        scope = self._scope.overridden_by(ServiceScope(database=database, txid=txid))
        params = scope.request_params()
        categories = normalize_category(category)
        for batch in _batched_uris(uris):
            resp = self._rest.documents.delete(
                batch,
                category=categories,
                database=params["database"],
                temporal_collection=temporal_collection,
                wipe_temporal=wipe_temporal,
                txid=params["txid"],
                timeout=timeout,
            )
            MLResponseParser.raise_for_status(resp)

    def patch_metadata(
        self,
        uris: str | Iterable[str],
        *,
        collections: str | Iterable[str] | None = None,
        add_collections: str | Iterable[str] | None = None,
        delete_collections: str | Iterable[str] | None = None,
        permissions: Mapping | Iterable[Permission | dict] | None = None,
        add_permissions: Mapping[str, str | Iterable[str]] | None = None,
        put_permissions: Mapping[str, str | Iterable[str]] | None = None,
        delete_permissions: str | Iterable[str] | None = None,
        properties: Mapping[str, object] | None = None,
        put_properties: Mapping[str, object] | None = None,
        delete_properties: str | Iterable[str] | None = None,
        quality: int | None = None,
        metadata_values: Mapping[str, object] | None = None,
        put_metadata_values: Mapping[str, object] | None = None,
        delete_metadata_values: str | Iterable[str] | None = None,
        temporal_collection: str | None = None,
        database: str | UnsetType | None = UNSET,
        txid: str | UnsetType | None = UNSET,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> None:
        """Change metadata of documents without reading them.

        Each document gets one ``PATCH ?category=metadata`` that keeps everything
        the keywords do not name; it is atomic per document. Bare category
        keywords replace the category, the others modify it; a category cannot
        be both. An emptied category is reset to the server defaults (the
        user's default collections or permissions). A change that may leave
        collections or properties empty next to another change is sent as one
        patch per category, in a transaction of the document's own outside a
        caller's transaction (a MarkLogic 12.1 bug rejects it as one patch).

        Documents are patched one after another, one request per document (two
        more for a document in its own transaction); the first failure stops
        the call. For many URIs use the async client, which patches documents
        concurrently.

        Parameters
        ----------
        uris : str | Iterable[str]
            One or more document URIs; duplicates are patched once.
        collections : str | Iterable[str] | None, default None
            Collections replacing the document's collections; empty removes all.
        add_collections : str | Iterable[str] | None, default None
            Collections to add; a str is one name.
        delete_collections : str | Iterable[str] | None, default None
            Collections to remove; names not assigned are ignored.
        permissions : Mapping | Iterable[Permission | dict] | None, default None
            Permissions replacing the document's permissions (capabilities per role
            name, Permission instances or JSON permission objects).
        add_permissions : Mapping[str, str | Iterable[str]] | None, default None
            Capabilities to add per role; the server keeps one entry per role.
        put_permissions : Mapping[str, str | Iterable[str]] | None, default None
            Roles that get exactly these capabilities, which also weakens them; an
            empty list removes the role.
        delete_permissions : str | Iterable[str] | None, default None
            Roles whose permissions are removed.
        properties : Mapping[str, object] | None, default None
            Properties replacing the document's properties (JSON values).
        put_properties : Mapping[str, object] | None, default None
            Properties to set; other properties are kept.
        delete_properties : str | Iterable[str] | None, default None
            Properties to remove.
        quality : int | None, default None
            The document quality.
        metadata_values : Mapping[str, object] | None, default None
            Metadata values replacing the document's metadata values.
        put_metadata_values : Mapping[str, object] | None, default None
            Metadata values to set; other values are kept.
        delete_metadata_values : str | Iterable[str] | None, default None
            Metadata values to remove.
        temporal_collection : str | None, default None
            The temporal collection of the documents; each patch is a new version.
        database : str | None, default unset
            Content database; unset inherits the service scope and None clears it.
        txid : str | None, default unset
            Transaction identifier; unset inherits the service scope and None
            clears it. Inside a transaction an error is raised as it is, for the
            caller to roll back.
        timeout : httpx.Timeout | float | None, default unset
            A per-request HTTP timeout, applied to each request independently.
            A document's own transaction is limited to its patches times the
            explicit per-call read timeout, at most one hour. Unset or disabled
            read timeouts use one hour.

        Raises
        ------
        WrongParametersError
            If nothing is changed, a category is both replaced and modified, a
            name is both added (or put) and deleted, or
            collections are emptied on a temporal document. Raised before any
            request.
        ValueError
            If a name is blank or a capability is unknown; before any request.
        TypeError
            If a value has the wrong type; before any request.
        PartialPatchError
            If any document fails outside a caller's transaction; it lists which
            documents were patched, failed, have an unknown outcome or were not
            sent, with the first error as its cause.
        MarkLogicError
            If MarkLogic returns an error inside a caller's transaction.
        httpx.TimeoutException
            If a request times out inside a caller's transaction.
        """
        patches = MetadataPatchBuilder.build(
            {
                "collections": collections,
                "add_collections": add_collections,
                "delete_collections": delete_collections,
                "permissions": permissions,
                "add_permissions": add_permissions,
                "put_permissions": put_permissions,
                "delete_permissions": delete_permissions,
                "properties": properties,
                "put_properties": put_properties,
                "delete_properties": delete_properties,
                "quality": quality,
                "metadata_values": metadata_values,
                "put_metadata_values": put_metadata_values,
                "delete_metadata_values": delete_metadata_values,
            },
            temporal=temporal_collection is not None,
        )
        uri_list = _unique_uris(uris)
        scope = self._scope.overridden_by(ServiceScope(database=database, txid=txid))
        params = scope.request_params()
        _log_patch(uri_list, patches, in_caller_transaction=params["txid"] is not None)
        if params["txid"] is not None:
            for uri in uri_list:
                self._send_patches(uri, patches, params, temporal_collection, timeout)
            return
        outcome = _PatchOutcome(uri_list)
        for uri in uri_list:
            try:
                self._patch_document(uri, patches, params, temporal_collection, timeout)
            except Exception as error:
                outcome.record_failure(uri, error)
                break
            outcome.record_patched(uri)
        outcome.raise_if_failed()

    def _patch_document(
        self,
        uri: str,
        patches: list[dict],
        params: dict,
        temporal_collection: str | None,
        timeout: httpx.Timeout | float | UnsetType | None,
    ) -> None:
        """Patch one document; several patches run in a transaction of its own."""
        if len(patches) == 1:
            self._send_patches(uri, patches, params, temporal_collection, timeout)
            return
        for attempt in range(1, _DEADLOCK_ATTEMPTS + 1):
            if self._patch_in_own_transaction(
                uri,
                patches,
                params,
                temporal_collection,
                timeout,
                attempt,
            ):
                return

    def _patch_in_own_transaction(
        self,
        uri: str,
        patches: list[dict],
        params: dict,
        temporal_collection: str | None,
        timeout: httpx.Timeout | float | UnsetType | None,
        attempt: int,
    ) -> bool:
        """Send a document's patches in a transaction the library opens.

        Returns False when the transaction deadlocked and is to be retried.
        """
        try:
            with open_transaction_on(
                self._rest.transactions,
                time_limit=_own_transaction_time_limit(timeout, len(patches)),
                database=params["database"],
                timeout=timeout,
            ) as transaction:
                self._send_patches(
                    uri,
                    patches,
                    {**params, "txid": transaction.id},
                    temporal_collection,
                    timeout,
                )
        except MarkLogicError as error:
            if not _should_retry_deadlock(error, attempt, operation="patch_metadata"):
                raise
            return False
        return True

    def _send_patches(
        self,
        uri: str,
        patches: list[dict],
        params: dict,
        temporal_collection: str | None,
        timeout: httpx.Timeout | float | UnsetType | None,
    ) -> None:
        """Send a document's patches in order, raising on the first error."""
        for patch in patches:
            resp = self._rest.documents.patch(
                uri,
                patch,
                category=Category.METADATA.value,
                database=params["database"],
                txid=params["txid"],
                temporal_collection=temporal_collection,
                timeout=timeout,
            )
            MLResponseParser.raise_for_status(resp)


class _DocumentsSender:
    """A class parsing Document or Metadata instance(s) to DocumentsBodyPart's list."""

    @classmethod
    def parse(
        cls,
        data: Document | Metadata | Sequence[Document | Metadata],
    ) -> list[DocumentsBodyPart]:
        """Parse Document or Metadata instance(s) to DocumentsBodyPart's list."""
        if not isinstance(data, Sequence):
            data = [data]
        body_parts = []
        for data_unit in data:
            if type(data_unit) not in (Metadata, MetadataDocument):
                document = cast("Document", data_unit)
                if document.metadata.raw() is not None or document.metadata.given:
                    new_parts = [
                        cls._get_doc_metadata_body_part(cast("Document", data_unit)),
                        cls._get_doc_content_body_part(cast("Document", data_unit)),
                    ]
                else:
                    new_parts = [
                        cls._get_doc_content_body_part(cast("Document", data_unit)),
                    ]
            elif type(data_unit) is not Metadata:
                new_parts = [
                    cls._get_doc_metadata_body_part(cast("Document", data_unit)),
                ]
            else:
                new_parts = [
                    cls._get_default_metadata_body_part(cast("Metadata", data_unit)),
                ]
            body_parts.extend(new_parts)
        return body_parts

    @classmethod
    def parse_document(
        cls,
        document: Document,
        metadata: Metadata,
    ) -> list[DocumentsBodyPart]:
        """Return the body parts of a document written with the metadata given."""
        metadata_part = cls._get_metadata_body_part(cast("str", document.uri), metadata)
        if isinstance(document, MetadataDocument):
            return [metadata_part]
        return [metadata_part, cls._get_doc_content_body_part(document)]

    @classmethod
    def _get_doc_content_body_part(
        cls,
        document: Document,
    ) -> DocumentsBodyPart:
        """Instantiate DocumentsBodyPart with Document's content."""
        return DocumentsBodyPart.model_validate(
            {
                "content-type": _document_content_type(document),
                "content-disposition": {
                    "type": "attachment",
                    "filename": document.uri,
                    "format": document.doc_type,
                },
                "content": document.content_bytes,
            },
        )

    @classmethod
    def _get_doc_metadata_body_part(
        cls,
        document: Document,
    ) -> DocumentsBodyPart:
        """Instantiate DocumentsBodyPart with Document's metadata."""
        return cls._get_metadata_body_part(cast("str", document.uri), document.metadata)

    @classmethod
    def _get_metadata_body_part(
        cls,
        uri: str,
        metadata: Metadata,
    ) -> DocumentsBodyPart:
        """Instantiate DocumentsBodyPart with a document's metadata."""
        return DocumentsBodyPart.model_validate(
            {
                "content-type": constants.HEADER_JSON,
                "content-disposition": {
                    "type": "attachment",
                    "filename": uri,
                    "category": "metadata",
                },
                "content": metadata.to_json_string(),
            },
        )

    @classmethod
    def _get_default_metadata_body_part(
        cls,
        metadata: Metadata,
    ) -> DocumentsBodyPart:
        """Instantiate DocumentsBodyPart with default metadata."""
        return DocumentsBodyPart.model_validate(
            {
                "content-type": constants.HEADER_JSON,
                "content-disposition": {
                    "type": "inline",
                    "category": "metadata",
                },
                "content": metadata.to_json_string(),
            },
        )


class AsyncDocumentsService:
    """Async higher-level service for /v1/documents CRUD operations."""

    def __init__(self, rest: AsyncRestApi, scope: ServiceScope | None = None) -> None:
        """Create a service on the supplied REST connection.

        Parameters
        ----------
        rest : AsyncRestApi
            REST transport shared by this service and its scoped copies.
        scope : ServiceScope | None, default None
            Database and transaction defaults; None uses an empty scope.
        """
        self._rest = rest
        self._scope = ServiceScope().overridden_by(scope)

    def __call__(
        self,
        *,
        database: str | UnsetType | None = UNSET,
        txid: str | UnsetType | None = UNSET,
    ) -> AsyncDocumentsService:
        """Return a scoped copy without opening a connection or a transaction.

        Parameters
        ----------
        database : str | None, default unset
            Content database; unset inherits, None clears the inherited value.
        txid : str | None, default unset
            Transaction identifier; unset inherits, None clears the inherited value.

        Returns
        -------
        AsyncDocumentsService
            A new service using the same REST transport and the merged scope.
        """
        scope = self._scope.overridden_by(ServiceScope(database=database, txid=txid))
        return AsyncDocumentsService(self._rest, scope)

    async def write(
        self,
        data: Document | Metadata | Sequence[Document | Metadata],
        *,
        metadata_reset_ok: bool = False,
        transform: str | None = None,
        transform_params: dict | None = None,
        database: str | UnsetType | None = UNSET,
        temporal_collection: str | None = None,
        system_time: str | None = None,
        txid: str | UnsetType | None = UNSET,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> None:
        """Write (create or update) documents' content and metadata.

        By default a document's metadata is set as it gives it and kept where
        it gives nothing:

        - a category not given (None) keeps what the database has;
        - a category given with values becomes exactly those values;
        - a category given empty (``[]``, ``{}``) becomes empty.

        The call is all or nothing: a call that needs more than one request runs
        in a transaction (``txid``, or one the library opens and commits).
        Documents giving all five categories are written in one bulk request;
        keeping metadata costs a read of the stored metadata, done in one bulk
        request for every document that needs it. Keeping requires the read
        permission: a document the user may update but not read is invisible
        to the read and is written as a new one, its other categories reset.
        Two calls updating the same documents at once can deadlock; the
        library's own transaction is then retried, a caller's ``txid`` gets
        the ``XDMP-DEADLOCK`` error.

        Parameters
        ----------
        data : Document | Metadata | Sequence[Document | Metadata]
            One or more documents; with metadata_reset_ok also bare Metadata
            parts, the default metadata of the documents after them.
        metadata_reset_ok : bool, default False
            Consent that every metadata category a document does not give (or
            gives empty) goes back to the server default instead of being kept,
            in exchange for one bulk request with nothing read. This is
            MarkLogic's bulk write: properties are kept, also when given empty.
            Metadata-only documents are rejected with it.
        transform : str | None, default None
            Name of a transform installed through ``/v1/config/transforms``.
            MarkLogic applies it to content only and stores its output.
        transform_params : dict | None, default None
            Transform parameters, sent as ``trans:{name}``; requires transform.
        database : str | None, default unset
            Content database; unset inherits the service scope and None clears it.
        temporal_collection : str | None, default None
            Temporal collection name; the only source of it for the write: a
            document's own ``temporal_collection`` must be the same or None.
            Without it a temporal document's metadata values can be lost.
        system_time : str | None, default None
            System start time (an ISO 8601 dateTime) overriding the one set by
            MarkLogic; requires temporal_collection and the
            ``temporal-statement-set-system-time`` privilege.
        txid : str | None, default unset
            Transaction identifier; unset inherits the service scope and
            None clears it.
        timeout : httpx.Timeout | float | None, default unset
            A per-request HTTP timeout, applied to each request independently.
            A commit that times out leaves the outcome unknown: the write may
            have been applied. The library's own transaction is limited to the
            number of requests times the explicit per-call read timeout, at most
            one hour (one hour when timeout is unset or has no read timeout).
            A longer load belongs in ``WriteDocumentsJob``.

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows.
        MarkLogicError
            If MarkLogic returns an error; the call's own transaction is rolled
            back. A metadata-only document that does not exist gives 404.
        WrongParametersError
            Before any request: if a URI appears twice, a bare Metadata part is
            given without metadata_reset_ok, a metadata-only document gives no
            category or meets a transform or metadata_reset_ok, a document's
            temporal_collection differs from temporal_collection, system_time is
            given without temporal_collection, or transform_params without
            transform.
        """
        _ensure_temporal_collections_match(data, temporal_collection)
        plan = WritePlanner.plan(
            data,
            metadata_reset_ok=metadata_reset_ok,
            temporal=temporal_collection is not None,
            transform=transform,
        )
        scope = self._scope.overridden_by(ServiceScope(database=database, txid=txid))
        params = scope.request_params()
        options = _WriteOptions(
            transform,
            transform_params,
            temporal_collection,
            system_time,
            timeout,
        )
        requests = _count_write_requests(plan, options)
        own_transaction = requests > 1 and params["txid"] is None
        _log_write(plan, options, own_transaction=own_transaction)
        if not own_transaction:
            await self._execute_write(plan, params, options)
            return
        for attempt in range(1, _DEADLOCK_ATTEMPTS + 1):
            if await self._write_in_own_transaction(plan, params, options, attempt):
                return

    async def _write_in_own_transaction(
        self,
        plan: WritePlan,
        params: dict,
        options: _WriteOptions,
        attempt: int,
    ) -> bool:
        """Send a write plan in a transaction the library opens and commits.

        Returns False when the transaction deadlocked and is to be retried.
        """
        try:
            transaction = await async_open_transaction_on(
                self._rest.transactions,
                time_limit=_own_transaction_time_limit(
                    options.timeout,
                    _count_write_requests(plan, options),
                ),
                database=params["database"],
                timeout=options.timeout,
            )
            async with transaction:
                await self._execute_write(
                    plan,
                    {**params, "txid": transaction.id},
                    options,
                )
        except MarkLogicError as error:
            if not _should_retry_deadlock(error, attempt, operation="write"):
                raise
            return False
        return True

    async def _execute_write(
        self,
        plan: WritePlan,
        params: dict,
        options: _WriteOptions,
    ) -> None:
        """Send the requests of a write plan in order."""
        stored = await self._read_stored_metadata(plan.merged, params, options)
        if plan.single is not None:
            await self._send_single_write(plan.single, params, options)
        parts = _DocumentsSender.parse(list(plan.as_given))
        for document in plan.merged:
            stored_metadata = stored.get(cast("str", document.uri))
            merged = merge_metadata(stored_metadata, document.metadata)
            parts.extend(_DocumentsSender.parse_document(document, merged))
        if parts:
            resp = await self._rest.documents.post(
                parts,
                database=params["database"],
                transform=options.transform,
                transform_params=options.transform_params,
                txid=params["txid"],
                temporal_collection=options.temporal_collection,
                system_time=options.system_time,
                timeout=options.timeout,
            )
            MLResponseParser.raise_for_status(resp)
        await self._empty_category(
            Category.PROPERTIES,
            plan.emptied_properties,
            stored,
            params,
            options,
        )
        await self._empty_category(
            Category.COLLECTIONS,
            plan.emptied_collections,
            stored,
            params,
            options,
        )

    async def _read_stored_metadata(
        self,
        documents: tuple[Document, ...],
        params: dict,
        options: _WriteOptions,
    ) -> dict[str, Metadata]:
        """Read the stored metadata of documents to merge, keyed by URI.

        A document not in the database has no entry.
        """
        if not documents:
            return {}
        uris = [cast("str", document.uri) for document in documents]
        try:
            return {
                cast("str", doc.uri): doc.metadata
                async for doc in self.read_stream(
                    uris,
                    category=Category.METADATA,
                    database=params["database"],
                    txid=params["txid"],
                    timeout=options.timeout,
                )
            }
        except MarkLogicError as error:
            if _is_single_missing_document(uris, error):
                return {}
            raise

    async def _send_single_write(
        self,
        single: SingleWrite,
        params: dict,
        options: _WriteOptions,
    ) -> None:
        """Send the one request of a document whose metadata is kept."""
        document = single.document
        uri = cast("str", document.uri)
        metadata = document.metadata
        if single.path == "PATCH-M":
            await self._send_patches(
                uri,
                _single_write_patches(single),
                params,
                options.temporal_collection,
                options.timeout,
            )
            return
        if single.path == "PUT-M":
            resp = await self._rest.documents.put(
                uri,
                metadata.to_json(),
                category=[
                    SERVER_CATEGORY_NAMES[name] for name in sorted(metadata.given)
                ],
                database=params["database"],
                txid=params["txid"],
                timeout=options.timeout,
            )
        else:
            resp = await self._rest.documents.put(
                uri,
                cast("bytes", document.content_bytes),
                content_type=_document_content_type(document),
                database=params["database"],
                collections=metadata.collections,
                quality=metadata.quality,
                metadata_values=metadata.metadata_values,
                transform=options.transform,
                transform_params=options.transform_params,
                txid=params["txid"],
                timeout=options.timeout,
            )
        MLResponseParser.raise_for_status(resp)

    async def _empty_category(
        self,
        category: Category,
        uris: tuple[str, ...],
        stored: dict[str, Metadata],
        params: dict,
        options: _WriteOptions,
    ) -> None:
        """Empty a category a bulk POST leaves although given empty.

        Temporal documents refuse a category delete, so they get patches each.
        """
        if not uris:
            return
        if options.temporal_collection is not None:
            for uri in uris:
                await self._send_patches(
                    uri,
                    _temporal_emptying_patches(category, uri, stored, options),
                    params,
                    options.temporal_collection,
                    options.timeout,
                )
            return
        for batch in _batched_uris(list(uris)):
            resp = await self._rest.documents.delete(
                batch,
                category=category.value,
                database=params["database"],
                txid=params["txid"],
                timeout=options.timeout,
            )
            MLResponseParser.raise_for_status(resp)

    async def read(
        self,
        uris: str | list[str] | tuple[str, ...] | set[str],
        *,
        category: Category | str | list[Category | str] | None = None,
        transform: str | None = None,
        transform_params: dict | None = None,
        timestamp: str | None = None,
        temporal_collection: str | None = None,
        database: str | UnsetType | None = UNSET,
        txid: str | UnsetType | None = UNSET,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Document | dict[str, Document]:
        """Return document(s) content or metadata from a MarkLogic database.

        When uris is a string it returns a single Document instance. Otherwise,
        result is a dict mapping URI to Document.

        Parameters
        ----------
        uris : str | list[str] | tuple[str, ...] | set[str]
            One or more URIs for documents in the database.
        category : Category | str | list[Category | str] | None, default None
            The category of data to fetch about the requested document.
        transform : str | None, default None
            Name of a transform installed through ``/v1/config/transforms``.
            MarkLogic applies it to content only; metadata is returned
            untransformed.
        transform_params : dict | None, default None
            Transform parameters, sent as ``trans:{name}``; requires transform.
        timestamp : str | None, default None
            Point in time to read at - the ``ML-Effective-Timestamp`` of an
            earlier response, such as ``SearchReport.effective_timestamp``.
            Every request of the operation uses it, so all documents come from
            one snapshot. The server must still retain that version
            (``XDMP-OLDSTAMP`` otherwise). Cannot be combined with a txid.
            It applies to the REST server's default content database:
            MarkLogic 12.1 ignores it without an error when database names
            another database.
        temporal_collection : str | None, default None
            The temporal collection the documents belong to, set as their
            ``temporal_collection``; the server's metadata cannot tell it apart
            from other collections.
        database : str | None, default unset
            Content database; unset inherits the service scope and None clears it.
        txid : str | None, default unset
            Transaction identifier; unset inherits the service scope and
            None clears it.
        timeout : httpx.Timeout | float | None, default unset
            A per-request HTTP timeout. Unset uses the client's configured
            timeout; None disables every HTTP timeout; a number sets all four
            components to that many seconds; an httpx.Timeout overrides them.
            When the operation issues several requests it applies to each of
            them independently, not as a shared budget, and is not persisted.

        Returns
        -------
        Document | dict[str, Document]
            A single document when uris is a string, otherwise a dict keyed by URI.

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        MarkLogicError
            If MarkLogic returns an error
        WrongParametersError
            If timestamp is combined with a txid (passed or inherited from the
            service scope), or transform_params are given without transform.
        """
        stream = self.read_stream(
            uris,
            category=category,
            transform=transform,
            transform_params=transform_params,
            timestamp=timestamp,
            temporal_collection=temporal_collection,
            database=database,
            txid=txid,
            timeout=timeout,
        )
        if isinstance(uris, str):
            return await stream.__anext__()
        return {cast("str", doc.uri): doc async for doc in stream}

    async def read_stream(
        self,
        uris: str | list[str] | tuple[str, ...] | set[str],
        *,
        category: Category | str | list[Category | str] | None = None,
        transform: str | None = None,
        transform_params: dict | None = None,
        timestamp: str | None = None,
        temporal_collection: str | None = None,
        database: str | UnsetType | None = UNSET,
        txid: str | UnsetType | None = UNSET,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> AsyncIterator[Document]:
        """Return document(s) as an iterator, suitable for batch processing.

        Unlike read(), does not materialize results into a dict. URIs are
        transparently split into batches whose combined query string stays below
        the httpx URL length limit; each batch is a separate HTTP request.

        Parameters
        ----------
        uris : str | list[str] | tuple[str, ...] | set[str]
            One or more URIs for documents in the database.
        category : Category | str | list[Category | str] | None, default None
            The category of data to fetch about the requested document.
        transform : str | None, default None
            Name of a transform installed through ``/v1/config/transforms``.
            MarkLogic applies it to content only; metadata is returned
            untransformed.
        transform_params : dict | None, default None
            Transform parameters, sent as ``trans:{name}``; requires transform.
        timestamp : str | None, default None
            Point in time to read at - the ``ML-Effective-Timestamp`` of an
            earlier response, such as ``SearchReport.effective_timestamp``.
            Every request of the operation uses it, so all documents come from
            one snapshot. The server must still retain that version
            (``XDMP-OLDSTAMP`` otherwise). Cannot be combined with a txid.
            It applies to the REST server's default content database:
            MarkLogic 12.1 ignores it without an error when database names
            another database.
        temporal_collection : str | None, default None
            The temporal collection the documents belong to, set as their
            ``temporal_collection``; the server's metadata cannot tell it apart
            from other collections.
        database : str | None, default unset
            Content database; unset inherits the service scope and None clears it.
        txid : str | None, default unset
            Transaction identifier; unset inherits the service scope and
            None clears it.
        timeout : httpx.Timeout | float | None, default unset
            A per-request HTTP timeout. Unset uses the client's configured
            timeout; None disables every HTTP timeout; a number sets all four
            components to that many seconds; an httpx.Timeout overrides them.
            When the operation issues several requests it applies to each of
            them independently, not as a shared budget, and is not persisted.

        Returns
        -------
        AsyncIterator[Document]
            Documents from the database.

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        MarkLogicError
            If MarkLogic returns an error
        WrongParametersError
            If timestamp is combined with a txid (passed or inherited from the
            service scope), or transform_params are given without transform.
            Raised when iteration starts, before any request.
        """
        scope = self._scope.overridden_by(ServiceScope(database=database, txid=txid))
        params = scope.request_params()
        categories = normalize_category(category)
        for batch in _batched_uris(uris):
            resp = await self._rest.documents.get(
                batch,
                category=categories,
                database=params["database"],
                data_format="json",
                timestamp=timestamp,
                transform=transform,
                transform_params=transform_params,
                txid=params["txid"],
                timeout=timeout,
            )
            MLResponseParser.raise_for_status(resp)
            for doc in DocumentsReader.parse(
                resp,
                categories,
                uris=batch,
                temporal_collection=temporal_collection,
            ):
                yield doc

    async def exists(
        self,
        uri: str,
        *,
        database: str | UnsetType | None = UNSET,
        txid: str | UnsetType | None = UNSET,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> bool:
        """Return whether a document exists, without downloading its content.

        Sends a single HEAD request for one URI.

        Parameters
        ----------
        uri : str
            The URI of a document in the database.
        database : str | None, default unset
            Content database; unset inherits the service scope and None clears it.
        txid : str | None, default unset
            Transaction identifier; unset inherits the service scope and
            None clears it. Inside a transaction, documents it wrote and has not
            committed yet exist.
        timeout : httpx.Timeout | float | None, default unset
            A per-request HTTP timeout. Unset uses the client's configured
            timeout; None disables every HTTP timeout; a number sets all four
            components to that many seconds; an httpx.Timeout overrides them.

        Returns
        -------
        bool
            True when MarkLogic answers 200 (OK), False when it answers
            404 (Not Found).

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        httpx.HTTPStatusError
            If MarkLogic answers any other error status, such as 400 for an
            unknown database, 401 or 403; a HEAD response carries no MarkLogic
            error body.
        MarkLogicError
            If MarkLogic answers a success status other than 200 (OK).
        """
        scope = self._scope.overridden_by(ServiceScope(database=database, txid=txid))
        params = scope.request_params()
        resp = await self._rest.documents.head(
            uri,
            database=params["database"],
            txid=params["txid"],
            timeout=timeout,
        )
        return _document_exists(resp)

    async def delete(
        self,
        uris: str | list[str] | tuple[str, ...] | set[str],
        *,
        category: Category | str | list[Category | str] | None = None,
        database: str | UnsetType | None = UNSET,
        temporal_collection: str | None = None,
        wipe_temporal: bool | None = None,
        txid: str | UnsetType | None = UNSET,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> None:
        """Delete document(s) content or metadata in a MarkLogic database.

        URIs are transparently split into batches whose combined query string
        stays below the httpx URL length limit; each batch is a separate
        HTTP request.

        Parameters
        ----------
        uris : str | list[str] | tuple[str, ...] | set[str]
            The URI of a document to delete.
        category : Category | str | list[Category | str] | None, default None
            The category of data to remove/reset.
        database : str | None, default unset
            Content database; unset inherits the service scope and None clears it.
        temporal_collection : str | None, default None
            Temporal collection name.
        wipe_temporal : bool | None, default None
            Remove all versions of a temporal document.
        txid : str | None, default unset
            Transaction identifier; unset inherits the service scope and
            None clears it.
        timeout : httpx.Timeout | float | None, default unset
            A per-request HTTP timeout. Unset uses the client's configured
            timeout; None disables every HTTP timeout; a number sets all four
            components to that many seconds; an httpx.Timeout overrides them.
            When the operation issues several requests it applies to each of
            them independently, not as a shared budget, and is not persisted.

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        MarkLogicError
            If MarkLogic returns an error
        """
        scope = self._scope.overridden_by(ServiceScope(database=database, txid=txid))
        params = scope.request_params()
        categories = normalize_category(category)
        for batch in _batched_uris(uris):
            resp = await self._rest.documents.delete(
                batch,
                category=categories,
                database=params["database"],
                temporal_collection=temporal_collection,
                wipe_temporal=wipe_temporal,
                txid=params["txid"],
                timeout=timeout,
            )
            MLResponseParser.raise_for_status(resp)

    async def patch_metadata(
        self,
        uris: str | Iterable[str],
        *,
        collections: str | Iterable[str] | None = None,
        add_collections: str | Iterable[str] | None = None,
        delete_collections: str | Iterable[str] | None = None,
        permissions: Mapping | Iterable[Permission | dict] | None = None,
        add_permissions: Mapping[str, str | Iterable[str]] | None = None,
        put_permissions: Mapping[str, str | Iterable[str]] | None = None,
        delete_permissions: str | Iterable[str] | None = None,
        properties: Mapping[str, object] | None = None,
        put_properties: Mapping[str, object] | None = None,
        delete_properties: str | Iterable[str] | None = None,
        quality: int | None = None,
        metadata_values: Mapping[str, object] | None = None,
        put_metadata_values: Mapping[str, object] | None = None,
        delete_metadata_values: str | Iterable[str] | None = None,
        temporal_collection: str | None = None,
        database: str | UnsetType | None = UNSET,
        txid: str | UnsetType | None = UNSET,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
        concurrency: int = 8,
    ) -> None:
        """Change metadata of documents without reading them.

        Each document gets one ``PATCH ?category=metadata`` that keeps everything
        the keywords do not name; it is atomic per document. Bare category
        keywords replace the category, the others modify it; a category cannot
        be both. An emptied category is reset to the server defaults (the
        user's default collections or permissions). A change that may leave
        collections or properties empty next to another change is sent as one
        patch per category, in a transaction of the document's own outside a
        caller's transaction (a MarkLogic 12.1 bug rejects it as one patch).

        Documents are patched concurrently, at most ``concurrency`` at a time;
        inside a caller's transaction one at a time, as MarkLogic runs the
        requests of one transaction serially. After the first failure no new
        request is started and the requests already in flight finish.

        Parameters
        ----------
        uris : str | Iterable[str]
            One or more document URIs; duplicates are patched once.
        collections : str | Iterable[str] | None, default None
            Collections replacing the document's collections; empty removes all.
        add_collections : str | Iterable[str] | None, default None
            Collections to add; a str is one name.
        delete_collections : str | Iterable[str] | None, default None
            Collections to remove; names not assigned are ignored.
        permissions : Mapping | Iterable[Permission | dict] | None, default None
            Permissions replacing the document's permissions (capabilities per role
            name, Permission instances or JSON permission objects).
        add_permissions : Mapping[str, str | Iterable[str]] | None, default None
            Capabilities to add per role; the server keeps one entry per role.
        put_permissions : Mapping[str, str | Iterable[str]] | None, default None
            Roles that get exactly these capabilities, which also weakens them; an
            empty list removes the role.
        delete_permissions : str | Iterable[str] | None, default None
            Roles whose permissions are removed.
        properties : Mapping[str, object] | None, default None
            Properties replacing the document's properties (JSON values).
        put_properties : Mapping[str, object] | None, default None
            Properties to set; other properties are kept.
        delete_properties : str | Iterable[str] | None, default None
            Properties to remove.
        quality : int | None, default None
            The document quality.
        metadata_values : Mapping[str, object] | None, default None
            Metadata values replacing the document's metadata values.
        put_metadata_values : Mapping[str, object] | None, default None
            Metadata values to set; other values are kept.
        delete_metadata_values : str | Iterable[str] | None, default None
            Metadata values to remove.
        temporal_collection : str | None, default None
            The temporal collection of the documents; each patch is a new version.
        database : str | None, default unset
            Content database; unset inherits the service scope and None clears it.
        txid : str | None, default unset
            Transaction identifier; unset inherits the service scope and None
            clears it. Inside a transaction an error is raised as it is, for the
            caller to roll back.
        timeout : httpx.Timeout | float | None, default unset
            A per-request HTTP timeout, applied to each request independently.
            A document's own transaction is limited to its patches times the
            explicit per-call read timeout, at most one hour. Unset or disabled
            read timeouts use one hour.
        concurrency : int, default 8
            The number of documents patched at the same time.

        Raises
        ------
        WrongParametersError
            If nothing is changed, a category is both replaced and modified, a
            name is both added (or put) and deleted, collections are emptied on a
            temporal document, or concurrency is below 1.
            Raised before any request.
        ValueError
            If a name is blank or a capability is unknown; before any request.
        TypeError
            If a value has the wrong type; before any request.
        PartialPatchError
            If any document fails outside a caller's transaction; it lists which
            documents were patched, failed, have an unknown outcome or were not
            sent, with the first error as its cause.
        MarkLogicError
            If MarkLogic returns an error inside a caller's transaction.
        httpx.TimeoutException
            If a request times out inside a caller's transaction.
        """
        if concurrency < 1:
            msg = "concurrency must be at least 1"
            raise WrongParametersError(msg)
        patches = MetadataPatchBuilder.build(
            {
                "collections": collections,
                "add_collections": add_collections,
                "delete_collections": delete_collections,
                "permissions": permissions,
                "add_permissions": add_permissions,
                "put_permissions": put_permissions,
                "delete_permissions": delete_permissions,
                "properties": properties,
                "put_properties": put_properties,
                "delete_properties": delete_properties,
                "quality": quality,
                "metadata_values": metadata_values,
                "put_metadata_values": put_metadata_values,
                "delete_metadata_values": delete_metadata_values,
            },
            temporal=temporal_collection is not None,
        )
        uri_list = _unique_uris(uris)
        scope = self._scope.overridden_by(ServiceScope(database=database, txid=txid))
        params = scope.request_params()
        _log_patch(uri_list, patches, in_caller_transaction=params["txid"] is not None)
        if params["txid"] is not None:
            for uri in uri_list:
                await self._send_patches(
                    uri,
                    patches,
                    params,
                    temporal_collection,
                    timeout,
                )
            return
        outcome = _PatchOutcome(uri_list)
        queue = deque(uri_list)

        async def patch_until_failure() -> None:
            while queue and not outcome.has_failed:
                uri = queue.popleft()
                try:
                    await self._patch_document(
                        uri,
                        patches,
                        params,
                        temporal_collection,
                        timeout,
                    )
                except Exception as error:
                    outcome.record_failure(uri, error)
                else:
                    outcome.record_patched(uri)

        await asyncio.gather(
            *(patch_until_failure() for _ in range(min(concurrency, len(uri_list)))),
        )
        outcome.raise_if_failed()

    async def _patch_document(
        self,
        uri: str,
        patches: list[dict],
        params: dict,
        temporal_collection: str | None,
        timeout: httpx.Timeout | float | UnsetType | None,
    ) -> None:
        """Patch one document; several patches run in a transaction of its own."""
        if len(patches) == 1:
            await self._send_patches(uri, patches, params, temporal_collection, timeout)
            return
        for attempt in range(1, _DEADLOCK_ATTEMPTS + 1):
            if await self._patch_in_own_transaction(
                uri,
                patches,
                params,
                temporal_collection,
                timeout,
                attempt,
            ):
                return

    async def _patch_in_own_transaction(
        self,
        uri: str,
        patches: list[dict],
        params: dict,
        temporal_collection: str | None,
        timeout: httpx.Timeout | float | UnsetType | None,
        attempt: int,
    ) -> bool:
        """Send a document's patches in a transaction the library opens.

        Returns False when the transaction deadlocked and is to be retried.
        """
        try:
            transaction = await async_open_transaction_on(
                self._rest.transactions,
                time_limit=_own_transaction_time_limit(timeout, len(patches)),
                database=params["database"],
                timeout=timeout,
            )
            async with transaction:
                await self._send_patches(
                    uri,
                    patches,
                    {**params, "txid": transaction.id},
                    temporal_collection,
                    timeout,
                )
        except MarkLogicError as error:
            if not _should_retry_deadlock(error, attempt, operation="patch_metadata"):
                raise
            return False
        return True

    async def _send_patches(
        self,
        uri: str,
        patches: list[dict],
        params: dict,
        temporal_collection: str | None,
        timeout: httpx.Timeout | float | UnsetType | None,
    ) -> None:
        """Send a document's patches in order, raising on the first error."""
        for patch in patches:
            resp = await self._rest.documents.patch(
                uri,
                patch,
                category=Category.METADATA.value,
                database=params["database"],
                txid=params["txid"],
                temporal_collection=temporal_collection,
                timeout=timeout,
            )
            MLResponseParser.raise_for_status(resp)


def _document_exists(response: httpx.Response) -> bool:
    """Interpret the response to HEAD /v1/documents as the document's existence.

    Parameters
    ----------
    response : httpx.Response
        The response to HEAD /v1/documents.

    Returns
    -------
    bool
        True for 200 (OK), False for 404 (Not Found).

    Raises
    ------
    httpx.HTTPStatusError
        If MarkLogic answers any other non-success status
    MarkLogicError
        If MarkLogic answers a success status other than 200 (OK)
    """
    if response.status_code == httpx.codes.NOT_FOUND:
        return False
    if response.status_code != httpx.codes.OK:
        MLResponseParser.raise_for_status(response)
        msg = (
            "Expected 200 OK or 404 Not Found when checking a document, "
            f"got {response.status_code}."
        )
        raise MarkLogicError(msg)
    return True


def _ensure_temporal_collections_match(
    data: Document | Metadata | Sequence[Document | Metadata],
    temporal_collection: str | None,
) -> None:
    """Raise if a document's own temporal collection differs from the write's.

    Parameters
    ----------
    data : Document | Metadata | Sequence[Document | Metadata]
        The documents and default metadata of a write.
    temporal_collection : str | None
        The write's temporal collection.

    Raises
    ------
    WrongParametersError
        If a document has a temporal collection other than temporal_collection.
    """
    items = data if isinstance(data, Sequence) else [data]
    for item in items:
        if not isinstance(item, Document):
            continue
        if item.temporal_collection not in (None, temporal_collection):
            msg = (
                f"Document [{item.uri}] belongs to temporal collection "
                f"[{item.temporal_collection}], but the write uses "
                f"temporal_collection={temporal_collection!r}; pass "
                f"temporal_collection={item.temporal_collection!r} to write it "
                f"as a temporal document"
            )
            raise WrongParametersError(msg)


def _unique_uris(
    uris: str | Iterable[str],
) -> list[str]:
    """Return the URIs of a call as a list, in order, without duplicates."""
    return list(dict.fromkeys([uris] if isinstance(uris, str) else uris))


def _log_patch(
    uris: list[str],
    patches: list[dict],
    *,
    in_caller_transaction: bool,
) -> None:
    """Log at debug level which requests a patch_metadata call sends."""
    if in_caller_transaction:
        transactions = "caller's transaction"
    elif len(patches) > 1:
        transactions = "own transaction per document"
    else:
        transactions = "no transaction"
    requests_per_document = len(patches) + (
        2 if len(patches) > 1 and not in_caller_transaction else 0
    )
    logger.debug(
        "patch_metadata: %d documents -> PATCH-M (%d requests, %s)",
        len(uris),
        len(uris) * requests_per_document,
        transactions,
    )


def _document_content_type(document: Document) -> str:
    """Return the URI's media type, or the document format's default if unknown."""
    return (
        Mimetypes.get_mimetype(cast("str", document.uri))
        or _DOCUMENT_CONTENT_TYPES[cast("DocumentType", document.doc_type).value]
    )


def _own_transaction_time_limit(
    timeout: httpx.Timeout | float | UnsetType | None,
    requests: int,
) -> int:
    """Return the time limit of a transaction the library opens, in seconds.

    The requests times the read timeout, kept between the minimum and the
    maximum: long enough for every request to use its timeout, short enough
    that a crashed process does not hold locks for long. An unset timeout or a
    call without a read timeout gets the maximum.
    """
    read_timeout = _read_timeout_seconds(timeout)
    if read_timeout is None:
        return _OWN_TRANSACTION_MAX_SECONDS
    limit = math.ceil(requests * read_timeout)
    return max(_OWN_TRANSACTION_MIN_SECONDS, min(limit, _OWN_TRANSACTION_MAX_SECONDS))


def _read_timeout_seconds(
    timeout: httpx.Timeout | float | UnsetType | None,
) -> float | None:
    """Return the read timeout of a call in seconds, None when it has none."""
    if isinstance(timeout, UnsetType):
        return None
    if isinstance(timeout, httpx.Timeout):
        return timeout.read
    return timeout


class _PatchOutcome:
    """What happened to each document of a patch_metadata call."""

    def __init__(
        self,
        uris: list[str],
    ) -> None:
        self._uris = uris
        self._patched: list[str] = []
        self._failed: dict[str, Exception] = {}
        self._unknown: list[str] = []
        self._first_error: Exception | None = None

    @property
    def has_failed(
        self,
    ) -> bool:
        """Whether a document's request has failed."""
        return self._first_error is not None

    def record_patched(
        self,
        uri: str,
    ) -> None:
        """Record a document whose change was applied."""
        self._patched.append(uri)

    def record_failure(
        self,
        uri: str,
        error: Exception,
    ) -> None:
        """Record a failed document: answered with an error, or of unknown outcome.

        Any error other than an answer from the server (a timeout, a lost
        connection, an unexpected exception) leaves the outcome unknown.
        """
        if isinstance(error, (MarkLogicError, httpx.HTTPStatusError)):
            self._failed[uri] = error
        else:
            self._unknown.append(uri)
        if self._first_error is None:
            self._first_error = error

    def raise_if_failed(
        self,
    ) -> None:
        """Raise PartialPatchError if a document failed.

        Raises
        ------
        PartialPatchError
            If a document failed.
        """
        if self._first_error is None:
            return
        done = {*self._patched, *self._failed, *self._unknown}
        not_sent = [uri for uri in self._uris if uri not in done]
        raise PartialPatchError(
            self._patched,
            self._failed,
            self._unknown,
            not_sent,
        ) from self._first_error


@dataclass(frozen=True)
class _WriteOptions:
    """The per-call options of a write, passed to every request that takes them."""

    transform: str | None
    transform_params: dict | None
    temporal_collection: str | None
    system_time: str | None
    timeout: httpx.Timeout | float | UnsetType | None


def _count_write_requests(
    plan: WritePlan,
    options: _WriteOptions,
) -> int:
    """Return the number of requests a write plan sends, transaction aside."""
    return sum(count for _, _, count in _write_paths(plan, options))


def _write_paths(
    plan: WritePlan,
    options: _WriteOptions,
) -> list[tuple[WritePath, int, int]]:
    """Return each path a write plan uses: name, documents and requests."""
    paths: list[tuple[WritePath, int, int]] = []
    merged_uris = [cast("str", document.uri) for document in plan.merged]
    if plan.merged:
        reads = len(list(_batched_uris(merged_uris)))
        paths.append(("RMW-B", len(plan.merged), reads + 1))
    if plan.as_given:
        documents = sum(1 for item in plan.as_given if isinstance(item, Document))
        posts = 0 if plan.merged else 1
        paths.append(("POST-B", documents, posts))
    if plan.single is not None:
        requests = (
            len(_single_write_patches(plan.single))
            if plan.single.path == "PATCH-M"
            else 1
        )
        paths.append((plan.single.path, 1, requests))
    emptying: tuple[tuple[WritePath, tuple[str, ...]], ...] = (
        ("empty properties", plan.emptied_properties),
        ("empty collections", plan.emptied_collections),
    )
    for name, uris in emptying:
        if uris:
            paths.append((name, len(uris), _emptying_requests(uris, options)))
    return paths


def _emptying_requests(
    uris: tuple[str, ...],
    options: _WriteOptions,
) -> int:
    """Return the requests emptying a category: a patch each for temporal."""
    if options.temporal_collection is not None:
        return len(uris)
    return len(list(_batched_uris(list(uris))))


def _single_write_patches(
    single: SingleWrite,
) -> list[dict]:
    """Return the patches of a single PATCH-M write."""
    metadata = single.document.metadata
    return MetadataPatchBuilder.build(
        {name: getattr(metadata, name) for name in metadata.given},
    )


def _log_write(
    plan: WritePlan,
    options: _WriteOptions,
    *,
    own_transaction: bool,
) -> None:
    """Log at debug level each path a write uses."""
    transaction = "own transaction" if own_transaction else "no own transaction"
    for path, documents, requests in _write_paths(plan, options):
        logger.debug(
            "write: %d documents -> %s (%d requests, %s)",
            documents,
            path,
            requests,
            transaction,
        )


def _is_single_missing_document(
    uris: list[str],
    error: MarkLogicError,
) -> bool:
    """Tell whether a metadata read failed only because its one URI is missing.

    MarkLogic answers a single-URI read of a missing document with 404, but
    leaves missing documents out of a multi-URI read.
    """
    return len(uris) == 1 and error.message_code == "RESTAPI-NODOCUMENT"


def _should_retry_deadlock(
    error: MarkLogicError,
    attempt: int,
    *,
    operation: str,
) -> bool:
    """Tell whether a failed own transaction of an operation is retried.

    MarkLogic retries a deadlocked single-statement request itself, but a
    multi-statement transaction it rolls back has to be repeated by the client.
    """
    if error.message_code != "XDMP-DEADLOCK" or attempt == _DEADLOCK_ATTEMPTS:
        return False
    logger.debug(
        "%s: deadlock, retrying own transaction (attempt %d)",
        operation,
        attempt,
    )
    return True


def _temporal_emptying_patches(
    category: Category,
    uri: str,
    stored: dict[str, Metadata],
    options: _WriteOptions,
) -> list[dict]:
    """Return the patches emptying a category of a temporal document.

    A temporal document ignores a patch deleting all collections, so its stored
    collections are deleted by name, except the ones the server maintains.
    """
    if category == Category.PROPERTIES:
        return [_EMPTY_PROPERTIES_PATCH]
    system = {options.temporal_collection, uri, _TEMPORAL_SYSTEM_COLLECTION}
    stored_collections = stored[uri].collections if uri in stored else []
    names = [name for name in stored_collections or [] if name not in system]
    if not names:
        return []
    return MetadataPatchBuilder.build({"delete_collections": names})
