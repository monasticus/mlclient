"""EvalApi / AsyncEvalApi - mid-level access to MarkLogic eval endpoint."""

from __future__ import annotations

from typing import TYPE_CHECKING

from httpx import Response

from mlclient._options import UNSET, UnsetType
from mlclient.calls.eval import EvalCall

if TYPE_CHECKING:
    import httpx

    from mlclient.clients.api import ApiClient, AsyncApiClient


class EvalApi:
    """Mid-level API for ``/v1/eval`` endpoint.

    Evaluate ad-hoc XQuery or server-side JavaScript queries.
    """

    def __init__(self, api: ApiClient) -> None:
        self._api = api

    def post(
        self,
        *,
        xquery: str | None = None,
        javascript: str | None = None,
        variables: dict | None = None,
        database: str | None = None,
        txid: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Run an ad-hoc XQuery or server-side JavaScript snippet.

        Documentation: https://docs.marklogic.com/REST/POST/v1/eval

        Parameters
        ----------
        xquery : str
            XQuery code to run. Exactly one of xquery and javascript is required.
        javascript : str
            Server-side JavaScript code to run. Exactly one of xquery and javascript is
            required.
        variables : dict
            External variable values bound in the code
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
            the evaluation results

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = EvalCall(
            xquery=xquery,
            javascript=javascript,
            variables=variables,
            database=database,
            txid=txid,
        )
        return self._api.call(call, timeout=timeout)


class AsyncEvalApi:
    """Async mid-level API for ``/v1/eval`` endpoint."""

    def __init__(self, api: AsyncApiClient) -> None:
        self._api = api

    async def post(
        self,
        *,
        xquery: str | None = None,
        javascript: str | None = None,
        variables: dict | None = None,
        database: str | None = None,
        txid: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> Response:
        """Run an ad-hoc XQuery or server-side JavaScript snippet.

        Documentation: https://docs.marklogic.com/REST/POST/v1/eval

        Parameters
        ----------
        xquery : str
            XQuery code to run. Exactly one of xquery and javascript is required.
        javascript : str
            Server-side JavaScript code to run. Exactly one of xquery and javascript is
            required.
        variables : dict
            External variable values bound in the code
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
            the evaluation results

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        """
        call = EvalCall(
            xquery=xquery,
            javascript=javascript,
            variables=variables,
            database=database,
            txid=txid,
        )
        return await self._api.call(call, timeout=timeout)
