"""A scoped application service for an installed resource extension."""

from __future__ import annotations

from functools import cached_property

from mlclient import MLClient
from mlclient.services import ResourcesService


class CatalogService(ResourcesService):
    """Application contract: catalog returns an object with integer stock."""

    def stock(self, sku: str) -> int:
        result = self.get("catalog", {"sku": sku})
        if not isinstance(result, dict):
            raise TypeError("The catalog extension must return a JSON object")
        return int(result["stock"])


class AppClient(MLClient):
    @cached_property
    def catalog(self) -> CatalogService:
        return CatalogService(self.rest)
