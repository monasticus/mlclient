"""ServersApi / AsyncServersApi - mid-level access to MarkLogic server endpoints."""

from __future__ import annotations

from typing import TYPE_CHECKING

from httpx import Response

from mlclient._options import UNSET, UnsetType
from mlclient.calls.servers import (
    ServerDeleteCall,
    ServerGetCall,
    ServerPropertiesGetCall,
    ServerPropertiesPutCall,
    ServersGetCall,
    ServersPostCall,
)

if TYPE_CHECKING:
    import httpx

    from mlclient.clients.api import ApiClient, AsyncApiClient


class ServersApi:
    """Mid-level API for ``/manage/v2/servers`` endpoints.

    Create, read, update, and delete App Servers in the cluster.

    Requires the Manage server (port 8002 by default).
    """

    def __init__(self, api: ApiClient) -> None:
        self._api = api

    def get_list(
        self,
        *,
        data_format: str | None = None,
        group_id: str | None = None,
        view: str | None = None,
        full_refs: bool | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Retrieve data about the App Servers in the cluster.

        The view parameter selects the level of detail, a summary by default.

        Documentation: https://docs.marklogic.com/REST/GET/manage/v2/servers

        Parameters
        ----------
        data_format : str
            Response format, ``html``, ``json`` or ``xml`` (default, also for None); it
            also sets the Accept header.
        group_id : str
            Group (id or name) to limit the list to; all App Servers when omitted.
        view : str
            A specific view of the returned data.
            Can be schema, properties-schema, metrics, package, describe, or default.
        full_refs : bool
            Whether to expand every relationship reference rather than only the first
            ones (default false). Ignored for view=package.
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response with the servers summary

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = ServersGetCall(
            data_format=data_format,
            group_id=group_id,
            view=view,
            full_refs=full_refs,
        )
        return self._api.call(call, timeout=timeout)

    def create(
        self,
        body: str | dict,
        *,
        group_id: str | None = None,
        server_type: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Create a new App Server in the specified group.

        Documentation: https://docs.marklogic.com/REST/POST/manage/v2/servers

        Parameters
        ----------
        body : str | dict
            A server properties in XML or JSON format.
        group_id : str
            Group (id or name) of the new App Server. Give it here or as group-name in
            the body; if both are given they must agree.
        server_type : str
            Kind of App Server: http, odbc, xdbc or webdav. Give it here or in the body;
            if both are given they must agree.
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
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = ServersPostCall(body=body, group_id=group_id, server_type=server_type)
        return self._api.call(call, timeout=timeout)

    def get(
        self,
        server: str,
        group_id: str,
        *,
        data_format: str | None = None,
        view: str | None = None,
        host_id: str | None = None,
        full_refs: bool | None = None,
        modules: bool | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Retrieve data about a specific App Server.

        The server is given by id or name; the view parameter selects the level of
        detail, a summary with links by default.

        Documentation: https://docs.marklogic.com/REST/GET/manage/v2/servers/[id-or-name]

        Parameters
        ----------
        server : str
            App Server id or name.
        group_id : str
            Group (id or name) of the App Server; required.
        data_format : str
            Response format, ``html``, ``json`` or ``xml`` (default, also for None); it
            also sets the Accept header.
        view : str
            A specific view of the returned data.
            Can be properties-schema, config, edit, package, describe, status,
            xdmp:server-status or default.
        host_id : str
            Host (id or name) whose server status to report; used only with view=status.
        full_refs : bool
            Whether to expand every relationship reference rather than only the first
            ones (default false). Ignored for view=package.
        modules : bool
            Whether a view=package result also lists the App Server's modules database
            content (default false). Fails for servers that load modules from the
            filesystem.
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response with the server details

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = ServerGetCall(
            server=server,
            group_id=group_id,
            data_format=data_format,
            view=view,
            host_id=host_id,
            full_refs=full_refs,
            modules=modules,
        )
        return self._api.call(call, timeout=timeout)

    def delete(
        self,
        server: str,
        group_id: str,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Delete the specified App Server from the specified group.

        Documentation: https://docs.marklogic.com/REST/DELETE/manage/v2/servers/[id-or-name]

        Parameters
        ----------
        server : str
            App Server id or name.
        group_id : str
            Group (id or name) of the App Server; required.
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
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = ServerDeleteCall(server=server, group_id=group_id)
        return self._api.call(call, timeout=timeout)

    def get_properties(
        self,
        server: str,
        group_id: str,
        *,
        data_format: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Retrieve the modifiable properties of the specified App Server.

        Documentation: https://docs.marklogic.com/REST/GET/manage/v2/servers/[id-or-name]/properties

        Parameters
        ----------
        server : str
            App Server id or name.
        group_id : str
            Group (id or name) of the App Server; required.
        data_format : str
            Response format, ``html``, ``json`` or ``xml`` (default, also for None); it
            also sets the Accept header.
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response with the server properties

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = ServerPropertiesGetCall(
            server=server,
            group_id=group_id,
            data_format=data_format,
        )
        return self._api.call(call, timeout=timeout)

    def put_properties(
        self,
        server: str,
        group_id: str,
        body: str | dict,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Modify the properties of the specified App Server.

        Documentation: https://docs.marklogic.com/REST/PUT/manage/v2/servers/[id-or-name]/properties

        Parameters
        ----------
        server : str
            App Server id or name.
        group_id : str
            Group (id or name) of the App Server; required.
        body : str | dict
            A server properties in XML or JSON format.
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
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = ServerPropertiesPutCall(server=server, group_id=group_id, body=body)
        return self._api.call(call, timeout=timeout)


class AsyncServersApi:
    """Async mid-level API for ``/manage/v2/servers`` endpoints."""

    def __init__(self, api: AsyncApiClient) -> None:
        self._api = api

    async def get_list(
        self,
        *,
        data_format: str | None = None,
        group_id: str | None = None,
        view: str | None = None,
        full_refs: bool | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Retrieve data about the App Servers in the cluster.

        The view parameter selects the level of detail, a summary by default.

        Documentation: https://docs.marklogic.com/REST/GET/manage/v2/servers

        Parameters
        ----------
        data_format : str
            Response format, ``html``, ``json`` or ``xml`` (default, also for None); it
            also sets the Accept header.
        group_id : str
            Group (id or name) to limit the list to; all App Servers when omitted.
        view : str
            A specific view of the returned data.
            Can be schema, properties-schema, metrics, package, describe, or default.
        full_refs : bool
            Whether to expand every relationship reference rather than only the first
            ones (default false). Ignored for view=package.
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response with the servers summary

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = ServersGetCall(
            data_format=data_format,
            group_id=group_id,
            view=view,
            full_refs=full_refs,
        )
        return await self._api.call(call, timeout=timeout)

    async def create(
        self,
        body: str | dict,
        *,
        group_id: str | None = None,
        server_type: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Create a new App Server in the specified group.

        Documentation: https://docs.marklogic.com/REST/POST/manage/v2/servers

        Parameters
        ----------
        body : str | dict
            A server properties in XML or JSON format.
        group_id : str
            Group (id or name) of the new App Server. Give it here or as group-name in
            the body; if both are given they must agree.
        server_type : str
            Kind of App Server: http, odbc, xdbc or webdav. Give it here or in the body;
            if both are given they must agree.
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
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = ServersPostCall(body=body, group_id=group_id, server_type=server_type)
        return await self._api.call(call, timeout=timeout)

    async def get(
        self,
        server: str,
        group_id: str,
        *,
        data_format: str | None = None,
        view: str | None = None,
        host_id: str | None = None,
        full_refs: bool | None = None,
        modules: bool | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Retrieve data about a specific App Server.

        The server is given by id or name; the view parameter selects the level of
        detail, a summary with links by default.

        Documentation: https://docs.marklogic.com/REST/GET/manage/v2/servers/[id-or-name]

        Parameters
        ----------
        server : str
            App Server id or name.
        group_id : str
            Group (id or name) of the App Server; required.
        data_format : str
            Response format, ``html``, ``json`` or ``xml`` (default, also for None); it
            also sets the Accept header.
        view : str
            A specific view of the returned data.
            Can be properties-schema, config, edit, package, describe, status,
            xdmp:server-status or default.
        host_id : str
            Host (id or name) whose server status to report; used only with view=status.
        full_refs : bool
            Whether to expand every relationship reference rather than only the first
            ones (default false). Ignored for view=package.
        modules : bool
            Whether a view=package result also lists the App Server's modules database
            content (default false). Fails for servers that load modules from the
            filesystem.
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response with the server details

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = ServerGetCall(
            server=server,
            group_id=group_id,
            data_format=data_format,
            view=view,
            host_id=host_id,
            full_refs=full_refs,
            modules=modules,
        )
        return await self._api.call(call, timeout=timeout)

    async def delete(
        self,
        server: str,
        group_id: str,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Delete the specified App Server from the specified group.

        Documentation: https://docs.marklogic.com/REST/DELETE/manage/v2/servers/[id-or-name]

        Parameters
        ----------
        server : str
            App Server id or name.
        group_id : str
            Group (id or name) of the App Server; required.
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
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = ServerDeleteCall(server=server, group_id=group_id)
        return await self._api.call(call, timeout=timeout)

    async def get_properties(
        self,
        server: str,
        group_id: str,
        *,
        data_format: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Retrieve the modifiable properties of the specified App Server.

        Documentation: https://docs.marklogic.com/REST/GET/manage/v2/servers/[id-or-name]/properties

        Parameters
        ----------
        server : str
            App Server id or name.
        group_id : str
            Group (id or name) of the App Server; required.
        data_format : str
            Response format, ``html``, ``json`` or ``xml`` (default, also for None); it
            also sets the Accept header.
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response with the server properties

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = ServerPropertiesGetCall(
            server=server,
            group_id=group_id,
            data_format=data_format,
        )
        return await self._api.call(call, timeout=timeout)

    async def put_properties(
        self,
        server: str,
        group_id: str,
        body: str | dict,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Modify the properties of the specified App Server.

        Documentation: https://docs.marklogic.com/REST/PUT/manage/v2/servers/[id-or-name]/properties

        Parameters
        ----------
        server : str
            App Server id or name.
        group_id : str
            Group (id or name) of the App Server; required.
        body : str | dict
            A server properties in XML or JSON format.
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
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = ServerPropertiesPutCall(server=server, group_id=group_id, body=body)
        return await self._api.call(call, timeout=timeout)
