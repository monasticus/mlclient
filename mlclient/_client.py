"""The ML Client module (MLClient / AsyncMLClient).

Exports sync and async entry points for MarkLogic interaction
using a layered composition architecture:
    - .http     -> HttpClient / AsyncHttpClient (raw HTTP on main port)
    - .rest     -> RestApi / AsyncRestApi (/v1/* on main port)
    - .manage   -> ManageApi / AsyncManageApi (/manage/v2/*, port 8002 by default)
    - .admin    -> AdminApi / AsyncAdminApi (/admin/v1/* on port 8001)
    - .healthcheck() -> HEAD / on the HealthCheck server (port 7997)
    - .cluster_healthcheck() -> health of every host in the cluster
    - .parser   -> MLResponseParser
    - .documents, .eval, .invoke, .resources, .search -> higher-level services
    - .transaction() -> open a scoped transaction (context manager)
"""

from __future__ import annotations

import asyncio
import logging
from concurrent.futures import ThreadPoolExecutor
from contextlib import suppress
from functools import cached_property
from types import TracebackType
from typing import TYPE_CHECKING, cast

from httpx import Limits, RequestError, Response
from httpx_retries import Retry
from lxml import etree

from mlclient._options import UNSET, UnsetType
from mlclient._utils import get_resource
from mlclient._xml import parse_xml
from mlclient.api.admin import AdminApi, AsyncAdminApi
from mlclient.api.manage import AsyncManageApi, ManageApi
from mlclient.api.rest import AsyncRestApi, RestApi
from mlclient.auth import AuthParam
from mlclient.clients._restart import _RestartWaiter
from mlclient.clients.api import ApiClient, AsyncApiClient
from mlclient.clients.http import _RESTART_RETRY_STRATEGY, AsyncHttpClient, HttpClient
from mlclient.connection import (
    MARKLOGIC_ADMIN_PORT,
    MARKLOGIC_HEALTHCHECK_PORT,
    MARKLOGIC_MANAGE_PORT,
    CloudConfig,
    SSLConfig,
)
from mlclient.exceptions import MarkLogicError
from mlclient.http import DEFAULT_HEALTH_TIMEOUT, NO_RETRY_STRATEGY, HTTPConfig
from mlclient.models.health import ClusterHealth
from mlclient.models.version import MarkLogicVersion
from mlclient.responses import MLResponseParser
from mlclient.services.documents import AsyncDocumentsService, DocumentsService
from mlclient.services.eval import AsyncEvalService, EvalService
from mlclient.services.invoke import AsyncInvokeService, InvokeService
from mlclient.services.resources import AsyncResourcesService, ResourcesService
from mlclient.services.search import AsyncSearchService, SearchService
from mlclient.services.transactions import (
    AsyncTransactionService,
    TransactionService,
    async_open_transaction,
    open_transaction,
)

if TYPE_CHECKING:
    import httpx
    from typing_extensions import Self


logger = logging.getLogger(__name__)

_CLUSTER_STATUS_MIN_MAJOR_VERSION = 11
with get_resource("cluster-hosts.xqy") as _query:
    _CLUSTER_HOSTS_XQUERY = _query.read()
with get_resource("cluster-health.xqy") as _query:
    _CLUSTER_HEALTH_XQUERY = _query.read()


