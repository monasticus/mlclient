"""InvokeApi / AsyncInvokeApi - mid-level access to MarkLogic invoke endpoint."""

from __future__ import annotations

from typing import TYPE_CHECKING

from httpx import Response

from mlclient._options import UNSET, UnsetType
from mlclient.calls.invoke import InvokeCall

if TYPE_CHECKING:
    import httpx

    from mlclient.clients.api import ApiClient, AsyncApiClient


class InvokeApi:
    """Mid-level API for ``/v1/invoke`` endpoint.

    Evaluate XQuery or server-side JavaScript modules installed in MarkLogic.
    """

    def __init__(self, api: ApiClient) -> None:
        self._api = api

    def post(
        self,
        module: str,
        *,
        variables: dict | None = None,
        database: str | None = None,
        txid: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Run an XQuery or server-side JavaScript module stored on the server.

        Documentation: https://docs.marklogic.com/REST/POST/v1/invoke

        Parameters
        ----------
        module : str
            Path of the module to run, relative to the REST server's modules root. Its
            file extension decides whether it runs as XQuery or JavaScript.
        variables : dict
            External variable values bound in the module
        database : str
            Content database name or ID to use instead of the REST server's default.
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
            An HTTP response with ``multipart/mixed`` body containing
            the module's results

        Raises
        ------
        WrongParametersError
            If the module path is missing or blank.
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = InvokeCall(
            module=module,
            variables=variables,
            database=database,
            txid=txid,
        )
        return self._api.call(call, timeout=timeout)


class AsyncInvokeApi:
    """Async mid-level API for ``/v1/invoke`` endpoint."""

    def __init__(self, api: AsyncApiClient) -> None:
        self._api = api

    async def post(
        self,
        module: str,
        *,
        variables: dict | None = None,
        database: str | None = None,
        txid: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Run an XQuery or server-side JavaScript module stored on the server.

        Documentation: https://docs.marklogic.com/REST/POST/v1/invoke

        Parameters
        ----------
        module : str
            Path of the module to run, relative to the REST server's modules root. Its
            file extension decides whether it runs as XQuery or JavaScript.
        variables : dict
            External variable values bound in the module
        database : str
            Content database name or ID to use instead of the REST server's default.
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
            An HTTP response with ``multipart/mixed`` body containing
            the module's results

        Raises
        ------
        WrongParametersError
            If the module path is missing or blank.
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = InvokeCall(
            module=module,
            variables=variables,
            database=database,
            txid=txid,
        )
        return await self._api.call(call, timeout=timeout)
