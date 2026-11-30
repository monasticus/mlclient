"""Higher-level resource extensions service (ResourcesService / AsyncResourcesService).

Calls resource service extensions (REST extensions) and parses their results.
"""

from __future__ import annotations

import json
import xml.etree.ElementTree as ElemTree
from typing import TYPE_CHECKING, cast

from mlclient import _constants as constants
from mlclient import exceptions
from mlclient._options import UNSET, UnsetType
from mlclient.models.documents import Document, MetadataDocument
from mlclient.models.mimetypes import Mimetypes
from mlclient.models.results import ParsedValue
from mlclient.models.types import DocumentType
from mlclient.multipart import MultipartPart, encode_multipart_mixed
from mlclient.services._execution import ExecutionService

if TYPE_CHECKING:
    import httpx

ResourceBody = dict | list | str | bytes | Document | list[Document] | None
"""A request body of a resource extension call."""

_DOCUMENT_TYPE_CONTENT_TYPES = {
    DocumentType.JSON: constants.HEADER_JSON,
    DocumentType.XML: constants.HEADER_XML,
    DocumentType.TEXT: constants.HEADER_PLAIN_TEXT,
    DocumentType.BINARY: constants.HEADER_BINARY,
}


class ResourcesService(ExecutionService):
    """Higher-level service for /v1/resources/{name} endpoints.

    Calls resource service extensions installed in the REST API instance of
    the connection and parses their results like ``ml.eval``. Calling requires
    the rest-reader privilege, and rest-writer for POST, PUT and DELETE.
    """

    def get(
        self,
        name: str,
        params: dict | None = None,
        *,
        data_format: str | None = None,
        database: str | UnsetType | None = UNSET,
        txid: str | UnsetType | None = UNSET,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> ParsedValue:
        """Call the GET method of a resource extension and parse its result.

        Parameters
        ----------
        name : str
            The name of the installed resource extension.
        params : dict | None, default None
            Extension parameters by name without the ``rs:`` prefix; a name
            that already has it is sent unchanged. A list value is repeated,
            so the extension receives a sequence. Booleans are sent as
            ``true`` / ``false``, other values as strings; None is omitted.
        data_format : str | None, default None
            The response format to ask the extension for: json, xml, html, text
            or csv. The endpoint has no format parameter, so the value is sent
            only as the Accept header. The extension reads it from its context
            (``accept-types``) and may still return another type; the result is
            parsed by the type it returns. None sends no Accept header.
        database : str | None, default unset
            Content database name or id; unset inherits the service scope and
            None clears it.
        txid : str | None, default unset
            Transaction identifier; unset inherits the service scope and
            None clears it.
        timeout : httpx.Timeout | float | None, default unset
            A per-request HTTP timeout. Unset uses the client's configured
            timeout; None disables every HTTP timeout; a number sets all four
            components to that many seconds; an httpx.Timeout overrides them.

        Returns
        -------
        ParsedValue
            JSON as dict or list, XML as an element tree, text as str and
            binary content as bytes. Several documents return a list, no
            content returns [].

        Raises
        ------
        WrongParametersError
            If the name is blank or the format is not supported.
        MarkLogicError
            If MarkLogic returns an error, including an extension that is not
            installed or does not implement the method.
        httpx.HTTPStatusError
            If an HTTP failure has no recognized MarkLogic error payload.
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        response = self._rest.resources.get(
            name,
            params=_extension_params(params),
            data_format=data_format,
            **self._request_scope(database, txid),
            timeout=timeout,
        )
        return self._parse_result(response, None)

    def post(
        self,
        name: str,
        body: ResourceBody = None,
        params: dict | None = None,
        *,
        content_type: str | None = None,
        data_format: str | None = None,
        database: str | UnsetType | None = UNSET,
        txid: str | UnsetType | None = UNSET,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> ParsedValue:
        """Call the POST method of a resource extension and parse its result.

        Parameters
        ----------
        name : str
            The name of the installed resource extension.
        body : dict | list | str | bytes | Document | list[Document] | None
            The extension's input. A dict or list is sent as JSON; str or bytes
            are detected as JSON/XML, otherwise str is text and bytes binary;
            a Document is sent with the content type of
            its URI extension or document type; a list of Documents is sent as
            ``multipart/mixed``, one part each. Without a body the extension
            still runs.
        params : dict | None, default None
            Extension parameters by name without the ``rs:`` prefix; a name
            that already has it is sent unchanged. A list value is repeated,
            so the extension receives a sequence. Booleans are sent as
            ``true`` / ``false``, other values as strings; None is omitted.
        content_type : str | None, default None
            Override automatic body type detection. An explicit type avoids
            parsing str/bytes for detection. Documents carry their own type.
        data_format : str | None, default None
            The response format to ask the extension for: json, xml, html, text
            or csv. The endpoint has no format parameter, so the value is sent
            only as the Accept header. The extension reads it from its context
            (``accept-types``) and may still return another type; the result is
            parsed by the type it returns. None sends no Accept header.
        database : str | None, default unset
            Content database name or id; unset inherits the service scope and
            None clears it.
        txid : str | None, default unset
            Transaction identifier; unset inherits the service scope and
            None clears it.
        timeout : httpx.Timeout | float | None, default unset
            A per-request HTTP timeout. Unset uses the client's configured
            timeout; None disables every HTTP timeout; a number sets all four
            components to that many seconds; an httpx.Timeout overrides them.

        Returns
        -------
        ParsedValue
            JSON as dict or list, XML as an element tree, text as str and
            binary content as bytes. Several documents return a list, no
            content returns [].

        Raises
        ------
        WrongParametersError
            If the name is blank, the format is not supported, the body type is
            not supported, a content_type accompanies Documents, or a Document is a
            MetadataDocument without content.
        MarkLogicError
            If MarkLogic returns an error, including an extension that is not
            installed or does not implement the method.
        httpx.HTTPStatusError
            If an HTTP failure has no recognized MarkLogic error payload.
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        body, content_type = _encode_body(body, content_type)
        response = self._rest.resources.post(
            name,
            params=_extension_params(params),
            body=body,
            content_type=content_type,
            data_format=data_format,
            **self._request_scope(database, txid),
            timeout=timeout,
        )
        return self._parse_result(response, None)

    def put(
        self,
        name: str,
        body: ResourceBody = None,
        params: dict | None = None,
        *,
        content_type: str | None = None,
        data_format: str | None = None,
        database: str | UnsetType | None = UNSET,
        txid: str | UnsetType | None = UNSET,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> ParsedValue:
        """Call the PUT method of a resource extension and parse its result.

        Parameters
        ----------
        name : str
            The name of the installed resource extension.
        body : dict | list | str | bytes | Document | list[Document] | None
            The extension's input. A dict or list is sent as JSON; str or bytes
            are detected as JSON/XML, otherwise str is text and bytes binary;
            a Document is sent with the content type of
            its URI extension or document type; a list of Documents is sent as
            ``multipart/mixed``, one part each.
        params : dict | None, default None
            Extension parameters by name without the ``rs:`` prefix; a name
            that already has it is sent unchanged. A list value is repeated,
            so the extension receives a sequence. Booleans are sent as
            ``true`` / ``false``, other values as strings; None is omitted.
        content_type : str | None, default None
            Override automatic body type detection. An explicit type avoids
            parsing str/bytes for detection. Documents carry their own type.
        data_format : str | None, default None
            The response format to ask the extension for: json, xml, html, text
            or csv. The endpoint has no format parameter, so the value is sent
            only as the Accept header. The extension reads it from its context
            (``accept-types``) and may still return another type; the result is
            parsed by the type it returns. None sends no Accept header.
        database : str | None, default unset
            Content database name or id; unset inherits the service scope and
            None clears it.
        txid : str | None, default unset
            Transaction identifier; unset inherits the service scope and
            None clears it.
        timeout : httpx.Timeout | float | None, default unset
            A per-request HTTP timeout. Unset uses the client's configured
            timeout; None disables every HTTP timeout; a number sets all four
            components to that many seconds; an httpx.Timeout overrides them.

        Returns
        -------
        ParsedValue
            JSON as dict or list, XML as an element tree, text as str and
            binary content as bytes. Several documents return a list, no
            content returns [].

        Raises
        ------
        WrongParametersError
            If the name is blank, the format is not supported, the body type is
            not supported, a content_type accompanies Documents, or a Document is a
            MetadataDocument without content.
        MarkLogicError
            If MarkLogic returns an error, including an extension that is not
            installed or does not implement the method.
        httpx.HTTPStatusError
            If an HTTP failure has no recognized MarkLogic error payload.
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        body, content_type = _encode_body(body, content_type)
        response = self._rest.resources.put(
            name,
            params=_extension_params(params),
            body=body,
            content_type=content_type,
            data_format=data_format,
            **self._request_scope(database, txid),
            timeout=timeout,
        )
        return self._parse_result(response, None)

    def delete(
        self,
        name: str,
        params: dict | None = None,
        *,
        data_format: str | None = None,
        database: str | UnsetType | None = UNSET,
        txid: str | UnsetType | None = UNSET,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> ParsedValue:
        """Call the DELETE method of a resource extension and parse its result.

        Parameters
        ----------
        name : str
            The name of the installed resource extension.
        params : dict | None, default None
            Extension parameters by name without the ``rs:`` prefix; a name
            that already has it is sent unchanged. A list value is repeated,
            so the extension receives a sequence. Booleans are sent as
            ``true`` / ``false``, other values as strings; None is omitted.
        data_format : str | None, default None
            The response format to ask the extension for: json, xml, html, text
            or csv. The endpoint has no format parameter, so the value is sent
            only as the Accept header. The extension reads it from its context
            (``accept-types``) and may still return another type; the result is
            parsed by the type it returns. None sends no Accept header.
        database : str | None, default unset
            Content database name or id; unset inherits the service scope and
            None clears it.
        txid : str | None, default unset
            Transaction identifier; unset inherits the service scope and
            None clears it.
        timeout : httpx.Timeout | float | None, default unset
            A per-request HTTP timeout. Unset uses the client's configured
            timeout; None disables every HTTP timeout; a number sets all four
            components to that many seconds; an httpx.Timeout overrides them.

        Returns
        -------
        ParsedValue
            JSON as dict or list, XML as an element tree, text as str and
            binary content as bytes. Several documents return a list, no
            content returns [].

        Raises
        ------
        WrongParametersError
            If the name is blank or the format is not supported.
        MarkLogicError
            If MarkLogic returns an error, including an extension that is not
            installed or does not implement the method.
        httpx.HTTPStatusError
            If an HTTP failure has no recognized MarkLogic error payload.
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        response = self._rest.resources.delete(
            name,
            params=_extension_params(params),
            data_format=data_format,
            **self._request_scope(database, txid),
            timeout=timeout,
        )
        return self._parse_result(response, None)


class AsyncResourcesService(ExecutionService):
    """Async higher-level service for /v1/resources/{name} endpoints.

    Calls resource service extensions installed in the REST API instance of
    the connection and parses their results like ``ml.eval``. Calling requires
    the rest-reader privilege, and rest-writer for POST, PUT and DELETE.
    """

    async def get(
        self,
        name: str,
        params: dict | None = None,
        *,
        data_format: str | None = None,
        database: str | UnsetType | None = UNSET,
        txid: str | UnsetType | None = UNSET,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> ParsedValue:
        """Call the GET method of a resource extension and parse its result.

        Parameters
        ----------
        name : str
            The name of the installed resource extension.
        params : dict | None, default None
            Extension parameters by name without the ``rs:`` prefix; a name
            that already has it is sent unchanged. A list value is repeated,
            so the extension receives a sequence. Booleans are sent as
            ``true`` / ``false``, other values as strings; None is omitted.
        data_format : str | None, default None
            The response format to ask the extension for: json, xml, html, text
            or csv. The endpoint has no format parameter, so the value is sent
            only as the Accept header. The extension reads it from its context
            (``accept-types``) and may still return another type; the result is
            parsed by the type it returns. None sends no Accept header.
        database : str | None, default unset
            Content database name or id; unset inherits the service scope and
            None clears it.
        txid : str | None, default unset
            Transaction identifier; unset inherits the service scope and
            None clears it.
        timeout : httpx.Timeout | float | None, default unset
            A per-request HTTP timeout. Unset uses the client's configured
            timeout; None disables every HTTP timeout; a number sets all four
            components to that many seconds; an httpx.Timeout overrides them.

        Returns
        -------
        ParsedValue
            JSON as dict or list, XML as an element tree, text as str and
            binary content as bytes. Several documents return a list, no
            content returns [].

        Raises
        ------
        WrongParametersError
            If the name is blank or the format is not supported.
        MarkLogicError
            If MarkLogic returns an error, including an extension that is not
            installed or does not implement the method.
        httpx.HTTPStatusError
            If an HTTP failure has no recognized MarkLogic error payload.
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        response = await self._rest.resources.get(
            name,
            params=_extension_params(params),
            data_format=data_format,
            **self._request_scope(database, txid),
            timeout=timeout,
        )
        return self._parse_result(response, None)

    async def post(
        self,
        name: str,
        body: ResourceBody = None,
        params: dict | None = None,
        *,
        content_type: str | None = None,
        data_format: str | None = None,
        database: str | UnsetType | None = UNSET,
        txid: str | UnsetType | None = UNSET,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> ParsedValue:
        """Call the POST method of a resource extension and parse its result.

        Parameters
        ----------
        name : str
            The name of the installed resource extension.
        body : dict | list | str | bytes | Document | list[Document] | None
            The extension's input. A dict or list is sent as JSON; str or bytes
            are detected as JSON/XML, otherwise str is text and bytes binary;
            a Document is sent with the content type of
            its URI extension or document type; a list of Documents is sent as
            ``multipart/mixed``, one part each. Without a body the extension
            still runs.
        params : dict | None, default None
            Extension parameters by name without the ``rs:`` prefix; a name
            that already has it is sent unchanged. A list value is repeated,
            so the extension receives a sequence. Booleans are sent as
            ``true`` / ``false``, other values as strings; None is omitted.
        content_type : str | None, default None
            Override automatic body type detection. An explicit type avoids
            parsing str/bytes for detection. Documents carry their own type.
        data_format : str | None, default None
            The response format to ask the extension for: json, xml, html, text
            or csv. The endpoint has no format parameter, so the value is sent
            only as the Accept header. The extension reads it from its context
            (``accept-types``) and may still return another type; the result is
            parsed by the type it returns. None sends no Accept header.
        database : str | None, default unset
            Content database name or id; unset inherits the service scope and
            None clears it.
        txid : str | None, default unset
            Transaction identifier; unset inherits the service scope and
            None clears it.
        timeout : httpx.Timeout | float | None, default unset
            A per-request HTTP timeout. Unset uses the client's configured
            timeout; None disables every HTTP timeout; a number sets all four
            components to that many seconds; an httpx.Timeout overrides them.

        Returns
        -------
        ParsedValue
            JSON as dict or list, XML as an element tree, text as str and
            binary content as bytes. Several documents return a list, no
            content returns [].

        Raises
        ------
        WrongParametersError
            If the name is blank, the format is not supported, the body type is
            not supported, a content_type accompanies Documents, or a Document is a
            MetadataDocument without content.
        MarkLogicError
            If MarkLogic returns an error, including an extension that is not
            installed or does not implement the method.
        httpx.HTTPStatusError
            If an HTTP failure has no recognized MarkLogic error payload.
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        body, content_type = _encode_body(body, content_type)
        response = await self._rest.resources.post(
            name,
            params=_extension_params(params),
            body=body,
            content_type=content_type,
            data_format=data_format,
            **self._request_scope(database, txid),
            timeout=timeout,
        )
        return self._parse_result(response, None)

    async def put(
        self,
        name: str,
        body: ResourceBody = None,
        params: dict | None = None,
        *,
        content_type: str | None = None,
        data_format: str | None = None,
        database: str | UnsetType | None = UNSET,
        txid: str | UnsetType | None = UNSET,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> ParsedValue:
        """Call the PUT method of a resource extension and parse its result.

        Parameters
        ----------
        name : str
            The name of the installed resource extension.
        body : dict | list | str | bytes | Document | list[Document] | None
            The extension's input. A dict or list is sent as JSON; str or bytes
            are detected as JSON/XML, otherwise str is text and bytes binary;
            a Document is sent with the content type of
            its URI extension or document type; a list of Documents is sent as
            ``multipart/mixed``, one part each.
        params : dict | None, default None
            Extension parameters by name without the ``rs:`` prefix; a name
            that already has it is sent unchanged. A list value is repeated,
            so the extension receives a sequence. Booleans are sent as
            ``true`` / ``false``, other values as strings; None is omitted.
        content_type : str | None, default None
            Override automatic body type detection. An explicit type avoids
            parsing str/bytes for detection. Documents carry their own type.
        data_format : str | None, default None
            The response format to ask the extension for: json, xml, html, text
            or csv. The endpoint has no format parameter, so the value is sent
            only as the Accept header. The extension reads it from its context
            (``accept-types``) and may still return another type; the result is
            parsed by the type it returns. None sends no Accept header.
        database : str | None, default unset
            Content database name or id; unset inherits the service scope and
            None clears it.
        txid : str | None, default unset
            Transaction identifier; unset inherits the service scope and
            None clears it.
        timeout : httpx.Timeout | float | None, default unset
            A per-request HTTP timeout. Unset uses the client's configured
            timeout; None disables every HTTP timeout; a number sets all four
            components to that many seconds; an httpx.Timeout overrides them.

        Returns
        -------
        ParsedValue
            JSON as dict or list, XML as an element tree, text as str and
            binary content as bytes. Several documents return a list, no
            content returns [].

        Raises
        ------
        WrongParametersError
            If the name is blank, the format is not supported, the body type is
            not supported, a content_type accompanies Documents, or a Document is a
            MetadataDocument without content.
        MarkLogicError
            If MarkLogic returns an error, including an extension that is not
            installed or does not implement the method.
        httpx.HTTPStatusError
            If an HTTP failure has no recognized MarkLogic error payload.
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        body, content_type = _encode_body(body, content_type)
        response = await self._rest.resources.put(
            name,
            params=_extension_params(params),
            body=body,
            content_type=content_type,
            data_format=data_format,
            **self._request_scope(database, txid),
            timeout=timeout,
        )
        return self._parse_result(response, None)

    async def delete(
        self,
        name: str,
        params: dict | None = None,
        *,
        data_format: str | None = None,
        database: str | UnsetType | None = UNSET,
        txid: str | UnsetType | None = UNSET,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> ParsedValue:
        """Call the DELETE method of a resource extension and parse its result.

        Parameters
        ----------
        name : str
            The name of the installed resource extension.
        params : dict | None, default None
            Extension parameters by name without the ``rs:`` prefix; a name
            that already has it is sent unchanged. A list value is repeated,
            so the extension receives a sequence. Booleans are sent as
            ``true`` / ``false``, other values as strings; None is omitted.
        data_format : str | None, default None
            The response format to ask the extension for: json, xml, html, text
            or csv. The endpoint has no format parameter, so the value is sent
            only as the Accept header. The extension reads it from its context
            (``accept-types``) and may still return another type; the result is
            parsed by the type it returns. None sends no Accept header.
        database : str | None, default unset
            Content database name or id; unset inherits the service scope and
            None clears it.
        txid : str | None, default unset
            Transaction identifier; unset inherits the service scope and
            None clears it.
        timeout : httpx.Timeout | float | None, default unset
            A per-request HTTP timeout. Unset uses the client's configured
            timeout; None disables every HTTP timeout; a number sets all four
            components to that many seconds; an httpx.Timeout overrides them.

        Returns
        -------
        ParsedValue
            JSON as dict or list, XML as an element tree, text as str and
            binary content as bytes. Several documents return a list, no
            content returns [].

        Raises
        ------
        WrongParametersError
            If the name is blank or the format is not supported.
        MarkLogicError
            If MarkLogic returns an error, including an extension that is not
            installed or does not implement the method.
        httpx.HTTPStatusError
            If an HTTP failure has no recognized MarkLogic error payload.
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        response = await self._rest.resources.delete(
            name,
            params=_extension_params(params),
            data_format=data_format,
            **self._request_scope(database, txid),
            timeout=timeout,
        )
        return self._parse_result(response, None)


def _encode_body(
    body: ResourceBody,
    content_type: str | None,
) -> tuple[str | bytes | None, str | None]:
    """Encode Documents as a request body; leave other bodies to the endpoint.

    Parameters
    ----------
    body : dict | list | str | bytes | Document | list[Document] | None
        A resource extension call's input.
    content_type : str | None
        The explicit content type of the body.

    Returns
    -------
    tuple[str | bytes | None, str | None]
        A Document becomes its content bytes and content type; a nonempty list
        of Documents a ``multipart/mixed`` body with its boundary. Dictionaries
        and lists are serialized as JSON. Strings/bytes remain unchanged; their
        type is inferred only when content_type is None.

    Raises
    ------
    WrongParametersError
        If a content type accompanies Documents, the body type is unsupported,
        or a Document has no content.
    """
    documents = _documents(body)
    if documents is None:
        if body is None:
            return None, content_type
        if isinstance(body, (dict, list)):
            return json.dumps(body), content_type or constants.HEADER_JSON
        if not isinstance(body, (str, bytes)):
            msg = (
                "The body must be a dict, list, str or bytes, "
                f"got {type(body).__name__}"
            )
            raise exceptions.WrongParametersError(msg)
        return body, content_type if content_type is not None else _body_content_type(
            body,
        )
    if content_type is not None:
        msg = "A Document body carries its own content type; omit content_type!"
        raise exceptions.WrongParametersError(msg)
    if isinstance(body, Document):
        return body.content_bytes, _document_content_type(body)
    return encode_multipart_mixed([_document_part(document) for document in documents])


def _documents(body: ResourceBody) -> list[Document] | None:
    """Return the Documents of a body, or None when it holds no Document.

    Parameters
    ----------
    body : dict | list | str | bytes | Document | list[Document] | None
        A resource extension call's input.

    Returns
    -------
    list[Document] | None
        The Document as a one-item list, the Documents of a nonempty list of
        Documents, or None.

    Raises
    ------
    WrongParametersError
        If a Document has no content, or a list mixes Documents with other
        values.
    """
    if isinstance(body, Document):
        documents = [body]
    elif isinstance(body, list) and any(isinstance(item, Document) for item in body):
        if not all(isinstance(item, Document) for item in body):
            msg = "A list body must hold only Documents or only JSON values!"
            raise exceptions.WrongParametersError(msg)
        documents = body
    else:
        return None
    if any(isinstance(document, MetadataDocument) for document in documents):
        msg = "A MetadataDocument has no content to send to a resource extension!"
        raise exceptions.WrongParametersError(msg)
    return documents


def _document_part(document: Document) -> MultipartPart:
    """Return a Document as one part of a multipart/mixed body.

    Parameters
    ----------
    document : Document
        A document with content.

    Returns
    -------
    MultipartPart
        The document content with its Content-Type header.
    """
    return MultipartPart(
        headers={constants.HEADER_NAME_CONTENT_TYPE: _document_content_type(document)},
        content=cast("bytes", document.content_bytes),
    )


def _document_content_type(document: Document) -> str:
    """Return the content type of a Document.

    Parameters
    ----------
    document : Document
        A document with content.

    Returns
    -------
    str
        The mimetype of the URI extension, or the document type's default when
        the URI is missing or its extension unknown.
    """
    mimetype = Mimetypes.get_mimetype(document.uri) if document.uri else None
    return (
        mimetype
        or _DOCUMENT_TYPE_CONTENT_TYPES[cast("DocumentType", document.doc_type)]
    )


def _extension_params(params: dict | None) -> dict:
    """Return resource extension parameters as URL parameters with the ``rs:`` prefix.

    Parameters
    ----------
    params : dict | None
        Parameter names, with or without the ``rs:`` prefix, mapped to values.
        A list or tuple is sent as repeated values, so the extension receives
        a sequence. None is omitted, also inside a list.

    Returns
    -------
    dict
        Prefixed names mapped to the string values MarkLogic receives:
        booleans as ``true`` / ``false``, other values through ``str``.

    Raises
    ------
    WrongParametersError
        If a name is given both with and without the ``rs:`` prefix, or a value
        is a dict, a set or a nested list.
    """
    prefixed_params = {}
    for name, value in (params or {}).items():
        if value is None:
            continue
        prefixed_name = _with_extension_prefix(name)
        if prefixed_name in prefixed_params:
            msg = f"The parameter {prefixed_name} is given twice!"
            raise exceptions.WrongParametersError(msg)
        prefixed_params[prefixed_name] = _extension_param_value(value)
    return prefixed_params


def _with_extension_prefix(name: str) -> str:
    """Return a parameter name with the ``rs:`` prefix, adding it when missing.

    Parameters
    ----------
    name : str
        A resource extension parameter name.

    Returns
    -------
    str
        The prefixed name.
    """
    return name if name.startswith("rs:") else f"rs:{name}"


def _extension_param_value(value: object) -> str | list[str]:
    """Serialize one resource extension parameter value.

    Parameters
    ----------
    value : object
        A single value, or a list or tuple of single values.

    Returns
    -------
    str | list[str]
        The serialized value; a list or tuple becomes a list without None items.

    Raises
    ------
    WrongParametersError
        If the value, or an item of a list or tuple, is a dict, a set, a list
        or a tuple.
    """
    if isinstance(value, (list, tuple)):
        return [_extension_param_item(item) for item in value if item is not None]
    return _extension_param_item(value)


def _extension_param_item(value: object) -> str:
    """Serialize a single resource extension parameter value.

    Parameters
    ----------
    value : object
        A str, number, boolean or other value with a meaningful ``str``.

    Returns
    -------
    str
        Booleans as ``true`` / ``false``, other values through ``str``.

    Raises
    ------
    WrongParametersError
        If the value is a dict, a set, a list or a tuple: MarkLogic receives
        each parameter value as one string.
    """
    if isinstance(value, (dict, set, frozenset, list, tuple)):
        msg = (
            "A resource extension parameter value must be a single value "
            f"or a list of single values, got {type(value).__name__}"
        )
        raise exceptions.WrongParametersError(msg)
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def _body_content_type(body: str | bytes) -> str:
    """Infer JSON/XML locally, then fall back to text or binary.

    Parameters
    ----------
    body : str | bytes
        The unmodified request body.

    Returns
    -------
    str
        A detected JSON/XML media type, otherwise text/plain for strings or
        application/octet-stream for bytes. An explicit type bypasses detection.
    """
    try:
        json.loads(body)
    except (ValueError, RecursionError):
        pass
    else:
        return constants.HEADER_JSON
    try:
        ElemTree.fromstring(body)
    except (ElemTree.ParseError, ValueError):
        return (
            constants.HEADER_PLAIN_TEXT
            if isinstance(body, str)
            else constants.HEADER_BINARY
        )
    return constants.HEADER_XML