class MLClient:
    """Main entry point for MarkLogic interaction.

    Provides layered access:

    - ``ml.http.get("/endpoint")`` -- raw HTTP
    - ``ml.rest.eval.post(xquery="...")`` -- mid-level REST API (``/v1/*``)
    - ``ml.manage.databases.get_list()`` -- mid-level Management API (``/manage/v2/*``)
    - ``ml.admin.get_timestamp()`` -- mid-level Admin API (``/admin/v1/*``)
    - ``ml.healthcheck()`` -- HEAD ``/`` on the HealthCheck server (port 7997)
    - ``ml.cluster_healthcheck()`` -- health of every host in the cluster
    - ``ml.rest.call(SomeApiCall())`` -- advanced: custom Call objects
    - ``ml.parser.parse(resp)`` -- manual parsing of raw responses
    - ``ml.documents.read("/doc.json")`` -- higher-level, parsed results
    - ``ml.search.documents(query)`` -- higher-level, parsed search results;
      ``ml.search(database=...)`` narrows its scope
    - ``ml.eval.xquery("1+1")`` -- higher-level, parsed results
    - ``ml.invoke.module("/ext/report.xqy")`` -- invoke an installed module
    - ``ml.resources.get("report", {"year": 2026})`` -- call a REST extension
    - ``ml.version`` -- complete MarkLogic version with four numeric parts
    - ``ml.transaction(database=...)`` -- open a scoped transaction (context manager)

    Examples
    --------
    Low-level (raw HTTP) - returns raw multipart response:

    >>> from mlclient import MLClient
    >>> config = {
    ...     "host": "localhost",
    ...     "port": 8000,
    ...     "username": "admin",
    ...     "password": "admin",
    ... }
    >>> with MLClient(**config) as ml:
    ...     resp = ml.http.post(
    ...         "/v1/eval",
    ...         "xquery=xdmp:database()",
    ...         headers={"Content-Type": "application/x-www-form-urlencoded"},
    ...     )
    ...     resp.status_code
    200

    Mid-level REST API (``/v1/*``) - returns httpx.Response:

    >>> with MLClient(**config) as ml:
    ...     resp = ml.rest.eval.post(
    ...         xquery="xdmp:database() => xdmp:database-name()",
    ...     )
    ...     resp.status_code
    200

    Mid-level Management API (``/manage/v2/*``) - returns httpx.Response:

    >>> with MLClient(**config) as ml:
    ...     resp = ml.manage.databases.get_list()
    ...     resp.status_code
    200

    Mid-level Admin API (``/admin/v1/*``) - returns httpx.Response:

    >>> with MLClient(**config) as ml:
    ...     resp = ml.admin.get_timestamp()
    ...     resp.status_code
    200

    Response parsing:

    >>> from mlclient import MLClient
    >>> with MLClient(**config) as ml:
    ...     resp = ml.rest.eval.post(
    ...         xquery="xdmp:database() => xdmp:database-name()",
    ...     )
    ...     parsed = ml.parser.parse(resp)
    ...     print(parsed)
    App-Services

    Higher-level (services) - returns parsed Python objects:

    >>> with MLClient(**config) as ml:
    ...     result = ml.eval.xquery(
    ...         "xdmp:database() => xdmp:database-name()",
    ...     )
    ...     print(result)
    App-Services
    """

    def __init__(
        self,
        protocol: str | UnsetType = UNSET,
        host: str = "localhost",
        port: int | UnsetType = UNSET,
        auth: AuthParam | UnsetType = UNSET,
        username: str = "admin",
        password: str = "admin",
        ssl: SSLConfig | None = None,
        cloud: CloudConfig | None = None,
        retry: Retry | int | None = None,
        limits: Limits | int | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
        *,
        config: HTTPConfig | None = None,
        manage_config: HTTPConfig | None = None,
        admin_config: HTTPConfig | None = None,
        health_config: HTTPConfig | None = None,
    ) -> None:
        """Initialize MLClient instance.

        The connection parameters describe the primary connection. The Manage
        (8002), Admin (8001) and HealthCheck (7997) connections are derived from it
        by default; pass ``manage_config`` / ``admin_config`` / ``health_config``
        only to point them at a different host, credentials or port. The derived
        HealthCheck connection targets port 7997 with no authentication.

        Parameters
        ----------
        protocol : str, default "http"
            A protocol used for HTTP requests (http / https)
        host : str, default "localhost"
            A host name
        port : int, default 8000
            An App Service port
        auth : str | httpx.Auth | AuthConfig | None, default "digest"
            An authentication method: a string shortcut ("basic", "digest",
            "digestbasic", "certificate", "kerberos"), an AuthConfig, a custom
            httpx.Auth, or None
        username : str, default "admin"
            A username
        password : str, default "admin"
            A password
        ssl : SSLConfig | None, default None
            SSL/TLS configuration; a client certificate forces HTTPS and
            defaults the auth method to "certificate"
        cloud : CloudConfig | None, default None
            MarkLogic Cloud configuration; forces HTTPS on port 443 and handles
            authentication via the API key
        retry : Retry | int | None, default DEFAULT_RETRY_STRATEGY
            A retry strategy; an int changes only the default policy's retry count
        limits : httpx.Limits | int | None, default None
            Connection-pool limits; None defers to httpx's own default; an int
            is shorthand for httpx.Limits(max_connections=n)
        timeout : httpx.Timeout | float | None, default unset
            The request timeout. Unset uses DEFAULT_TIMEOUT (connect=5, read=60,
            write=60, pool=5 seconds). None disables every HTTP timeout. A number
            sets all four components to that many seconds. An httpx.Timeout fully
            overrides them without merging. The derived HealthCheck connection
            always uses DEFAULT_HEALTH_TIMEOUT, independent of this value
        config : HTTPConfig | None, default None
            An already-resolved primary configuration; when given, the
            connection parameters above are ignored
        manage_config : HTTPConfig | None, default None
            An already-resolved Manage configuration; when given, it is used
            instead of deriving the Manage connection from the primary
        admin_config : HTTPConfig | None, default None
            An already-resolved Admin configuration; when given, it is used
            instead of deriving the Admin connection from the primary
        health_config : HTTPConfig | None, default None
            An already-resolved HealthCheck configuration; when given, it is used
            instead of deriving the HealthCheck connection (port 7997, no auth,
            no retries, DEFAULT_HEALTH_TIMEOUT) from the primary. Retry and timeout are
            resolved independently: an unspecified retry defaults to no retries
            and an unspecified timeout to DEFAULT_HEALTH_TIMEOUT, while an explicitly
            supplied retry strategy or timeout (including None to disable it) is
            preserved
        """
        self._http = HttpClient(
            protocol=protocol,
            host=host,
            port=port,
            auth=auth,
            username=username,
            password=password,
            ssl=ssl,
            cloud=cloud,
            retry=retry,
            limits=limits,
            timeout=timeout,
            config=config,
        )
        self._manage_http = self._secondary_http(
            manage_config or self._http.config.clone(port=MARKLOGIC_MANAGE_PORT),
        )
        self._admin_http = self._secondary_http(
            admin_config or self._http.config.clone(port=MARKLOGIC_ADMIN_PORT),
        )
        self._health_http = self._secondary_http(
            health_config.with_health_defaults()
            if health_config
            else self._http.config.clone(
                port=MARKLOGIC_HEALTHCHECK_PORT,
                auth=None,
                retry=NO_RETRY_STRATEGY,
                timeout=DEFAULT_HEALTH_TIMEOUT,
            ),
        )

    def __enter__(self) -> Self:
        """Connect and return self for use as a context manager."""
        self.connect()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Disconnect on context manager exit."""
        self.disconnect()

    @property
    def http(self) -> HttpClient:
        """Raw HTTP access through the primary connection.

        Uses the main connection settings and returns raw httpx responses.
        Accessing this property sends no request; request methods open the
        session on demand. The client context manager owns its lifetime.

        Returns
        -------
        HttpClient
            The connection-bound API or service object.
        """
        return self._http

    @cached_property
    def rest(self) -> RestApi:
        """Client REST API on the primary connection (``/v1/*``).

        Requires a REST-enabled App Server. The wrapper is created once per
        client on first access; accessing it sends no request. Endpoint
        methods execute fresh requests and return raw httpx responses.

        Returns
        -------
        RestApi
            The connection-bound API or service object.
        """
        return RestApi(ApiClient(self._http))

    @cached_property
    def manage(self) -> ManageApi:
        """Management API on the configured Manage connection.

        Uses ``manage_config`` when supplied, otherwise the derived Manage
        connection (port 8002 by default). The wrapper is cached per client;
        its session opens on the first request, not when this property is read.

        Returns
        -------
        ManageApi
            The connection-bound API or service object.
        """
        return ManageApi(ApiClient(self._manage_http))

    @cached_property
    def admin(self) -> AdminApi:
        """Administration API on the configured Admin connection.

        Uses ``admin_config`` when supplied, otherwise the derived Admin
        connection (port 8001 by default). The wrapper is cached per client;
        its session opens on the first request, not when this property is read.

        Returns
        -------
        AdminApi
            The connection-bound API or service object.
        """
        return AdminApi(ApiClient(self._admin_http))

    def healthcheck(
        self,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> bool:
        """Report whether the HealthCheck app server (port 7997 by default) is healthy.

        Sends a HEAD request to ``/`` on the HealthCheck connection.

        Parameters
        ----------
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this probe. Unset uses the HealthCheck
            connection's timeout (five seconds per component by default). None
            disables every HTTP timeout; a number sets all four components to
            that many seconds; an httpx.Timeout overrides them.

        Returns
        -------
        bool
            True when the server answered 2xx, False when it answered 5xx

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        httpx.HTTPStatusError
            If the server answered with a 4xx status, which signals a
            misdirected request (the HealthCheck server takes no auth) rather
            than an unhealthy server
        """
        return _healthy_or_raise(self._health_http.head("/", timeout=timeout))

    def cluster_healthcheck(self) -> ClusterHealth:
        """Report whether every host of the cluster is healthy.

        Discovers host names through eval, then evaluates a separate query per
        host to send GET / to its HealthCheck server (port 7997) from inside the
        cluster. Each query uses localhost when probing the host it runs on.
        A host that does not answer 200 within five seconds is unhealthy.
        It needs the eval and HTTP privileges. Multiple hosts are probed in a
        temporary pool of up to 32 threads sharing the client's HTTP session;
        a single host is probed directly.

        When the eval fails with a MarkLogic error (e.g. a missing privilege)
        and the server is MarkLogic 11 or later, the Management API health
        check (``/manage/v2?view=healthcheck``, manage privilege) is read
        instead. It reports the cluster as seen from a single host, so the
        result carries no per-host breakdown. If version discovery fails, the
        original cluster eval error is preserved; transport failures propagate.

        Returns
        -------
        ClusterHealth
            The cluster verdict; ``hosts`` is None when it comes from the
            Management API

        Raises
        ------
        MarkLogicError
            If the eval fails and the server is older than MarkLogic 11,
            or its version cannot be determined, or the Management API
            health check answers with an error MarkLogic described
        httpx.HTTPStatusError
            If the Management API health check answers with an error status
            without a MarkLogic error body
        RequestError
            If a request fails at the HTTP transport level
        ValueError
            If host discovery returns no hosts
        """
        try:
            host_names = cast("list[str]", self.eval.xquery(_CLUSTER_HOSTS_XQUERY))
            if not host_names:
                msg = "Cluster host discovery returned no hosts."
                raise ValueError(msg)
            if len(host_names) == 1:
                results = [self._get_host_health(host_names[0])]
            else:
                with ThreadPoolExecutor(max_workers=min(32, len(host_names))) as pool:
                    results = list(pool.map(self._get_host_health, host_names))
            hosts = dict(zip(host_names, cast("list[bool]", results)))
        except MarkLogicError as eval_error:
            try:
                major_version = self.version.parts[0]
            except (MarkLogicError, ValueError):
                raise eval_error from None
            if major_version < _CLUSTER_STATUS_MIN_MAJOR_VERSION:
                raise
            return _cluster_health_from_status(self._get_cluster_status())
        return ClusterHealth(healthy=all(hosts.values()), hosts=hosts)

    @property
    def parser(self) -> type[MLResponseParser]:
        """Parse raw MarkLogic HTTP responses explicitly.

        Returns the parser class, not a parser instance. Call
        ``ml.parser.parse(response)`` for a response from the raw API.
        Parsing is local and performs no network requests.

        Returns
        -------
        type[MLResponseParser]
            The parser class.
        """
        return MLResponseParser

    @cached_property
    def documents(self) -> DocumentsService:
        """Read, write and delete documents as Python models.

        Uses the primary REST connection and returns parsed documents or
        metadata. The service is created once per client without network I/O.
        Each operation executes its own requests; document results are not cached.

        Returns
        -------
        DocumentsService
            The connection-bound API or service object.
        """
        return DocumentsService(self.rest)

    @cached_property
    def search(self) -> SearchService:
        """Search documents, URIs and lexicon values through the REST Search API.

        Uses the primary REST connection and sends structured, CTS or string
        queries to /v1/search and /v1/values as JSON, without evaluating XQuery.
        The service is created once per client without network I/O; every
        search sends its own request and results are not cached. Call it, as
        in ``ml.search(database="catalog")``, for a service with a narrower
        SearchScope.

        Returns
        -------
        SearchService
            The connection-bound API or service object.
        """
        return SearchService(self.rest)

    @cached_property
    def eval(self) -> EvalService:
        """Evaluate XQuery or JavaScript and parse the returned values.

        Uses the primary REST connection. The service is cached per client,
        not the query results: every evaluation sends a new request.
        Accessing this property alone performs no network I/O.

        Returns
        -------
        EvalService
            The connection-bound API or service object.
        """
        return EvalService(self.rest)

    @cached_property
    def invoke(self) -> InvokeService:
        """Invoke XQuery or JavaScript modules installed in MarkLogic.

        Uses the primary REST connection, whose App Server resolves module
        paths. The service is cached per client, not the results: every
        invocation sends a new request. Accessing this property alone performs
        no network I/O. Call it, as in ``ml.invoke(database="catalog")``, for a
        service with a narrower ServiceScope.

        Returns
        -------
        InvokeService
            The connection-bound API or service object.
        """
        return InvokeService(self.rest)

    @cached_property
    def resources(self) -> ResourcesService:
        """Call resource service extensions (REST extensions) and parse their results.

        Uses the primary REST connection, whose REST API instance has the
        extensions installed. The service is cached per client, not the
        results: every call sends a new request. Accessing this property alone
        performs no network I/O. Call it, as in
        ``ml.resources(database="catalog")``, for a service with a narrower
        ServiceScope.

        Returns
        -------
        ResourcesService
            The connection-bound API or service object.
        """
        return ResourcesService(self.rest)

    @cached_property
    def version(self) -> MarkLogicVersion:
        """Complete MarkLogic version with four unpackable numeric parts.

        The first successful access performs network I/O and caches the value
        on this client instance. Later accesses do not contact the server, even
        after reconnecting; use a new client for a fresh server-version lookup.
        Failed lookups are not cached.

        Resolved from ``xdmp:version()``. When the connecting user lacks the
        eval privilege the query fails; the Manage and Admin server-config
        endpoints are then tried in turn. If every source fails the eval error
        is re-raised. A connection error propagates from the eval attempt --
        auxiliary servers are not queried for eval transport failures.
        Unavailable or malformed fallback responses are skipped.

        Returns
        -------
        MarkLogicVersion
            The full server version. ``parts`` always contains four components,
            with None for missing components; ``str()`` preserves the full version.

        Raises
        ------
        MarkLogicError
            If MarkLogic returns an error and no fallback source succeeds
        RequestError
            If the eval request fails at the HTTP transport level
        ValueError
            If the eval result is not a recognizable version string
        """
        try:
            return MarkLogicVersion(cast("str", self.eval.xquery("xdmp:version()")))
        except MarkLogicError:
            version = self._version_from_secondaries()
            if version is not None:
                return version
            raise

    def _version_from_secondaries(self) -> MarkLogicVersion | None:
        """Read the version from the Manage then the Admin server.

        Returns
        -------
        MarkLogicVersion | None
            The first usable version, or None when both endpoints fail.
            HTTP errors, transport failures and malformed responses are skipped.
        """
        with suppress(RequestError, ValueError, KeyError, TypeError):
            manage = self._manage_http.get(
                "/manage/v2/properties",
                headers={"Accept": "application/json"},
            )
            if manage.is_success:
                return MarkLogicVersion(manage.json()["version"])
        with suppress(RequestError, ValueError, etree.XMLSyntaxError):
            admin = self.admin.get_server_config()
            if admin.is_success:
                return MarkLogicVersion(cast("str", _admin_config_version(admin.text)))
        return None

    def transaction(
        self,
        *,
        name: str | None = None,
        time_limit: int | None = None,
        database: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> TransactionService:
        """Open a multi-statement transaction and return a service scoped to it.

        Use as a context manager to commit on a clean exit and roll back on error:

        >>> with ml.transaction(database="my-db") as txn:  # doctest: +SKIP
        ...     ml.eval.xquery("...", **txn)

        ``timeout`` bounds only the HTTP request that opens the transaction:
        unset uses the client's configured timeout, None disables every HTTP
        timeout, a number sets all four components to that many seconds, and an
        httpx.Timeout overrides them. It is unrelated to ``time_limit``, the
        server-side lifetime of the transaction. Subsequent operations
        (status/commit/rollback and content ops run with ``**txn``) accept their
        own ``timeout``.

        Parameters
        ----------
        name : str | None, default None
            Optional server-side label; it is not the transaction identifier.
        time_limit : int | None, default None
            Server-side transaction lifetime in seconds. None uses the server
            default; this is independent of the HTTP timeout.
        database : str | None, default None
            Content database name or id. None uses the REST server's database.
        timeout : httpx.Timeout | float | None, default unset
            HTTP timeout for opening the transaction only. Unset inherits the
            connection setting; None disables the HTTP timeout.

        Returns
        -------
        TransactionService
            The newly opened transaction. Use its context manager to finish it;
            otherwise commit or roll it back explicitly. ``**txn`` forwards
            the transaction id and its database to content operations.

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        MarkLogicError
            If MarkLogic rejects opening the transaction.
        """
        return open_transaction(
            ApiClient(self._http),
            name=name,
            time_limit=time_limit,
            database=database,
            timeout=timeout,
        )

    def connect(self) -> None:
        """Open the primary local HTTP session.

        This allocates transport resources; it does not probe connectivity or
        authenticate with the server. Auxiliary sessions open on their first
        request. Prefer the client context manager for automatic cleanup.
        """
        self._http.connect()

    def disconnect(self) -> None:
        """Close the primary and auxiliary sessions owned by this client.

        Shared HTTP clients are closed once. Cached API/service wrappers are
        retained; a cached synchronous version value is not refreshed by closing
        or reopening the transport.
        """
        for http in {
            self._http,
            self._manage_http,
            self._admin_http,
            self._health_http,
        }:
            http.disconnect()

    def is_connected(self) -> bool:
        """Return a connection status.

        Returns
        -------
        bool
            True if the primary local HTTP session is open; otherwise False.
            This does not probe the server or describe auxiliary session state.
            Use healthcheck() to probe the server.
        """
        return self._http.is_connected()

    def wait_for_restart(
        self,
        response: Response | None = None,
        *,
        timeout: float = 30.0,
        poll_interval: float = 0.25,
        retry: Retry | None = None,
    ) -> None:
        """Wait for MarkLogic readiness after a restart-signaling response.

        Parameters
        ----------
        response : Response | None
            Response from an operation that may have initiated a restart.
        timeout : float
            Maximum number of seconds to wait for readiness.
        poll_interval : float
            Delay between readiness probes.
        retry : Retry | None
            Retry strategy for readiness probes.

        Raises
        ------
        TimeoutError
            If MarkLogic does not report readiness before ``timeout`` expires.
        MarkLogicError
            If a readiness probe answers a non-retryable error MarkLogic
            described, chained from an MLClientError naming the host.
        httpx.HTTPStatusError
            If a readiness probe answers a non-retryable error status without a
            MarkLogic error body, chained the same way.
        """
        waiter = self._get_restart_waiter()
        waiter.wait_for_restart_completion(
            response,
            timeout=timeout,
            poll_interval=poll_interval,
            retry=retry or _RESTART_RETRY_STRATEGY,
        )

    def _get_host_health(self, host: str) -> bool:
        """Probe one host from whichever cluster host receives this eval.

        Parameters
        ----------
        host : str
            Configured MarkLogic host name to probe.

        Returns
        -------
        bool
            Whether its HealthCheck server answers 200 within five seconds.

        Raises
        ------
        MarkLogicError
            If MarkLogic cannot evaluate the probe query.
        RequestError
            If the eval request fails at the HTTP transport level.
        """
        return cast(
            "bool",
            self.eval.xquery(
                _CLUSTER_HEALTH_XQUERY,
                variables={
                    "host": host,
                    "port": MARKLOGIC_HEALTHCHECK_PORT,
                    "timeout": int(cast("float", DEFAULT_HEALTH_TIMEOUT.read)),
                },
            ),
        )

    def _get_cluster_status(self) -> Response:
        """Fetch the cluster verdict through the configured Manage connection.

        Returns
        -------
        Response
            Raw Management API health check response, with status unchecked.

        Raises
        ------
        httpx.RequestError
            If the request fails at the transport level.
        """
        return self._manage_http.get(
            "/manage/v2",
            params={"view": "healthcheck", "format": "json"},
        )

    def _get_restart_waiter(self) -> _RestartWaiter:
        return _RestartWaiter(self._http.config)

    def _secondary_http(self, config: HTTPConfig) -> HttpClient:
        """Reuse the primary session when its complete configuration matches."""
        if self._http.config.can_share_session(config):
            return self._http
        return HttpClient(config=config, session_owner=self._http)


class AsyncMLClient:
    """Async entry point for MarkLogic interaction.

    Provides layered access (all methods are async):

    - ``ml.http.get("/endpoint")`` -- raw HTTP
    - ``ml.rest.eval.post(xquery="...")`` -- mid-level REST API (``/v1/*``)
    - ``ml.manage.databases.get_list()`` -- mid-level Management API
    - ``ml.admin.get_timestamp()`` -- mid-level Admin API (``/admin/v1/*``)
    - ``ml.healthcheck()`` -- HEAD ``/`` on the HealthCheck server (port 7997)
    - ``ml.cluster_healthcheck()`` -- health of every host in the cluster
    - ``ml.rest.call(SomeApiCall())`` -- advanced: custom Call objects
    - ``ml.parser.parse(resp)`` -- manual parsing of raw responses
    - ``ml.documents.read("/doc.json")`` -- higher-level, parsed results
    - ``ml.search.documents(query)`` -- higher-level, parsed search results;
      ``ml.search(database=...)`` narrows its scope
    - ``ml.eval.xquery("1+1")`` -- higher-level, parsed results
    - ``ml.invoke.module("/ext/report.xqy")`` -- invoke an installed module
    - ``ml.resources.get("report", {"year": 2026})`` -- call a REST extension
    - ``await ml.version()`` -- complete MarkLogic version with four numeric parts
    - ``ml.transaction(database=...)`` -- open a scoped transaction (context manager)
    """

    def __init__(
        self,
        protocol: str | UnsetType = UNSET,
        host: str = "localhost",
        port: int | UnsetType = UNSET,
        auth: AuthParam | UnsetType = UNSET,
        username: str = "admin",
        password: str = "admin",
        ssl: SSLConfig | None = None,
        cloud: CloudConfig | None = None,
        retry: Retry | int | None = None,
        limits: Limits | int | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
        *,
        config: HTTPConfig | None = None,
        manage_config: HTTPConfig | None = None,
        admin_config: HTTPConfig | None = None,
        health_config: HTTPConfig | None = None,
    ) -> None:
        """Initialize AsyncMLClient instance.

        The connection parameters describe the primary connection. The Manage
        (8002), Admin (8001) and HealthCheck (7997) connections are derived from it
        by default; pass ``manage_config`` / ``admin_config`` / ``health_config``
        only to point them at a different host, credentials or port. The derived
        HealthCheck connection targets port 7997 with no authentication.

        Parameters
        ----------
        protocol : str, default "http"
            A protocol used for HTTP requests (http / https)
        host : str, default "localhost"
            A host name
        port : int, default 8000
            An App Service port
        auth : str | httpx.Auth | AuthConfig | None, default "digest"
            An authentication method: a string shortcut ("basic", "digest",
            "digestbasic", "certificate", "kerberos"), an AuthConfig, a custom
            httpx.Auth, or None
        username : str, default "admin"
            A username
        password : str, default "admin"
            A password
        ssl : SSLConfig | None, default None
            SSL/TLS configuration; a client certificate forces HTTPS and
            defaults the auth method to "certificate"
        cloud : CloudConfig | None, default None
            MarkLogic Cloud configuration; forces HTTPS on port 443 and handles
            authentication via the API key
        retry : Retry | int | None, default DEFAULT_RETRY_STRATEGY
            A retry strategy; an int changes only the default policy's retry count
        limits : httpx.Limits | int | None, default None
            Connection-pool limits; None defers to httpx's own default; an int
            is shorthand for httpx.Limits(max_connections=n)
        timeout : httpx.Timeout | float | None, default unset
            The request timeout. Unset uses DEFAULT_TIMEOUT (connect=5, read=60,
            write=60, pool=5 seconds). None disables every HTTP timeout. A number
            sets all four components to that many seconds. An httpx.Timeout fully
            overrides them without merging. The derived HealthCheck connection
            always uses DEFAULT_HEALTH_TIMEOUT, independent of this value
        config : HTTPConfig | None, default None
            An already-resolved primary configuration; when given, the
            connection parameters above are ignored
        manage_config : HTTPConfig | None, default None
            An already-resolved Manage configuration; when given, it is used
            instead of deriving the Manage connection from the primary
        admin_config : HTTPConfig | None, default None
            An already-resolved Admin configuration; when given, it is used
            instead of deriving the Admin connection from the primary
        health_config : HTTPConfig | None, default None
            An already-resolved HealthCheck configuration; when given, it is used
            instead of deriving the HealthCheck connection (port 7997, no auth,
            no retries, DEFAULT_HEALTH_TIMEOUT) from the primary. Retry and timeout are
            resolved independently: an unspecified retry defaults to no retries
            and an unspecified timeout to DEFAULT_HEALTH_TIMEOUT, while an explicitly
            supplied retry strategy or timeout (including None to disable it) is
            preserved
        """
        self._http = AsyncHttpClient(
            protocol=protocol,
            host=host,
            port=port,
            auth=auth,
            username=username,
            password=password,
            ssl=ssl,
            cloud=cloud,
            retry=retry,
            limits=limits,
            timeout=timeout,
            config=config,
        )
        self._manage_http = self._secondary_http(
            manage_config or self._http.config.clone(port=MARKLOGIC_MANAGE_PORT),
        )
        self._admin_http = self._secondary_http(
            admin_config or self._http.config.clone(port=MARKLOGIC_ADMIN_PORT),
        )
        self._health_http = self._secondary_http(
            health_config.with_health_defaults()
            if health_config
            else self._http.config.clone(
                port=MARKLOGIC_HEALTHCHECK_PORT,
                auth=None,
                retry=NO_RETRY_STRATEGY,
                timeout=DEFAULT_HEALTH_TIMEOUT,
            ),
        )

    def _secondary_http(self, config: HTTPConfig) -> AsyncHttpClient:
        """Reuse the primary session when its complete configuration matches."""
        if self._http.config.can_share_session(config):
            return self._http
        return AsyncHttpClient(config=config, session_owner=self._http)

    async def __aenter__(self) -> Self:
        """Connect and return self for use as an async context manager."""
        await self.connect()
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Disconnect on context manager exit."""
        await self.disconnect()

    @property
    def http(self) -> AsyncHttpClient:
        """Raw HTTP access through the primary connection.

        Uses the main connection settings and returns raw httpx responses.
        Accessing this property sends no request; request methods open the
        session on demand. The client context manager owns its lifetime.
        Access this property normally; asynchronous methods run when awaited.

        Returns
        -------
        AsyncHttpClient
            The connection-bound API or service object.
        """
        return self._http

    @cached_property
    def rest(self) -> AsyncRestApi:
        """Client REST API on the primary connection (``/v1/*``).

        Requires a REST-enabled App Server. The wrapper is created once per
        client on first access; accessing it sends no request. Endpoint
        methods execute fresh requests and return raw httpx responses.
        Access this property normally; asynchronous methods run when awaited.

        Returns
        -------
        AsyncRestApi
            The connection-bound API or service object.
        """
        return AsyncRestApi(AsyncApiClient(self._http))

    @cached_property
    def manage(self) -> AsyncManageApi:
        """Management API on the configured Manage connection.

        Uses ``manage_config`` when supplied, otherwise the derived Manage
        connection (port 8002 by default). The wrapper is cached per client;
        its session opens on the first request, not when this property is read.
        Access this property normally; asynchronous methods run when awaited.

        Returns
        -------
        AsyncManageApi
            The connection-bound API or service object.
        """
        return AsyncManageApi(AsyncApiClient(self._manage_http))

    @cached_property
    def admin(self) -> AsyncAdminApi:
        """Administration API on the configured Admin connection.

        Uses ``admin_config`` when supplied, otherwise the derived Admin
        connection (port 8001 by default). The wrapper is cached per client;
        its session opens on the first request, not when this property is read.
        Access this property normally; asynchronous methods run when awaited.

        Returns
        -------
        AsyncAdminApi
            The connection-bound API or service object.
        """
        return AsyncAdminApi(AsyncApiClient(self._admin_http))

    async def healthcheck(
        self,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> bool:
        """Report whether the HealthCheck app server (port 7997 by default) is healthy.

        Sends a HEAD request to ``/`` on the HealthCheck connection.

        Parameters
        ----------
        timeout : httpx.Timeout | float | None, default unset
            A per-request timeout for this probe. Unset uses the HealthCheck
            connection's timeout (five seconds per component by default). None
            disables every HTTP timeout; a number sets all four components to
            that many seconds; an httpx.Timeout overrides them.

        Returns
        -------
        bool
            True when the server answered 2xx, False when it answered 5xx

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        httpx.HTTPStatusError
            If the server answered with a 4xx status, which signals a
            misdirected request (the HealthCheck server takes no auth) rather
            than an unhealthy server
        """
        return _healthy_or_raise(await self._health_http.head("/", timeout=timeout))

    async def cluster_healthcheck(self) -> ClusterHealth:
        """Report whether every host of the cluster is healthy.

        Discovers host names through eval, then evaluates a separate query per
        host to send GET / to its HealthCheck server (port 7997) from inside the
        cluster. Each query uses localhost when probing the host it runs on.
        A host that does not answer 200 within five seconds is unhealthy.
        It needs the eval and HTTP privileges. Host probes run concurrently;
        all finish before their results are merged or a probe error is raised.

        When the eval fails with a MarkLogic error (e.g. a missing privilege)
        and the server is MarkLogic 11 or later, the Management API health
        check (``/manage/v2?view=healthcheck``, manage privilege) is read
        instead. It reports the cluster as seen from a single host, so the
        result carries no per-host breakdown. If version discovery fails, the
        original cluster eval error is preserved; transport failures propagate.

        Returns
        -------
        ClusterHealth
            The cluster verdict; ``hosts`` is None when it comes from the
            Management API

        Raises
        ------
        MarkLogicError
            If the eval fails and the server is older than MarkLogic 11,
            or its version cannot be determined, or the Management API
            health check answers with an error MarkLogic described
        httpx.HTTPStatusError
            If the Management API health check answers with an error status
            without a MarkLogic error body
        RequestError
            If a request fails at the HTTP transport level
        ValueError
            If host discovery returns no hosts
        """
        try:
            host_names = cast(
                "list[str]",
                await self.eval.xquery(_CLUSTER_HOSTS_XQUERY),
            )
            if not host_names:
                msg = "Cluster host discovery returned no hosts."
                raise ValueError(msg)
            results = await asyncio.gather(
                *(self._get_host_health(host) for host in host_names),
                return_exceptions=True,
            )
            for result in results:
                if isinstance(result, BaseException):
                    raise result
            hosts = dict(zip(host_names, cast("list[bool]", results)))
        except MarkLogicError as eval_error:
            try:
                major_version = (await self.version()).parts[0]
            except (MarkLogicError, ValueError):
                raise eval_error from None
            if major_version < _CLUSTER_STATUS_MIN_MAJOR_VERSION:
                raise
            return _cluster_health_from_status(await self._get_cluster_status())
        return ClusterHealth(healthy=all(hosts.values()), hosts=hosts)

    @property
    def parser(self) -> type[MLResponseParser]:
        """Parse raw MarkLogic HTTP responses explicitly.

        Returns the parser class, not a parser instance. Call
        ``ml.parser.parse(response)`` for a response from the raw API.
        Parsing is local and performs no network requests.

        Returns
        -------
        type[MLResponseParser]
            The parser class.
        """
        return MLResponseParser

    @cached_property
    def documents(self) -> AsyncDocumentsService:
        """Read, write and delete documents as Python models.

        Uses the primary REST connection and returns parsed documents or
        metadata. The service is created once per client without network I/O.
        Each operation executes its own requests; document results are not cached.
        Access this property normally; asynchronous methods run when awaited.

        Returns
        -------
        AsyncDocumentsService
            The connection-bound API or service object.
        """
        return AsyncDocumentsService(self.rest)

    @cached_property
    def search(self) -> AsyncSearchService:
        """Search documents, URIs and lexicon values through the REST Search API.

        Uses the primary REST connection and sends structured, CTS or string
        queries to /v1/search and /v1/values as JSON, without evaluating XQuery.
        The service is created once per client without network I/O; every
        search sends its own request and results are not cached. Call it, as
        in ``ml.search(database="catalog")``, for a service with a narrower
        SearchScope.

        Returns
        -------
        AsyncSearchService
            The connection-bound API or service object.
        """
        return AsyncSearchService(self.rest)

    @cached_property
    def eval(self) -> AsyncEvalService:
        """Evaluate XQuery or JavaScript and parse the returned values.

        Uses the primary REST connection. The service is cached per client,
        not the query results: every evaluation sends a new request.
        Accessing this property alone performs no network I/O.
        Access this property normally; asynchronous methods run when awaited.

        Returns
        -------
        AsyncEvalService
            The connection-bound API or service object.
        """
        return AsyncEvalService(self.rest)

    @cached_property
    def invoke(self) -> AsyncInvokeService:
        """Invoke XQuery or JavaScript modules installed in MarkLogic.

        Uses the primary REST connection, whose App Server resolves module
        paths. The service is cached per client, not the results: every
        invocation sends a new request. Accessing this property alone performs
        no network I/O. Call it, as in ``ml.invoke(database="catalog")``, for a
        service with a narrower ServiceScope. Access this property normally;
        asynchronous methods run when awaited.

        Returns
        -------
        AsyncInvokeService
            The connection-bound API or service object.
        """
        return AsyncInvokeService(self.rest)

    @cached_property
    def resources(self) -> AsyncResourcesService:
        """Call resource service extensions (REST extensions) and parse their results.

        Uses the primary REST connection, whose REST API instance has the
        extensions installed. The service is cached per client, not the
        results: every call sends a new request. Accessing this property alone
        performs no network I/O. Call it, as in
        ``ml.resources(database="catalog")``, for a service with a narrower
        ServiceScope. Access this property normally;
        asynchronous methods run when awaited.

        Returns
        -------
        AsyncResourcesService
            The connection-bound API or service object.
        """
        return AsyncResourcesService(self.rest)

    async def version(self) -> MarkLogicVersion:
        """Complete MarkLogic version with four unpackable numeric parts.

        Each ``await ml.version()`` performs a new lookup; no version value
        is cached by the asynchronous client.

        Resolved from ``xdmp:version()``. When the connecting user lacks the
        eval privilege the query fails; the Manage and Admin server-config
        endpoints are then tried in turn. If every source fails the eval error
        is re-raised. A connection error propagates from the eval attempt --
        auxiliary servers are not queried for eval transport failures.
        Unavailable or malformed fallback responses are skipped.

        Returns
        -------
        MarkLogicVersion
            The full server version. ``parts`` always contains four components,
            with None for missing components; ``str()`` preserves the full version.

        Raises
        ------
        MarkLogicError
            If MarkLogic returns an error and no fallback source succeeds
        RequestError
            If the eval request fails at the HTTP transport level
        ValueError
            If the eval result is not a recognizable version string
        """
        try:
            return MarkLogicVersion(
                cast("str", await self.eval.xquery("xdmp:version()")),
            )
        except MarkLogicError:
            version = await self._version_from_secondaries()
            if version is not None:
                return version
            raise

    async def _version_from_secondaries(self) -> MarkLogicVersion | None:
        """Read the version from the Manage then the Admin server.

        Returns
        -------
        MarkLogicVersion | None
            The first usable version, or None when both endpoints fail.
            HTTP errors, transport failures and malformed responses are skipped.
        """
        with suppress(RequestError, ValueError, KeyError, TypeError):
            manage = await self._manage_http.get(
                "/manage/v2/properties",
                headers={"Accept": "application/json"},
            )
            if manage.is_success:
                return MarkLogicVersion(manage.json()["version"])
        with suppress(RequestError, ValueError, etree.XMLSyntaxError):
            admin = await self.admin.get_server_config()
            if admin.is_success:
                return MarkLogicVersion(cast("str", _admin_config_version(admin.text)))
        return None

    async def transaction(
        self,
        *,
        name: str | None = None,
        time_limit: int | None = None,
        database: str | None = None,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> AsyncTransactionService:
        """Open a multi-statement transaction and return a service scoped to it.

        Use as an async context manager to commit on a clean exit and roll back
        on error:

        >>> async with await ml.transaction(database="my-db") as txn:  # doctest: +SKIP
        ...     await ml.eval.xquery("...", **txn)

        ``timeout`` bounds only the HTTP request that opens the transaction:
        unset uses the client's configured timeout, None disables every HTTP
        timeout, a number sets all four components to that many seconds, and an
        httpx.Timeout overrides them. It is unrelated to ``time_limit``, the
        server-side lifetime of the transaction. Subsequent operations
        (status/commit/rollback and content ops run with ``**txn``) accept their
        own ``timeout``.

        Parameters
        ----------
        name : str | None, default None
            Optional server-side label; it is not the transaction identifier.
        time_limit : int | None, default None
            Server-side transaction lifetime in seconds. None uses the server
            default; this is independent of the HTTP timeout.
        database : str | None, default None
            Content database name or id. None uses the REST server's database.
        timeout : httpx.Timeout | float | None, default unset
            HTTP timeout for opening the transaction only. Unset inherits the
            connection setting; None disables the HTTP timeout.

        Returns
        -------
        AsyncTransactionService
            The newly opened transaction. Use its context manager to finish it;
            otherwise commit or roll it back explicitly. ``**txn`` forwards
            the transaction id and its database to content operations.

        Raises
        ------
        httpx.TimeoutException
            If an HTTP connect, read, write or pool timeout expires on the last
            attempt the retry policy allows. The default policy does not retry
            read timeouts.
        MarkLogicError
            If MarkLogic rejects opening the transaction.
        """
        return await async_open_transaction(
            AsyncApiClient(self._http),
            name=name,
            time_limit=time_limit,
            database=database,
            timeout=timeout,
        )

    async def connect(self) -> None:
        """Open the primary local HTTP session.

        This allocates transport resources; it does not probe connectivity or
        authenticate with the server. Auxiliary sessions open on their first
        request. Prefer the client context manager for automatic cleanup.
        """
        await self._http.connect()

    async def disconnect(self) -> None:
        """Close the primary and auxiliary sessions owned by this client.

        Shared HTTP clients are closed once. Cached API/service wrappers are
        retained. Subsequent operations may open sessions again; use an async
        context manager to give their lifetime an explicit scope.
        """
        for http in {
            self._http,
            self._manage_http,
            self._admin_http,
            self._health_http,
        }:
            await http.disconnect()

    def is_connected(self) -> bool:
        """Return a connection status.

        Returns
        -------
        bool
            True if the primary local HTTP session is open; otherwise False.
            This does not probe the server or describe auxiliary session state.
            Use healthcheck() to probe the server.
        """
        return self._http.is_connected()

    async def wait_for_restart(
        self,
        response: Response | None = None,
        *,
        timeout: float = 30.0,
        poll_interval: float = 0.25,
        retry: Retry | None = None,
    ) -> None:
        """Wait for MarkLogic readiness after a restart-signaling response.

        Parameters
        ----------
        response : Response | None
            Response from an operation that may have initiated a restart.
        timeout : float
            Maximum number of seconds to wait for readiness.
        poll_interval : float
            Delay between readiness probes.
        retry : Retry | None
            Retry strategy for readiness probes.

        Raises
        ------
        TimeoutError
            If MarkLogic does not report readiness before ``timeout`` expires.
        MarkLogicError
            If a readiness probe answers a non-retryable error MarkLogic
            described, chained from an MLClientError naming the host.
        httpx.HTTPStatusError
            If a readiness probe answers a non-retryable error status without a
            MarkLogic error body, chained the same way.
        """
        waiter = self._get_restart_waiter()
        await waiter.async_wait_for_restart_completion(
            response,
            timeout=timeout,
            poll_interval=poll_interval,
            retry=retry or _RESTART_RETRY_STRATEGY,
        )

    async def _get_host_health(self, host: str) -> bool:
        """Probe one host from whichever cluster host receives this eval.

        Parameters
        ----------
        host : str
            Configured MarkLogic host name to probe.

        Returns
        -------
        bool
            Whether its HealthCheck server answers 200 within five seconds.

        Raises
        ------
        MarkLogicError
            If MarkLogic cannot evaluate the probe query.
        RequestError
            If the eval request fails at the HTTP transport level.
        """
        return cast(
            "bool",
            await self.eval.xquery(
                _CLUSTER_HEALTH_XQUERY,
                variables={
                    "host": host,
                    "port": MARKLOGIC_HEALTHCHECK_PORT,
                    "timeout": int(cast("float", DEFAULT_HEALTH_TIMEOUT.read)),
                },
            ),
        )

    async def _get_cluster_status(self) -> Response:
        """Fetch the cluster verdict through the configured Manage connection.

        Returns
        -------
        Response
            Raw Management API health check response, with status unchecked.

        Raises
        ------
        httpx.RequestError
            If the request fails at the transport level.
        """
        return await self._manage_http.get(
            "/manage/v2",
            params={"view": "healthcheck", "format": "json"},
        )

    def _get_restart_waiter(self) -> _RestartWaiter:
        return _RestartWaiter(self._http.config)


def _admin_config_version(server_config: str) -> str | None:
    """Extract the host version from an Admin server-config XML document.

    Parameters
    ----------
    server_config : str
        XML returned by the Admin server-config endpoint

    Returns
    -------
    str | None
        Version text, or None if the host version element is absent or empty

    Raises
    ------
    etree.XMLSyntaxError
        If the response is not well-formed XML
    """
    return parse_xml(server_config).findtext("{*}version")


def _cluster_health_from_status(response: Response) -> ClusterHealth:
    """Turn a Management API health check response into a cluster verdict.

    The cluster is healthy when it is not starting, restarting or shutting
    down, has a quorum, and reports every server, background process and
    database healthy. Database entries carry ``healthy`` as a string.

    Raises
    ------
    MarkLogicError
        If the health check answers with an error MarkLogic described
    httpx.HTTPStatusError
        If the health check answers with an error status without a MarkLogic
        error body
    """
    MLResponseParser.raise_for_status(response)
    status = response.json()
    components = (
        status["serverHealthStatus"]
        + status["backgroundHealthStatus"]
        + status["databaseHealthStatus"]
    )
    healthy = (
        status["quorumExists"]
        and not status["serverInitializing"]
        and not status["serverRestarting"]
        and not status["serverShutdown"]
        and all(component["healthy"] in (True, "true") for component in components)
    )
    return ClusterHealth(healthy=healthy, hosts=None)


def _healthy_or_raise(response: Response) -> bool:
    """Turn a HealthCheck response into a healthy/unhealthy verdict.

    The HealthCheck server is unauthenticated and answers 200 when healthy; a
    5xx means it is up but not ready. A 4xx is never an unhealthy verdict but a
    misdirected request, so it is raised rather than silently read as False.
    """
    if response.is_client_error:
        response.raise_for_status()
    return response.is_success
