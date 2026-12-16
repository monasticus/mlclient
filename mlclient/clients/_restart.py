"""Restart readiness support for MarkLogic clients."""

from __future__ import annotations

import asyncio
import json
import logging
import time
from typing import TYPE_CHECKING, NoReturn, Union, cast

import httpx
from httpx import AsyncClient, AsyncHTTPTransport, Response
from httpx_retries import Retry, RetryTransport
from lxml import etree

from mlclient import _constants as const
from mlclient._xml import parse_xml
from mlclient.exceptions import MarkLogicError, MLClientError
from mlclient.http import HTTPConfig
from mlclient.responses import MLResponseParser

if TYPE_CHECKING:
    from collections.abc import Coroutine

logger = logging.getLogger(__name__)

_RestartTimestampBaseline = Union[asyncio.Future, str, None]
_MARKLOGIC_ADMIN_PORT = 8001
_MARKLOGIC_MANAGE_PORT = 8002
_HOSTS_ENDPOINT = "/manage/v2/hosts"
_RESTART_TIMESTAMP_PATH = "/admin/v1/timestamp"


class _RestartWaiter:
    """Wait for MarkLogic readiness after a restart-signaling response."""

    def __init__(
        self,
        config: HTTPConfig,
        *,
        probe_timeout: float = 5.0,
    ) -> None:
        """Initialize _RestartWaiter instance.

        Parameters
        ----------
        config : HTTPConfig
            The client connection configuration. The waiter reaches MarkLogic on
            the same protocol, host, auth handler, SSL verification and retry
            strategy as the client that spawned it, but on the fixed Admin and
            Manage ports.
        probe_timeout : float
            Per-request timeout in seconds for individual readiness probes
        """
        self._config = config
        self._probe_timeout = probe_timeout

    def wait_for_restart_completion(
        self,
        response: Response | None,
        *,
        timeout: float,
        poll_interval: float,
        retry: Retry | None = None,
    ) -> None:
        """Wait until the Admin timestamp endpoint confirms MarkLogic readiness.

        Some MarkLogic Management and Admin API operations apply configuration
        changes asynchronously. When such an operation triggers a restart,
        MarkLogic returns ``202 Accepted`` together with
        ``Location: /admin/v1/timestamp`` and a ``restart`` payload body
        containing one or more ``last-startup`` timestamps keyed by host id.
        The Admin API documentation defines ``GET /admin/v1/timestamp`` on port
        ``8001`` as the readiness probe used to verify when MarkLogic is
        operational again. This endpoint is host-specific; operations which
        restart multiple hosts therefore require checking each affected host
        separately. There is no single cluster-wide readiness endpoint involved.

        This helper supports two usage modes:

        - If ``response`` is omitted or is not recognized as a restart
          response, the method performs a single readiness probe against
          ``/admin/v1/timestamp`` using a retry policy tailored to restart
          windows.
        - If ``response`` is recognized as a restart response, the method waits
          until all affected hosts reported in the restart payload return
          ``200 OK`` from ``/admin/v1/timestamp`` with timestamps different from
          their corresponding ``last-startup`` values. These host checks run
          concurrently. The current client host is probed immediately while
          host-id to host-name resolution from ``/manage/v2/hosts`` runs in
          parallel for the remaining hosts. If the current client host is one of
          the affected hosts, the method still waits for a timestamp newer than
          that host's own ``last-startup`` value. If host-id resolution fails,
          the method falls back to polling the current host only.

        During an actual restart the timestamp endpoint can temporarily return
        ``503 Service Unavailable`` or fail with transport-level errors such as
        timeouts, connection resets, or protocol disconnects.

        Parameters
        ----------
        response : Response | None
            Optional response returned by an operation that may have initiated a
            restart.
        timeout : float
            Maximum number of seconds to wait for a new startup timestamp when
            the provided response is a recognized restart response.
        poll_interval : float
            Delay between polls after receiving a stale timestamp.
        retry : Retry | None
            Retry strategy used for the Admin readiness checks. If omitted, the
            waiter's default retry strategy is used.

        Raises
        ------
        TimeoutError
            If a recognized restart response is provided but MarkLogic does not
            report a new startup timestamp before ``timeout`` expires.
        MarkLogicError
            If the readiness probe answers a non-retryable error MarkLogic
            described. It is chained from an MLClientError naming the host.
        httpx.HTTPStatusError
            If the readiness probe answers a non-retryable error status without
            a MarkLogic error body, chained the same way.
        MLClientError
            If the readiness probe answers a non-retryable success status other
            than ``200 OK``.
        """
        restart_timestamps = self._get_last_startup_by_host(response)
        self._run_async(
            self._wait_for_restart_readiness(
                restart_timestamps,
                timeout,
                poll_interval,
                retry or self._config.retry,
            ),
        )

    async def async_wait_for_restart_completion(
        self,
        response: Response | None,
        *,
        timeout: float,
        poll_interval: float,
        retry: Retry | None = None,
    ) -> None:
        """Async variant of :meth:`wait_for_restart_completion`.

        Use this from an async context instead of the sync version, which
        cannot run inside an already-running event loop.
        """
        restart_timestamps = self._get_last_startup_by_host(response)
        await self._wait_for_restart_readiness(
            restart_timestamps,
            timeout,
            poll_interval,
            retry or self._config.retry,
        )

    @staticmethod
    def is_restart_response(
        response: Response | None,
    ) -> bool:
        """Return whether a response signals MarkLogic restart readiness flow."""
        if response is None or response.status_code != httpx.codes.ACCEPTED:
            return False

        location = response.headers.get("Location")
        if not location or not location.endswith(_RESTART_TIMESTAMP_PATH):
            return False

        return bool(response.content)

    @staticmethod
    def _get_last_startup_by_host(
        response: Response | None,
    ) -> dict[str, str]:
        """Return restart payload timestamps keyed by host id."""
        if not _RestartWaiter.is_restart_response(response):
            return {}

        response = cast("Response", response)
        content_type = response.headers.get(const.HEADER_NAME_CONTENT_TYPE, "")
        if "json" in content_type:
            return _RestartWaiter._get_last_startup_by_host_from_json(
                response.content,
            )
        return _RestartWaiter._get_last_startup_by_host_from_xml(
            response.content,
        )

    @staticmethod
    def _get_last_startup_by_host_from_json(
        content: bytes,
    ) -> dict[str, str]:
        """Parse restart timestamps from a MarkLogic JSON payload."""
        try:
            data = json.loads(content)
        except json.JSONDecodeError:
            return {}

        restart = data.get("restart")
        if not isinstance(restart, dict):
            return {}

        link = restart.get("link")
        if not isinstance(link, dict) or link.get("uriref") != _RESTART_TIMESTAMP_PATH:
            return {}

        last_startup = restart.get("last-startup")
        items = last_startup if isinstance(last_startup, list) else [last_startup]
        return {
            item["host-id"]: item["value"]
            for item in items
            if (isinstance(item, dict) and item.get("host-id") and item.get("value"))
        }

    @staticmethod
    def _get_last_startup_by_host_from_xml(
        content: bytes,
    ) -> dict[str, str]:
        """Parse restart timestamps from a MarkLogic XML payload."""
        try:
            root = parse_xml(content)
        except etree.XMLSyntaxError:
            return {}

        if not etree.QName(root).localname.endswith("restart"):
            return {}

        link = root.find(".//{*}uriref")
        if link is None or (link.text or "").strip() != _RESTART_TIMESTAMP_PATH:
            return {}

        timestamps_by_host: dict[str, str] = {}
        for elem in root.findall(".//{*}last-startup"):
            host_id = elem.attrib.get("host-id")
            timestamp = (elem.text or "").strip()
            if host_id and timestamp:
                timestamps_by_host[host_id] = timestamp
        return timestamps_by_host

    @staticmethod
    def _run_async(coroutine: Coroutine[object, object, None]) -> None:
        """Run an async readiness workflow from a synchronous API."""
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            asyncio.run(coroutine)
            return

        msg = (
            "wait_for_restart_completion() cannot be used from a running event "
            "loop. Use a synchronous context or add an async variant."
        )
        coroutine.close()
        raise RuntimeError(msg)

    async def _wait_for_restart_readiness(
        self,
        restart_timestamps: dict[str, str],
        timeout: float,
        poll_interval: float,
        retry: Retry,
    ) -> None:
        """Wait for restart readiness, probing the current host immediately."""
        if not restart_timestamps:
            await self._wait_for_host_ready(
                self._config.host,
                None,
                timeout,
                poll_interval,
                retry,
            )
            return

        if len(restart_timestamps) == 1:
            await self._wait_for_host_ready(
                self._config.host,
                next(iter(restart_timestamps.values())),
                timeout,
                poll_interval,
                retry,
            )
            return

        await self._wait_for_all_restart_hosts_ready(
            restart_timestamps,
            timeout,
            poll_interval,
            retry,
        )

    async def _wait_for_all_restart_hosts_ready(
        self,
        restart_timestamps: dict[str, str],
        timeout: float,
        poll_interval: float,
        retry: Retry,
    ) -> None:
        """Wait for all hosts from a multi-host restart response."""
        current_host_baseline, current_host_task, host_names_task = (
            self._start_current_host_readiness_wait(
                timeout,
                poll_interval,
                retry,
            )
        )
        restart_hosts_by_name = await self._resolve_restart_hosts(
            restart_timestamps,
            host_names_task,
            current_host_baseline,
        )
        await asyncio.gather(
            current_host_task,
            *[
                asyncio.create_task(
                    self._wait_for_host_ready(
                        host,
                        baseline_timestamp,
                        timeout,
                        poll_interval,
                        retry,
                    ),
                )
                for host, baseline_timestamp in restart_hosts_by_name.items()
                if host != self._config.host
            ],
        )

    def _start_current_host_readiness_wait(
        self,
        timeout: float,
        poll_interval: float,
        retry: Retry,
    ) -> tuple[
        asyncio.Future[str | None],
        asyncio.Task[None],
        asyncio.Task[dict[str, str]],
    ]:
        """Start current-host polling and host-id resolution in parallel."""
        loop = asyncio.get_running_loop()
        current_host_baseline: asyncio.Future[str | None] = loop.create_future()
        current_host_task = asyncio.create_task(
            self._wait_for_host_ready(
                self._config.host,
                current_host_baseline,
                timeout,
                poll_interval,
                retry,
            ),
        )
        host_names_task = asyncio.create_task(self._get_host_names_by_id())
        return current_host_baseline, current_host_task, host_names_task

    async def _resolve_restart_hosts(
        self,
        restart_timestamps: dict[str, str],
        host_names_task: asyncio.Task[dict[str, str]],
        current_host_baseline: asyncio.Future[str | None],
    ) -> dict[str, str | None]:
        """Resolve restart host ids to host names, falling back to current host only."""
        try:
            host_names_by_id = await host_names_task
            restart_hosts_by_name = self._get_restart_hosts_by_name(
                restart_timestamps,
                host_names_by_id,
            )
        except Exception as exc:
            logger.warning(
                "Host-id resolution failed, falling back to current host only: %s",
                exc,
            )
            current_host_baseline.set_result(None)
            return {self._config.host: None}
        else:
            current_host_baseline.set_result(
                restart_hosts_by_name.get(self._config.host),
            )
            return dict(restart_hosts_by_name)

    @staticmethod
    def _get_restart_hosts_by_name(
        restart_timestamps: dict[str, str],
        host_names_by_id: dict[str, str],
    ) -> dict[str, str]:
        """Return restart baseline timestamps keyed by host name."""
        return {
            host_names_by_id[host_id]: restart_timestamps[host_id]
            for host_id in restart_timestamps
        }

    async def _get_host_names_by_id(self) -> dict[str, str]:
        """Return MarkLogic host names keyed by host id."""
        async with AsyncClient(
            transport=RetryTransport(
                transport=AsyncHTTPTransport(**self._config.transport_options()),
                retry=self._config.retry,
            ),
            timeout=self._config.timeout,
        ) as client:
            response = await client.get(
                f"{self._config.protocol}://{self._config.host}:{_MARKLOGIC_MANAGE_PORT}"
                f"{_HOSTS_ENDPOINT}",
                auth=self._config.auth,
                params={"format": "json"},
            )

        if response.status_code != httpx.codes.OK:
            return {}

        data = response.json()["host-default-list"]["list-items"]["list-item"]
        hosts = data if isinstance(data, list) else [data]
        return {
            host_info["idref"]: host_info["nameref"]
            for host_info in hosts
            if host_info.get("idref") and host_info.get("nameref")
        }

    async def _wait_for_host_ready(
        self,
        host: str,
        baseline_timestamp: _RestartTimestampBaseline,
        timeout: float,
        poll_interval: float,
        retry: Retry,
    ) -> None:
        """Wait for a single host to report readiness via the timestamp endpoint."""
        async with AsyncClient(
            transport=AsyncHTTPTransport(**self._config.transport_options()),
            headers={"Connection": "close"},
            timeout=self._probe_timeout,
        ) as client:
            await self._poll_host_until_ready(
                client,
                host,
                baseline_timestamp,
                timeout,
                poll_interval,
                retry,
            )

    async def _poll_host_until_ready(
        self,
        client: AsyncClient,
        host: str,
        baseline_timestamp: _RestartTimestampBaseline,
        timeout: float,
        poll_interval: float,
        retry: Retry,
    ) -> None:
        """Poll one host until the timestamp endpoint confirms readiness."""
        deadline = time.monotonic() + timeout
        current_timestamp = ""

        while True:
            current_timestamp = await self._poll_host_once(
                client,
                host,
                current_timestamp,
                baseline_timestamp,
                deadline,
                retry,
            )
            if await self._is_ready_timestamp(current_timestamp, baseline_timestamp):
                return
            await asyncio.sleep(poll_interval)

    async def _poll_host_once(
        self,
        client: AsyncClient,
        host: str,
        current_timestamp: str,
        baseline_timestamp: _RestartTimestampBaseline,
        deadline: float,
        retry: Retry,
    ) -> str:
        """Perform a single timestamp probe for one host."""
        try:
            response = await client.get(
                self._get_timestamp_url(host),
                auth=self._config.auth,
            )
        except Exception as exc:
            if not retry.is_retryable_exception(exc):
                raise
            self._raise_wait_timeout_if_needed(
                host,
                baseline_timestamp,
                deadline,
                exc,
            )
            return current_timestamp

        if response.status_code == httpx.codes.OK:
            current_timestamp = response.text.strip()
            if await self._is_ready_timestamp(
                current_timestamp,
                baseline_timestamp,
                wait_for_pending_baseline=True,
            ):
                return current_timestamp
        elif not retry.is_retryable_status_code(response.status_code):
            self._raise_unexpected_timestamp_status(host, response)

        self._raise_wait_timeout_if_needed(
            host,
            baseline_timestamp,
            deadline,
        )
        return current_timestamp

    def _get_timestamp_url(self, host: str) -> str:
        """Return the Admin timestamp URL for a host."""
        return (
            f"{self._config.protocol}://{host}:{_MARKLOGIC_ADMIN_PORT}"
            f"{_RESTART_TIMESTAMP_PATH}"
        )

    async def _is_ready_timestamp(
        self,
        current_timestamp: str,
        baseline_timestamp: _RestartTimestampBaseline,
        wait_for_pending_baseline: bool = False,
    ) -> bool:
        """Return whether a timestamp proves host readiness."""
        if not current_timestamp:
            return False

        if (
            wait_for_pending_baseline
            and isinstance(baseline_timestamp, asyncio.Future)
            and not baseline_timestamp.done()
        ):
            await baseline_timestamp

        resolved_baseline = self._resolve_baseline_timestamp(baseline_timestamp)
        return resolved_baseline is None or current_timestamp != resolved_baseline

    @staticmethod
    def _resolve_baseline_timestamp(
        baseline_timestamp: _RestartTimestampBaseline,
    ) -> str | None:
        """Return the resolved baseline timestamp, if already available."""
        if isinstance(baseline_timestamp, asyncio.Future):
            if not baseline_timestamp.done():
                return None
            return baseline_timestamp.result()
        return baseline_timestamp

    def _raise_wait_timeout_if_needed(
        self,
        host: str,
        baseline_timestamp: _RestartTimestampBaseline,
        deadline: float,
        cause: Exception | None = None,
    ) -> None:
        """Raise a timeout once the wait deadline has passed."""
        if time.monotonic() < deadline:
            return
        self._raise_wait_timeout(
            host,
            self._resolve_baseline_timestamp(baseline_timestamp),
            cause,
        )

    @staticmethod
    def _raise_wait_timeout(
        host: str,
        previous_timestamp: str | None,
        cause: Exception | None = None,
    ) -> None:
        """Raise a timeout describing which host did not become ready."""
        timestamp_info = (
            f" after baseline timestamp [{previous_timestamp}]"
            if previous_timestamp
            else ""
        )
        msg = (
            f"Timed out waiting for MarkLogic host [{host}] to report readiness"
            f"{timestamp_info} via /admin/v1/timestamp."
        )
        if cause is not None:
            raise TimeoutError(msg) from cause
        raise TimeoutError(msg)

    @staticmethod
    def _raise_unexpected_timestamp_status(
        host: str,
        response: Response,
    ) -> NoReturn:
        """Raise the server's answer to a non-retryable timestamp probe.

        The server's error is chained from an MLClientError naming the host,
        so the traceback shows both the answer and what was being waited for.
        """
        waiting_for = MLClientError(
            f"While waiting for MarkLogic host [{host}] to restart, "
            f"/admin/v1/timestamp answered {response.status_code} instead of 200 OK.",
        )
        try:
            MLResponseParser.raise_for_status(response)
        except (MarkLogicError, httpx.HTTPStatusError) as error:
            raise error from waiting_for
        raise waiting_for
