"""DocumentsApi / AsyncDocumentsApi - MarkLogic documents endpoints."""

from __future__ import annotations

from typing import TYPE_CHECKING

from httpx import Response

from mlclient._options import UNSET, UnsetType
from mlclient.calls.documents import (
    DocumentsDeleteCall,
    DocumentsGetCall,
    DocumentsHeadCall,
    DocumentsPostCall,
)
from mlclient.models.document_parts import DocumentsBodyPart

if TYPE_CHECKING:
    import httpx

    from mlclient.clients.api import ApiClient, AsyncApiClient


class DocumentsApi:
    """Mid-level API for ``/v1/documents`` endpoints.

    Create, read, update, and delete document content and metadata.
    """

    def __init__(self, api: ApiClient) -> None:
        self._api = api

    def get(
        self,
        uri: str | list,
        *,
        database: str | None = None,
        category: str | list | None = None,
        data_format: str | None = None,
        timestamp: str | None = None,
        transform: str | None = None,
        transform_params: dict | None = None,
        txid: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Read document content, metadata or both.

        Documentation: https://docs.marklogic.com/REST/GET/v1/documents

        Parameters
        ----------
        uri : str | list
            Document URI(s) to read; several URIs or categories are requested as a
            multipart/mixed response.
        database : str
            Content database to use instead of the REST server's default; requires the
            ``eval-in`` privilege.
        category : str | list
            What to read: content (default), metadata (every category except content),
            metadata-values, collections, permissions, properties or quality; several
            may be combined.
        data_format : str
            Response format. Metadata reads accept xml or json; content-only reads
            also accept text and binary. Stored content is never converted. For
            metadata it wins over the Accept header unless that header is
            multipart/mixed. None leaves the format to the server.
        timestamp : str
            Point-in-time to read at, typically the ML-Effective-Timestamp value of an
            earlier response. Cannot be combined with txid.
        transform : str
            Name of an installed transform run on every returned document.
        transform_params : dict
            Transform parameter names and values, passed to the named transform.
        txid : str
            Identifier of an open multi-statement transaction to run the request in.
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response with document content and/or metadata

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = DocumentsGetCall(
            uri=uri,
            database=database,
            category=category,
            data_format=data_format,
            timestamp=timestamp,
            transform=transform,
            transform_params=transform_params,
            txid=txid,
        )
        return self._api.call(call, timeout=timeout)

    def head(
        self,
        uri: str,
        *,
        database: str | None = None,
        category: str | list | None = None,
        data_format: str | None = None,
        txid: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Get the headers a GET of one document's content or metadata would return.

        The response has no body: status 200 (OK) when the document exists and
        404 (Not Found) when it does not.

        Documentation: https://docs.marklogic.com/REST/HEAD/v1/documents

        Parameters
        ----------
        uri : str
            URI of the document; only one is allowed.
        database : str
            Content database to use instead of the REST server's default; requires the
            ``eval-in`` privilege.
        category : str | list
            What the headers describe: content (default), metadata (every category
            except content), metadata-values, collections, permissions, properties or
            quality; several may be combined.
        data_format : str
            The format of metadata whose headers are generated: xml or json.
            Content-only requests also accept text and binary without converting
            the stored content or changing its Content-Type.
        txid : str
            Identifier of an open multi-statement transaction to run the request in.
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response without a body, carrying the document's headers
            (Content-Type, vnd.marklogic.document-format, ML-Effective-Timestamp)

        Raises
        ------
        WrongParametersError
            If a category or format is unsupported, or a metadata request
            uses a format other than json or xml.
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = DocumentsHeadCall(
            uri=uri,
            database=database,
            category=category,
            data_format=data_format,
            txid=txid,
        )
        return self._api.call(call, timeout=timeout)

    def post(
        self,
        body_parts: list[DocumentsBodyPart],
        *,
        database: str | None = None,
        transform: str | None = None,
        transform_params: dict | None = None,
        txid: str | None = None,
        temporal_collection: str | None = None,
        system_time: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Insert or update content and/or metadata for multiple documents.

        Documentation: https://docs.marklogic.com/REST/POST/v1/documents

        Parameters
        ----------
        body_parts : list[DocumentsBodyPart]
            A list of multipart request body parts
        database : str
            Content database to use instead of the REST server's default; requires the
            ``eval-in`` privilege.
        transform : str
            Name of an installed transform run on each content part before it is stored;
            metadata parts are not transformed.
        transform_params : dict
            Transform parameter names and values, passed to the named transform.
        txid : str
            Identifier of an open multi-statement transaction to run the request in.
        temporal_collection : str
            Temporal collection the documents are written to.
        system_time : str
            System start time to record instead of the server's clock; used only
            together with temporal_collection.
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response with ``application/json`` body containing
            the write results

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = DocumentsPostCall(
            body_parts=body_parts,
            database=database,
            transform=transform,
            transform_params=transform_params,
            txid=txid,
            temporal_collection=temporal_collection,
            system_time=system_time,
        )
        return self._api.call(call, timeout=timeout)

    def delete(
        self,
        uri: str | list,
        *,
        database: str | None = None,
        category: str | list | None = None,
        txid: str | None = None,
        temporal_collection: str | None = None,
        system_time: str | None = None,
        wipe_temporal: bool | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Remove documents, or reset document metadata.

        Documentation: https://docs.marklogic.com/REST/DELETE/v1/documents

        Parameters
        ----------
        uri : str | list
            Document URI(s) whose content or metadata to remove.
        database : str
            Content database to use instead of the REST server's default; requires the
            ``eval-in`` privilege.
        category : str | list
            What to delete or reset: content (default) deletes the document, metadata
            resets all metadata, and metadata-values, collections, permissions,
            properties or quality reset one part; several may be combined.
        txid : str
            Identifier of an open multi-statement transaction to run the request in.
        temporal_collection : str
            Temporal collection holding the documents to delete. Applies to all
            documents when deleting more than one.
        system_time : str
            System start time to record instead of the server's clock; used only
            together with temporal_collection.
            Applies to all documents when deleting more than one.
        wipe_temporal : bool
            Whether to erase every version of a temporal document instead of a regular
            temporal delete; requires temporal_collection.
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response

        Raises
        ------
        WrongParametersError
            If a category, including an empty string, is not supported.
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = DocumentsDeleteCall(
            uri=uri,
            database=database,
            category=category,
            txid=txid,
            temporal_collection=temporal_collection,
            system_time=system_time,
            wipe_temporal=wipe_temporal,
        )
        return self._api.call(call, timeout=timeout)


class AsyncDocumentsApi:
    """Async mid-level API for ``/v1/documents`` endpoints."""

    def __init__(self, api: AsyncApiClient) -> None:
        self._api = api

    async def get(
        self,
        uri: str | list,
        *,
        database: str | None = None,
        category: str | list | None = None,
        data_format: str | None = None,
        timestamp: str | None = None,
        transform: str | None = None,
        transform_params: dict | None = None,
        txid: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Read document content, metadata or both.

        Documentation: https://docs.marklogic.com/REST/GET/v1/documents

        Parameters
        ----------
        uri : str | list
            Document URI(s) to read; several URIs or categories are requested as a
            multipart/mixed response.
        database : str
            Content database to use instead of the REST server's default; requires the
            ``eval-in`` privilege.
        category : str | list
            What to read: content (default), metadata (every category except content),
            metadata-values, collections, permissions, properties or quality; several
            may be combined.
        data_format : str
            Response format. Metadata reads accept xml or json; content-only reads
            also accept text and binary. Stored content is never converted. For
            metadata it wins over the Accept header unless that header is
            multipart/mixed. None leaves the format to the server.
        timestamp : str
            Point-in-time to read at, typically the ML-Effective-Timestamp value of an
            earlier response. Cannot be combined with txid.
        transform : str
            Name of an installed transform run on every returned document.
        transform_params : dict
            Transform parameter names and values, passed to the named transform.
        txid : str
            Identifier of an open multi-statement transaction to run the request in.
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response with document content and/or metadata

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = DocumentsGetCall(
            uri=uri,
            database=database,
            category=category,
            data_format=data_format,
            timestamp=timestamp,
            transform=transform,
            transform_params=transform_params,
            txid=txid,
        )
        return await self._api.call(call, timeout=timeout)

    async def head(
        self,
        uri: str,
        *,
        database: str | None = None,
        category: str | list | None = None,
        data_format: str | None = None,
        txid: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Get the headers a GET of one document's content or metadata would return.

        The response has no body: status 200 (OK) when the document exists and
        404 (Not Found) when it does not.

        Documentation: https://docs.marklogic.com/REST/HEAD/v1/documents

        Parameters
        ----------
        uri : str
            URI of the document; only one is allowed.
        database : str
            Content database to use instead of the REST server's default; requires the
            ``eval-in`` privilege.
        category : str | list
            What the headers describe: content (default), metadata (every category
            except content), metadata-values, collections, permissions, properties or
            quality; several may be combined.
        data_format : str
            The format of metadata whose headers are generated: xml or json.
            Content-only requests also accept text and binary without converting
            the stored content or changing its Content-Type.
        txid : str
            Identifier of an open multi-statement transaction to run the request in.
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response without a body, carrying the document's headers
            (Content-Type, vnd.marklogic.document-format, ML-Effective-Timestamp)

        Raises
        ------
        WrongParametersError
            If a category or format is unsupported, or a metadata request
            uses a format other than json or xml.
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = DocumentsHeadCall(
            uri=uri,
            database=database,
            category=category,
            data_format=data_format,
            txid=txid,
        )
        return await self._api.call(call, timeout=timeout)

    async def post(
        self,
        body_parts: list[DocumentsBodyPart],
        *,
        database: str | None = None,
        transform: str | None = None,
        transform_params: dict | None = None,
        txid: str | None = None,
        temporal_collection: str | None = None,
        system_time: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Insert or update content and/or metadata for multiple documents.

        Documentation: https://docs.marklogic.com/REST/POST/v1/documents

        Parameters
        ----------
        body_parts : list[DocumentsBodyPart]
            A list of multipart request body parts
        database : str
            Content database to use instead of the REST server's default; requires the
            ``eval-in`` privilege.
        transform : str
            Name of an installed transform run on each content part before it is stored;
            metadata parts are not transformed.
        transform_params : dict
            Transform parameter names and values, passed to the named transform.
        txid : str
            Identifier of an open multi-statement transaction to run the request in.
        temporal_collection : str
            Temporal collection the documents are written to.
        system_time : str
            System start time to record instead of the server's clock; used only
            together with temporal_collection.
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response with ``application/json`` body containing
            the write results

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = DocumentsPostCall(
            body_parts=body_parts,
            database=database,
            transform=transform,
            transform_params=transform_params,
            txid=txid,
            temporal_collection=temporal_collection,
            system_time=system_time,
        )
        return await self._api.call(call, timeout=timeout)

    async def delete(
        self,
        uri: str | list,
        *,
        database: str | None = None,
        category: str | list | None = None,
        txid: str | None = None,
        temporal_collection: str | None = None,
        system_time: str | None = None,
        wipe_temporal: bool | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Remove documents, or reset document metadata.

        Documentation: https://docs.marklogic.com/REST/DELETE/v1/documents

        Parameters
        ----------
        uri : str | list
            Document URI(s) whose content or metadata to remove.
        database : str
            Content database to use instead of the REST server's default; requires the
            ``eval-in`` privilege.
        category : str | list
            What to delete or reset: content (default) deletes the document, metadata
            resets all metadata, and metadata-values, collections, permissions,
            properties or quality reset one part; several may be combined.
        txid : str
            Identifier of an open multi-statement transaction to run the request in.
        temporal_collection : str
            Temporal collection holding the documents to delete. Applies to all
            documents when deleting more than one.
        system_time : str
            System start time to record instead of the server's clock; used only
            together with temporal_collection.
            Applies to all documents when deleting more than one.
        wipe_temporal : bool
            Whether to erase every version of a temporal document instead of a regular
            temporal delete; requires temporal_collection.
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response

        Raises
        ------
        WrongParametersError
            If a category, including an empty string, is not supported.
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = DocumentsDeleteCall(
            uri=uri,
            database=database,
            category=category,
            txid=txid,
            temporal_collection=temporal_collection,
            system_time=system_time,
            wipe_temporal=wipe_temporal,
        )
        return await self._api.call(call, timeout=timeout)
