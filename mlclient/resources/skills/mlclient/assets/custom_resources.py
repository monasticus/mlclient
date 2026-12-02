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
        """Create a product and return its parsed response."""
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
        """Update an existing product and return its parsed response."""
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
        """Read one product and return its parsed response."""
        return self.get("catalog", params={"sku": sku}, timeout=timeout)


class AppClient(MLClient):
    """Expose the application catalog with the parent client lifecycle."""

    @cached_property
    def catalog(self) -> CatalogService:
        """Access the catalog using the existing client transport."""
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
        """Create a product and return its parsed response."""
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
        """Update an existing product and return its parsed response."""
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
        """Read one product and return its parsed response."""
        return await self.get("catalog", params={"sku": sku}, timeout=timeout)


class AsyncAppClient(AsyncMLClient):
    """Expose the application catalog with the parent client lifecycle."""

    @cached_property
    def catalog(self) -> AsyncCatalogService:
        """Access the catalog using the existing client transport."""
        return AsyncCatalogService(self.rest)


# --8<-- [end:async]
