"""A domain service for the catalog REST resource extension."""

from __future__ import annotations

# --8<-- [start:sync]
from functools import cached_property

import httpx

from mlclient import AsyncMLClient, MLClient
from mlclient.http import UNSET, UnsetType
from mlclient.models import ParsedValue
from mlclient.services import AsyncResourcesService, ResourcesService


class CatalogService(ResourcesService):
    """Map catalog operations to the extension's HTTP contract."""

    def create(
        self,
        sku: str,
        name: str,
        stock: int,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> ParsedValue:
        return self.post(
            "catalog",
            body={"name": name, "stock": stock},
            params={"sku": sku},
            timeout=timeout,
        )

    def update(
        self,
        sku: str,
        name: str,
        stock: int,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> ParsedValue:
        return self.put(
            "catalog",
            body={"name": name, "stock": stock},
            params={"sku": sku},
            timeout=timeout,
        )

    def read(
        self,
        sku: str,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> ParsedValue:
        return self.get("catalog", params={"sku": sku}, timeout=timeout)


class AppClient(MLClient):
    @cached_property
    def catalog(self) -> CatalogService:
        return CatalogService(self.rest)


# --8<-- [end:sync]


# --8<-- [start:async]
class AsyncCatalogService(AsyncResourcesService):
    """Map catalog operations to the extension's HTTP contract."""

    async def create(
        self,
        sku: str,
        name: str,
        stock: int,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> ParsedValue:
        return await self.post(
            "catalog",
            body={"name": name, "stock": stock},
            params={"sku": sku},
            timeout=timeout,
        )

    async def update(
        self,
        sku: str,
        name: str,
        stock: int,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> ParsedValue:
        return await self.put(
            "catalog",
            body={"name": name, "stock": stock},
            params={"sku": sku},
            timeout=timeout,
        )

    async def read(
        self,
        sku: str,
        *,
        timeout: httpx.Timeout | float | UnsetType | None = UNSET,
    ) -> ParsedValue:
        return await self.get("catalog", params={"sku": sku}, timeout=timeout)


class AsyncAppClient(AsyncMLClient):
    @cached_property
    def catalog(self) -> AsyncCatalogService:
        return AsyncCatalogService(self.rest)


# --8<-- [end:async]
