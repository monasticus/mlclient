"""ForestsApi / AsyncForestsApi - mid-level access to MarkLogic forest endpoints."""

from __future__ import annotations

from typing import TYPE_CHECKING

from httpx import Response

from mlclient._options import UNSET, UnsetType
from mlclient.calls.forests import (
    ForestDeleteCall,
    ForestGetCall,
    ForestPostCall,
    ForestPropertiesGetCall,
    ForestPropertiesPutCall,
    ForestsGetCall,
    ForestsPostCall,
    ForestsPutCall,
)

if TYPE_CHECKING:
    import httpx

    from mlclient.clients.api import ApiClient, AsyncApiClient


class ForestsApi:
    """Mid-level API for ``/manage/v2/forests`` endpoints.

    Create, read, update, and delete forests in the cluster.

    Requires the Manage server (port 8002 by default).
    """

    def __init__(self, api: ApiClient) -> None:
        self._api = api

    def get_list(
        self,
        *,
        data_format: str | None = None,
        view: str | None = None,
        database: str | None = None,
        group: str | None = None,
        host: str | None = None,
        full_refs: bool | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Retrieve data about the forests in the cluster.

        The view parameter selects the level of detail, a summary by default.

        Documentation: https://docs.marklogic.com/REST/GET/manage/v2/forests

        Parameters
        ----------
        data_format : str
            Response format, ``html``, ``json`` or ``xml`` (default, also for None); it
            also sets the Accept header.
        view : str
            A specific view of the returned data.
            Can be either describe, default, status, metrics, schema, storage,
            or properties-schema.
        database : str
            Database (id or name) to limit the list to.
        group : str
            Group (id or name) to limit the list to.
        host : str
            Host (id or name) to limit the list to.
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
            An HTTP response with the forests summary

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = ForestsGetCall(
            data_format=data_format,
            view=view,
            database=database,
            group=group,
            host=host,
            full_refs=full_refs,
        )
        return self._api.call(call, timeout=timeout)

    def create(
        self,
        body: dict,
        *,
        wait_for_forest_to_mount: bool | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Create a forest, with any replicas the body describes.

        A database named in the body gets the new forest attached.

        Documentation: https://docs.marklogic.com/REST/POST/manage/v2/forests

        Parameters
        ----------
        body : str | dict
            A forest properties in XML or JSON format.
        wait_for_forest_to_mount : bool
            Whether the response waits until the new forest is mounted (default true).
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
        call = ForestsPostCall(
            body=body,
            wait_for_forest_to_mount=wait_for_forest_to_mount,
        )
        return self._api.call(call, timeout=timeout)

    def put(
        self,
        body: dict,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Run a bulk operation on forests.

        For example merging several forests into one or moving forest data to another
        directory.

        Documentation: https://docs.marklogic.com/REST/PUT/manage/v2/forests

        Parameters
        ----------
        body : str | dict
            A forest properties in XML or JSON format.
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
        call = ForestsPutCall(body=body)
        return self._api.call(call, timeout=timeout)

    def get(
        self,
        forest: str,
        *,
        data_format: str | None = None,
        view: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Retrieve information about a forest.

        The forest is given by id or name.

        Documentation: https://docs.marklogic.com/REST/GET/manage/v2/forests/[id-or-name]

        Parameters
        ----------
        forest : str
            Forest id or name.
        data_format : str
            Response format, ``html``, ``json`` or ``xml`` (default, also for None); it
            also sets the Accept header.
        view : str
            A specific view of the returned data.
            Can be properties-schema, config, edit, package, describe, status,
            xdmp:server-status or default.
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response with the forest details

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = ForestGetCall(forest=forest, data_format=data_format, view=view)
        return self._api.call(call, timeout=timeout)

    def post(
        self,
        forest: str,
        body: dict,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Change the state of one forest, for example merge, restart or attach.

        Documentation: https://docs.marklogic.com/REST/POST/manage/v2/forests/[id-or-name]

        Parameters
        ----------
        forest : str
            Forest id or name.
        body : dict
            Form properties; must contain 'state', one of clear, merge, restart, attach,
            detach, retire or employ.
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
        call = ForestPostCall(forest=forest, body=body)
        return self._api.call(call, timeout=timeout)

    def delete(
        self,
        forest: str,
        *,
        level: str,
        replicas: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Delete a forest.

        Documentation: https://docs.marklogic.com/REST/DELETE/manage/v2/forests/[id-or-name]

        Parameters
        ----------
        forest : str
            Forest id or name.
        level : str
            Deletion depth: config-only drops the forest configuration but leaves its
            files on disk, full drops both.
        replicas : str
            What to do with replicas: detach keeps them as standalone forests, delete
            removes them as well.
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
        call = ForestDeleteCall(forest=forest, level=level, replicas=replicas)
        return self._api.call(call, timeout=timeout)

    def get_properties(
        self,
        forest: str,
        *,
        data_format: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Retrieve the modifiable properties of a forest.

        Documentation: https://docs.marklogic.com/REST/GET/manage/v2/forests/[id-or-name]/properties

        Parameters
        ----------
        forest : str
            Forest id or name.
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
            An HTTP response with the forest properties

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = ForestPropertiesGetCall(forest=forest, data_format=data_format)
        return self._api.call(call, timeout=timeout)

    def put_properties(
        self,
        forest: str,
        body: dict,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Modify the configuration of a forest.

        Documentation: https://docs.marklogic.com/REST/PUT/manage/v2/forests/[id-or-name]/properties

        Parameters
        ----------
        forest : str
            Forest id or name.
        body : str | dict
            A forest properties in XML or JSON format.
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
        call = ForestPropertiesPutCall(forest=forest, body=body)
        return self._api.call(call, timeout=timeout)


class AsyncForestsApi:
    """Async mid-level API for ``/manage/v2/forests`` endpoints."""

    def __init__(self, api: AsyncApiClient) -> None:
        self._api = api

    async def get_list(
        self,
        *,
        data_format: str | None = None,
        view: str | None = None,
        database: str | None = None,
        group: str | None = None,
        host: str | None = None,
        full_refs: bool | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Retrieve data about the forests in the cluster.

        The view parameter selects the level of detail, a summary by default.

        Documentation: https://docs.marklogic.com/REST/GET/manage/v2/forests

        Parameters
        ----------
        data_format : str
            Response format, ``html``, ``json`` or ``xml`` (default, also for None); it
            also sets the Accept header.
        view : str
            A specific view of the returned data.
            Can be either describe, default, status, metrics, schema, storage,
            or properties-schema.
        database : str
            Database (id or name) to limit the list to.
        group : str
            Group (id or name) to limit the list to.
        host : str
            Host (id or name) to limit the list to.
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
            An HTTP response with the forests summary

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = ForestsGetCall(
            data_format=data_format,
            view=view,
            database=database,
            group=group,
            host=host,
            full_refs=full_refs,
        )
        return await self._api.call(call, timeout=timeout)

    async def create(
        self,
        body: dict,
        *,
        wait_for_forest_to_mount: bool | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Create a forest, with any replicas the body describes.

        A database named in the body gets the new forest attached.

        Documentation: https://docs.marklogic.com/REST/POST/manage/v2/forests

        Parameters
        ----------
        body : str | dict
            A forest properties in XML or JSON format.
        wait_for_forest_to_mount : bool
            Whether the response waits until the new forest is mounted (default true).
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
        call = ForestsPostCall(
            body=body,
            wait_for_forest_to_mount=wait_for_forest_to_mount,
        )
        return await self._api.call(call, timeout=timeout)

    async def put(
        self,
        body: dict,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Run a bulk operation on forests.

        For example merging several forests into one or moving forest data to another
        directory.

        Documentation: https://docs.marklogic.com/REST/PUT/manage/v2/forests

        Parameters
        ----------
        body : str | dict
            A forest properties in XML or JSON format.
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
        call = ForestsPutCall(body=body)
        return await self._api.call(call, timeout=timeout)

    async def get(
        self,
        forest: str,
        *,
        data_format: str | None = None,
        view: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Retrieve information about a forest.

        The forest is given by id or name.

        Documentation: https://docs.marklogic.com/REST/GET/manage/v2/forests/[id-or-name]

        Parameters
        ----------
        forest : str
            Forest id or name.
        data_format : str
            Response format, ``html``, ``json`` or ``xml`` (default, also for None); it
            also sets the Accept header.
        view : str
            A specific view of the returned data.
            Can be properties-schema, config, edit, package, describe, status,
            xdmp:server-status or default.
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this call. Unset uses the client's
            configured timeout; None disables every HTTP timeout; a number sets
            all four components to that many seconds; an httpx.Timeout overrides
            them. It is an execution option, never sent as a request parameter.

        Returns
        -------
        Response
            An HTTP response with the forest details

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = ForestGetCall(forest=forest, data_format=data_format, view=view)
        return await self._api.call(call, timeout=timeout)

    async def post(
        self,
        forest: str,
        body: dict,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Change the state of one forest, for example merge, restart or attach.

        Documentation: https://docs.marklogic.com/REST/POST/manage/v2/forests/[id-or-name]

        Parameters
        ----------
        forest : str
            Forest id or name.
        body : dict
            Form properties; must contain 'state', one of clear, merge, restart, attach,
            detach, retire or employ.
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
        call = ForestPostCall(forest=forest, body=body)
        return await self._api.call(call, timeout=timeout)

    async def delete(
        self,
        forest: str,
        *,
        level: str,
        replicas: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Delete a forest.

        Documentation: https://docs.marklogic.com/REST/DELETE/manage/v2/forests/[id-or-name]

        Parameters
        ----------
        forest : str
            Forest id or name.
        level : str
            Deletion depth: config-only drops the forest configuration but leaves its
            files on disk, full drops both.
        replicas : str
            What to do with replicas: detach keeps them as standalone forests, delete
            removes them as well.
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
        call = ForestDeleteCall(forest=forest, level=level, replicas=replicas)
        return await self._api.call(call, timeout=timeout)

    async def get_properties(
        self,
        forest: str,
        *,
        data_format: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Retrieve the modifiable properties of a forest.

        Documentation: https://docs.marklogic.com/REST/GET/manage/v2/forests/[id-or-name]/properties

        Parameters
        ----------
        forest : str
            Forest id or name.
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
            An HTTP response with the forest properties

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = ForestPropertiesGetCall(forest=forest, data_format=data_format)
        return await self._api.call(call, timeout=timeout)

    async def put_properties(
        self,
        forest: str,
        body: dict,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Modify the configuration of a forest.

        Documentation: https://docs.marklogic.com/REST/PUT/manage/v2/forests/[id-or-name]/properties

        Parameters
        ----------
        forest : str
            Forest id or name.
        body : str | dict
            A forest properties in XML or JSON format.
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
        call = ForestPropertiesPutCall(forest=forest, body=body)
        return await self._api.call(call, timeout=timeout)
