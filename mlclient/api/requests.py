"""RequestsApi / AsyncRequestsApi - mid-level access to MarkLogic request endpoints."""

from __future__ import annotations

from typing import TYPE_CHECKING

from httpx import Response

from mlclient._options import UNSET, UnsetType
from mlclient.calls.requests import RequestGetCall, RequestsGetCall

if TYPE_CHECKING:
    import httpx

    from mlclient.clients.api import ApiClient, AsyncApiClient


class RequestsApi:
    """Mid-level API for ``/manage/v2/requests`` endpoints.

    Read the requests running in the cluster. The resource is read-only.

    Requires the Manage server (port 8002 by default).
    """

    def __init__(self, api: ApiClient) -> None:
        """Bind request operations to a synchronous API client.

        Parameters
        ----------
        api : ApiClient
            The transport used to send requests.
        """
        self._api = api

    def get_list(
        self,
        *,
        data_format: str | None = None,
        view: str | None = None,
        group_id: str | None = None,
        host_id: str | None = None,
        server_id: str | None = None,
        seconds_min: int | None = None,
        full_refs: bool | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Retrieve a summary of the requests running in the cluster.

        Each listed request carries its id (``idref``), elapsed seconds,
        request kind and text, and whether it is an update. Use seconds_min
        to see what still runs, e.g. after a client-side timeout. MarkLogic
        offers no REST endpoint to cancel a request.

        Documentation: https://docs.marklogic.com/REST/GET/manage/v2/requests

        Parameters
        ----------
        data_format : str
            Response format, ``html``, ``json`` or ``xml`` (default, also for None); it
            also sets the Accept header.
        view : str
            A specific view of the returned data. Can be default, schema or describe.
            The schema view requires XML format.
        group_id : str
            Group (id or name) to limit the list to.
        host_id : str
            Host (id or name) to limit the list to.
        server_id : str
            App Server (id or name) to limit the list to;
            a name requires group_id.
        seconds_min : int
            Returns only requests that have been executing for at least
            the specified whole number of seconds.
        full_refs : bool
            Whether to expand every relationship reference rather than only the first
            ones (default false).
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response with the requests summary

        Raises
        ------
        WrongParametersError
            If the format or view is unsupported, or seconds_min is not
            a non-negative integer.
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = RequestsGetCall(
            data_format=data_format,
            view=view,
            group_id=group_id,
            host_id=host_id,
            server_id=server_id,
            seconds_min=seconds_min,
            full_refs=full_refs,
        )
        return self._api.call(call, timeout=timeout)

    def get(
        self,
        request: str,
        *,
        data_format: str | None = None,
        group_id: str | None = None,
        host_id: str | None = None,
        server_id: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Retrieve information on the specified request.

        MarkLogic answers 200 for an id that is not running (any more):
        the response then has no properties (null in JSON).

        Documentation: https://docs.marklogic.com/REST/GET/manage/v2/requests/[id-or-uri]

        Parameters
        ----------
        request : str
            Use a numeric request id, such as the ``idref`` of a get_list item.
            The endpoint reference documents an id or URI. On MarkLogic
            10.0-11, 11.3.7 and 12.1.0, the returned ``uriref`` and a
            non-numeric identifier instead produce 500 XDMP-CAST.
        data_format : str
            Response format, ``html``, ``json`` or ``xml`` (default, also for None); it
            also sets the Accept header.
        group_id : str
            Group (id or name) the request runs in.
        host_id : str
            Host (id or name) the request runs on.
        server_id : str
            App Server (id or name) the request runs on;
            a name requires group_id.
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response with the request details

        Raises
        ------
        WrongParametersError
            If the format is unsupported.
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = RequestGetCall(
            request=request,
            data_format=data_format,
            group_id=group_id,
            host_id=host_id,
            server_id=server_id,
        )
        return self._api.call(call, timeout=timeout)


class AsyncRequestsApi:
    """Async mid-level API for ``/manage/v2/requests`` endpoints."""

    def __init__(self, api: AsyncApiClient) -> None:
        """Bind request operations to an asynchronous API client.

        Parameters
        ----------
        api : AsyncApiClient
            The transport used to send requests.
        """
        self._api = api

    async def get_list(
        self,
        *,
        data_format: str | None = None,
        view: str | None = None,
        group_id: str | None = None,
        host_id: str | None = None,
        server_id: str | None = None,
        seconds_min: int | None = None,
        full_refs: bool | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Retrieve a summary of the requests running in the cluster.

        Each listed request carries its id (``idref``), elapsed seconds,
        request kind and text, and whether it is an update. Use seconds_min
        to see what still runs, e.g. after a client-side timeout. MarkLogic
        offers no REST endpoint to cancel a request.

        Documentation: https://docs.marklogic.com/REST/GET/manage/v2/requests

        Parameters
        ----------
        data_format : str
            Response format, ``html``, ``json`` or ``xml`` (default, also for None); it
            also sets the Accept header.
        view : str
            A specific view of the returned data. Can be default, schema or describe.
            The schema view requires XML format.
        group_id : str
            Group (id or name) to limit the list to.
        host_id : str
            Host (id or name) to limit the list to.
        server_id : str
            App Server (id or name) to limit the list to;
            a name requires group_id.
        seconds_min : int
            Returns only requests that have been executing for at least
            the specified whole number of seconds.
        full_refs : bool
            Whether to expand every relationship reference rather than only the first
            ones (default false).
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response with the requests summary

        Raises
        ------
        WrongParametersError
            If the format or view is unsupported, or seconds_min is not
            a non-negative integer.
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = RequestsGetCall(
            data_format=data_format,
            view=view,
            group_id=group_id,
            host_id=host_id,
            server_id=server_id,
            seconds_min=seconds_min,
            full_refs=full_refs,
        )
        return await self._api.call(call, timeout=timeout)

    async def get(
        self,
        request: str,
        *,
        data_format: str | None = None,
        group_id: str | None = None,
        host_id: str | None = None,
        server_id: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Retrieve information on the specified request.

        MarkLogic answers 200 for an id that is not running (any more):
        the response then has no properties (null in JSON).

        Documentation: https://docs.marklogic.com/REST/GET/manage/v2/requests/[id-or-uri]

        Parameters
        ----------
        request : str
            Use a numeric request id, such as the ``idref`` of a get_list item.
            The endpoint reference documents an id or URI. On MarkLogic
            10.0-11, 11.3.7 and 12.1.0, the returned ``uriref`` and a
            non-numeric identifier instead produce 500 XDMP-CAST.
        data_format : str
            Response format, ``html``, ``json`` or ``xml`` (default, also for None); it
            also sets the Accept header.
        group_id : str
            Group (id or name) the request runs in.
        host_id : str
            Host (id or name) the request runs on.
        server_id : str
            App Server (id or name) the request runs on;
            a name requires group_id.
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response with the request details

        Raises
        ------
        WrongParametersError
            If the format is unsupported.
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = RequestGetCall(
            request=request,
            data_format=data_format,
            group_id=group_id,
            host_id=host_id,
            server_id=server_id,
        )
        return await self._api.call(call, timeout=timeout)
