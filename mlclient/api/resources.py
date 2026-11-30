"""ResourcesApi / AsyncResourcesApi - MarkLogic resource service extensions."""

from __future__ import annotations

from typing import TYPE_CHECKING

from httpx import Response

from mlclient._options import UNSET, UnsetType
from mlclient.calls.resources import (
    ResourceDeleteCall,
    ResourceGetCall,
    ResourcePostCall,
    ResourcePutCall,
)

if TYPE_CHECKING:
    import httpx

    from mlclient.clients.api import ApiClient, AsyncApiClient


class ResourcesApi:
    """Mid-level API for ``/v1/resources/{name}`` endpoints.

    Call resource service extensions (REST extensions) installed in the REST
    API instance.

    Requires a REST app server.
    """

    def __init__(self, api: ApiClient) -> None:
        """Bind resource extension operations to a synchronous API client.

        Parameters
        ----------
        api : ApiClient
            The transport used to send requests.
        """
        self._api = api

    def get(
        self,
        name: str,
        *,
        params: dict | None = None,
        data_format: str | None = None,
        database: str | None = None,
        txid: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Make a GET request to a resource service extension.

        Documentation: https://docs.marklogic.com/REST/GET/v1/resources/[name]

        Parameters
        ----------
        name : str
            The name of a resource service extension installed in the REST API
            instance.
        params : dict | None
            URL parameters exactly as supplied, with the ``rs:`` prefix already
            present for extension arguments. No prefixing or value conversion
            is performed by this layer.
        data_format : str | None
            The response format to ask the extension for: json, xml, html, text
            or csv. The endpoint has no format parameter, so the value is sent
            only as the Accept header. The extension reads it from its context
            (``accept-types``) and may still return another type. None sends no
            Accept header.
        database : str | None
            Perform this operation on the named content database
            instead of the default content database associated with the REST API
            instance. The database can be identified by name or by database id.
        txid : str | None
            The transaction identifier of the multi-statement transaction
            in which to service this request.
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response with the extension's result; several documents
            arrive as ``multipart/mixed``

        Raises
        ------
        WrongParametersError
            If the name is blank or the format is not supported.
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = ResourceGetCall(
            name=name,
            params=params,
            database=database,
            txid=txid,
            data_format=data_format,
        )
        return self._api.call(call, timeout=timeout)

    def post(
        self,
        name: str,
        *,
        params: dict | None = None,
        body: str | bytes | None = None,
        content_type: str | None = None,
        data_format: str | None = None,
        database: str | None = None,
        txid: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Apply an extension-specific POST operation of a resource service extension.

        Documentation: https://docs.marklogic.com/REST/POST/v1/resources/[name]

        Parameters
        ----------
        name : str
            The name of a resource service extension installed in the REST API
            instance.
        params : dict | None
            URL parameters exactly as supplied, with the ``rs:`` prefix already
            present for extension arguments. No prefixing or value conversion
            is performed by this layer.
        body : str | bytes | None
            Pre-encoded request body, sent unchanged. A non-None body requires
            an explicit content_type; use the service for JSON serialization.
        content_type : str | None
            The type of the request body. The accepted values are service
            dependent. No type is inferred. ``multipart/mixed`` with a boundary
            sends several documents.
        data_format : str | None
            The response format to ask the extension for: json, xml, html, text
            or csv. The endpoint has no format parameter, so the value is sent
            only as the Accept header. The extension reads it from its context
            (``accept-types``) and may still return another type. None sends no
            Accept header.
        database : str | None
            Perform this operation on the named content database
            instead of the default content database associated with the REST API
            instance. The database can be identified by name or by database id.
        txid : str | None
            The transaction identifier of the multi-statement transaction
            in which to service this request.
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response with the extension's result; several documents
            arrive as ``multipart/mixed``

        Raises
        ------
        WrongParametersError
            If the name is blank, the format is not supported, the body is not
            a str or bytes, or a body has no content_type.
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = ResourcePostCall(
            name=name,
            params=params,
            body=body,
            content_type=content_type,
            database=database,
            txid=txid,
            data_format=data_format,
        )
        return self._api.call(call, timeout=timeout)

    def put(
        self,
        name: str,
        *,
        params: dict | None = None,
        body: str | bytes | None = None,
        content_type: str | None = None,
        data_format: str | None = None,
        database: str | None = None,
        txid: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Perform the PUT operation of a resource service extension.

        Documentation: https://docs.marklogic.com/REST/PUT/v1/resources/[name]

        Parameters
        ----------
        name : str
            The name of a resource service extension installed in the REST API
            instance.
        params : dict | None
            URL parameters exactly as supplied, with the ``rs:`` prefix already
            present for extension arguments. No prefixing or value conversion
            is performed by this layer.
        body : str | bytes | None
            Pre-encoded request body, sent unchanged. A non-None body requires
            an explicit content_type; use the service for JSON serialization.
        content_type : str | None
            The type of the request body. The accepted values are service
            dependent. No type is inferred. ``multipart/mixed`` with a boundary
            sends several documents.
        data_format : str | None
            The response format to ask the extension for: json, xml, html, text
            or csv. The endpoint has no format parameter, so the value is sent
            only as the Accept header. The extension reads it from its context
            (``accept-types``) and may still return another type. None sends no
            Accept header.
        database : str | None
            Perform this operation on the named content database
            instead of the default content database associated with the REST API
            instance. The database can be identified by name or by database id.
        txid : str | None
            The transaction identifier of the multi-statement transaction
            in which to service this request.
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response with the extension's result; several documents
            arrive as ``multipart/mixed``

        Raises
        ------
        WrongParametersError
            If the name is blank, the format is not supported, the body is not
            a str or bytes, or a body has no content_type.
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = ResourcePutCall(
            name=name,
            params=params,
            body=body,
            content_type=content_type,
            database=database,
            txid=txid,
            data_format=data_format,
        )
        return self._api.call(call, timeout=timeout)

    def delete(
        self,
        name: str,
        *,
        params: dict | None = None,
        data_format: str | None = None,
        database: str | None = None,
        txid: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Send a DELETE request to a resource service extension.

        Documentation: https://docs.marklogic.com/REST/DELETE/v1/resources/[name]

        Parameters
        ----------
        name : str
            The name of a resource service extension installed in the REST API
            instance.
        params : dict | None
            URL parameters exactly as supplied, with the ``rs:`` prefix already
            present for extension arguments. No prefixing or value conversion
            is performed by this layer.
        data_format : str | None
            The response format to ask the extension for: json, xml, html, text
            or csv. The endpoint has no format parameter, so the value is sent
            only as the Accept header. The extension reads it from its context
            (``accept-types``) and may still return another type. None sends no
            Accept header.
        database : str | None
            Perform this operation on the named content database
            instead of the default content database associated with the REST API
            instance. The database can be identified by name or by database id.
        txid : str | None
            The transaction identifier of the multi-statement transaction
            in which to service this request.
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response with the extension's result; several documents
            arrive as ``multipart/mixed``

        Raises
        ------
        WrongParametersError
            If the name is blank or the format is not supported.
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = ResourceDeleteCall(
            name=name,
            params=params,
            database=database,
            txid=txid,
            data_format=data_format,
        )
        return self._api.call(call, timeout=timeout)


class AsyncResourcesApi:
    """Async mid-level API for ``/v1/resources/{name}`` endpoints.

    Call resource service extensions (REST extensions) installed in the REST
    API instance.

    Requires a REST app server.
    """

    def __init__(self, api: AsyncApiClient) -> None:
        """Bind resource extension operations to an asynchronous API client.

        Parameters
        ----------
        api : AsyncApiClient
            The transport used to send requests.
        """
        self._api = api

    async def get(
        self,
        name: str,
        *,
        params: dict | None = None,
        data_format: str | None = None,
        database: str | None = None,
        txid: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Make a GET request to a resource service extension.

        Documentation: https://docs.marklogic.com/REST/GET/v1/resources/[name]

        Parameters
        ----------
        name : str
            The name of a resource service extension installed in the REST API
            instance.
        params : dict | None
            URL parameters exactly as supplied, with the ``rs:`` prefix already
            present for extension arguments. No prefixing or value conversion
            is performed by this layer.
        data_format : str | None
            The response format to ask the extension for: json, xml, html, text
            or csv. The endpoint has no format parameter, so the value is sent
            only as the Accept header. The extension reads it from its context
            (``accept-types``) and may still return another type. None sends no
            Accept header.
        database : str | None
            Perform this operation on the named content database
            instead of the default content database associated with the REST API
            instance. The database can be identified by name or by database id.
        txid : str | None
            The transaction identifier of the multi-statement transaction
            in which to service this request.
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response with the extension's result; several documents
            arrive as ``multipart/mixed``

        Raises
        ------
        WrongParametersError
            If the name is blank or the format is not supported.
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = ResourceGetCall(
            name=name,
            params=params,
            database=database,
            txid=txid,
            data_format=data_format,
        )
        return await self._api.call(call, timeout=timeout)

    async def post(
        self,
        name: str,
        *,
        params: dict | None = None,
        body: str | bytes | None = None,
        content_type: str | None = None,
        data_format: str | None = None,
        database: str | None = None,
        txid: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Apply an extension-specific POST operation of a resource service extension.

        Documentation: https://docs.marklogic.com/REST/POST/v1/resources/[name]

        Parameters
        ----------
        name : str
            The name of a resource service extension installed in the REST API
            instance.
        params : dict | None
            URL parameters exactly as supplied, with the ``rs:`` prefix already
            present for extension arguments. No prefixing or value conversion
            is performed by this layer.
        body : str | bytes | None
            Pre-encoded request body, sent unchanged. A non-None body requires
            an explicit content_type; use the service for JSON serialization.
        content_type : str | None
            The type of the request body. The accepted values are service
            dependent. No type is inferred. ``multipart/mixed`` with a boundary
            sends several documents.
        data_format : str | None
            The response format to ask the extension for: json, xml, html, text
            or csv. The endpoint has no format parameter, so the value is sent
            only as the Accept header. The extension reads it from its context
            (``accept-types``) and may still return another type. None sends no
            Accept header.
        database : str | None
            Perform this operation on the named content database
            instead of the default content database associated with the REST API
            instance. The database can be identified by name or by database id.
        txid : str | None
            The transaction identifier of the multi-statement transaction
            in which to service this request.
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response with the extension's result; several documents
            arrive as ``multipart/mixed``

        Raises
        ------
        WrongParametersError
            If the name is blank, the format is not supported, the body is not
            a str or bytes, or a body has no content_type.
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = ResourcePostCall(
            name=name,
            params=params,
            body=body,
            content_type=content_type,
            database=database,
            txid=txid,
            data_format=data_format,
        )
        return await self._api.call(call, timeout=timeout)

    async def put(
        self,
        name: str,
        *,
        params: dict | None = None,
        body: str | bytes | None = None,
        content_type: str | None = None,
        data_format: str | None = None,
        database: str | None = None,
        txid: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Perform the PUT operation of a resource service extension.

        Documentation: https://docs.marklogic.com/REST/PUT/v1/resources/[name]

        Parameters
        ----------
        name : str
            The name of a resource service extension installed in the REST API
            instance.
        params : dict | None
            URL parameters exactly as supplied, with the ``rs:`` prefix already
            present for extension arguments. No prefixing or value conversion
            is performed by this layer.
        body : str | bytes | None
            Pre-encoded request body, sent unchanged. A non-None body requires
            an explicit content_type; use the service for JSON serialization.
        content_type : str | None
            The type of the request body. The accepted values are service
            dependent. No type is inferred. ``multipart/mixed`` with a boundary
            sends several documents.
        data_format : str | None
            The response format to ask the extension for: json, xml, html, text
            or csv. The endpoint has no format parameter, so the value is sent
            only as the Accept header. The extension reads it from its context
            (``accept-types``) and may still return another type. None sends no
            Accept header.
        database : str | None
            Perform this operation on the named content database
            instead of the default content database associated with the REST API
            instance. The database can be identified by name or by database id.
        txid : str | None
            The transaction identifier of the multi-statement transaction
            in which to service this request.
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response with the extension's result; several documents
            arrive as ``multipart/mixed``

        Raises
        ------
        WrongParametersError
            If the name is blank, the format is not supported, the body is not
            a str or bytes, or a body has no content_type.
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = ResourcePutCall(
            name=name,
            params=params,
            body=body,
            content_type=content_type,
            database=database,
            txid=txid,
            data_format=data_format,
        )
        return await self._api.call(call, timeout=timeout)

    async def delete(
        self,
        name: str,
        *,
        params: dict | None = None,
        data_format: str | None = None,
        database: str | None = None,
        txid: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Send a DELETE request to a resource service extension.

        Documentation: https://docs.marklogic.com/REST/DELETE/v1/resources/[name]

        Parameters
        ----------
        name : str
            The name of a resource service extension installed in the REST API
            instance.
        params : dict | None
            URL parameters exactly as supplied, with the ``rs:`` prefix already
            present for extension arguments. No prefixing or value conversion
            is performed by this layer.
        data_format : str | None
            The response format to ask the extension for: json, xml, html, text
            or csv. The endpoint has no format parameter, so the value is sent
            only as the Accept header. The extension reads it from its context
            (``accept-types``) and may still return another type. None sends no
            Accept header.
        database : str | None
            Perform this operation on the named content database
            instead of the default content database associated with the REST API
            instance. The database can be identified by name or by database id.
        txid : str | None
            The transaction identifier of the multi-statement transaction
            in which to service this request.
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response with the extension's result; several documents
            arrive as ``multipart/mixed``

        Raises
        ------
        WrongParametersError
            If the name is blank or the format is not supported.
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = ResourceDeleteCall(
            name=name,
            params=params,
            database=database,
            txid=txid,
            data_format=data_format,
        )
        return await self._api.call(call, timeout=timeout)
