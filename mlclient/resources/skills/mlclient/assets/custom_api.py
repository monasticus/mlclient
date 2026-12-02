"""The same catalog service exposed through a standalone HTTP endpoint."""

# --8<-- [start:calls]
from __future__ import annotations

import json
from functools import cached_property

import httpx

from mlclient import AsyncMLClient, MLClient
from mlclient.api import AsyncRestApi, RestApi
from mlclient.calls import ApiCall
from mlclient.clients import ApiClient, AsyncApiClient
from mlclient.http import UNSET, UnsetType
from mlclient.models import ParsedValue
from mlclient.responses import MLResponseParser


class _CatalogCall(ApiCall):
    """The path shared by the catalog's independent HTTP operations."""

    @property
    def endpoint(self) -> str:
        return "/app/catalog"


class CatalogGetCall(_CatalogCall):
    """A prepared GET request to the standalone catalog endpoint."""

    def __init__(self, sku: str) -> None:
        super().__init__(params={"sku": sku}, accept="application/json")


class CatalogPostCall(_CatalogCall):
    """A POST request with an already serialized JSON body."""

    def __init__(self, sku: str, body: str) -> None:
        super().__init__(
            method="POST",
            params={"sku": sku},
            body=body,
            accept="application/json",
            content_type="application/json",
        )


class CatalogPutCall(_CatalogCall):
    """A PUT request with the same wire parameters and body contract."""

    def __init__(self, sku: str, body: str) -> None:
        super().__init__(
            method="PUT",
            params={"sku": sku},
            body=body,
            accept="application/json",
            content_type="application/json",
        )


# --8<-- [end:calls]


# --8<-- [start:sync]
class CatalogApi:
    """Send prepared requests and return raw HTTP responses."""

    def __init__(self, api: ApiClient) -> None:
        self._api = api

    def get(
        self,
        sku: str,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> httpx.Response:
        """Return the raw response for one catalog product."""
        return self._api.call(CatalogGetCall(sku), timeout=timeout)

    def post(
        self,
        sku: str,
        body: str,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> httpx.Response:
        """Return the raw response after creating a product from JSON."""
        return self._api.call(CatalogPostCall(sku, body), timeout=timeout)

    def put(
        self,
        sku: str,
        body: str,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> httpx.Response:
        """Return the raw response after replacing a product from JSON."""
        return self._api.call(CatalogPutCall(sku, body), timeout=timeout)


class AppRestApi(RestApi):
    """The existing API groups plus the application's catalog endpoint."""

    @cached_property
    def catalog(self) -> CatalogApi:
        """Access the catalog using the existing client transport."""
        return CatalogApi(self._api)


class CatalogService:
    """Expose the same domain operations as the resource-extension service."""

    def __init__(self, rest: AppRestApi) -> None:
        self._rest = rest

    def create(
        self,
        sku: str,
        name: str,
        stock: int,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> ParsedValue:
        """Create a product and return its parsed response."""
        body = json.dumps({"name": name, "stock": stock})
        response = self._rest.catalog.post(sku, body, timeout=timeout)
        return MLResponseParser.parse(response)

    def update(
        self,
        sku: str,
        name: str,
        stock: int,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> ParsedValue:
        """Update an existing product and return its parsed response."""
        body = json.dumps({"name": name, "stock": stock})
        response = self._rest.catalog.put(sku, body, timeout=timeout)
        return MLResponseParser.parse(response)

    def read(
        self,
        sku: str,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> ParsedValue:
        """Read one product and return its parsed response."""
        response = self._rest.catalog.get(sku, timeout=timeout)
        return MLResponseParser.parse(response)


class AppClient(MLClient):
    """Expose the application catalog with the parent client lifecycle."""

    @cached_property
    def rest(self) -> AppRestApi:
        """Access the extended API using the existing HTTP session."""
        return AppRestApi(ApiClient(self.http))

    @cached_property
    def catalog(self) -> CatalogService:
        """Access the catalog using the existing client transport."""
        return CatalogService(self.rest)


# --8<-- [end:sync]


# --8<-- [start:async]
class AsyncCatalogApi:
    """Send prepared requests and return raw HTTP responses."""

    def __init__(self, api: AsyncApiClient) -> None:
        self._api = api

    async def get(
        self,
        sku: str,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> httpx.Response:
        """Return the raw response for one catalog product."""
        return await self._api.call(CatalogGetCall(sku), timeout=timeout)

    async def post(
        self,
        sku: str,
        body: str,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> httpx.Response:
        """Return the raw response after creating a product from JSON."""
        return await self._api.call(CatalogPostCall(sku, body), timeout=timeout)

    async def put(
        self,
        sku: str,
        body: str,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> httpx.Response:
        """Return the raw response after replacing a product from JSON."""
        return await self._api.call(CatalogPutCall(sku, body), timeout=timeout)


class AsyncAppRestApi(AsyncRestApi):
    """The existing API groups plus the application's catalog endpoint."""

    @cached_property
    def catalog(self) -> AsyncCatalogApi:
        """Access the catalog using the existing client transport."""
        return AsyncCatalogApi(self._api)


class AsyncCatalogService:
    """Expose the same domain operations as the resource-extension service."""

    def __init__(self, rest: AsyncAppRestApi) -> None:
        self._rest = rest

    async def create(
        self,
        sku: str,
        name: str,
        stock: int,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> ParsedValue:
        """Create a product and return its parsed response."""
        body = json.dumps({"name": name, "stock": stock})
        response = await self._rest.catalog.post(sku, body, timeout=timeout)
        return MLResponseParser.parse(response)

    async def update(
        self,
        sku: str,
        name: str,
        stock: int,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> ParsedValue:
        """Update an existing product and return its parsed response."""
        body = json.dumps({"name": name, "stock": stock})
        response = await self._rest.catalog.put(sku, body, timeout=timeout)
        return MLResponseParser.parse(response)

    async def read(
        self,
        sku: str,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> ParsedValue:
        """Read one product and return its parsed response."""
        response = await self._rest.catalog.get(sku, timeout=timeout)
        return MLResponseParser.parse(response)


class AsyncAppClient(AsyncMLClient):
    """Expose the application catalog with the parent client lifecycle."""

    @cached_property
    def rest(self) -> AsyncAppRestApi:
        """Access the extended API using the existing HTTP session."""
        return AsyncAppRestApi(AsyncApiClient(self.http))

    @cached_property
    def catalog(self) -> AsyncCatalogService:
        """Access the catalog using the existing client transport."""
        return AsyncCatalogService(self.rest)


# --8<-- [end:async]
