"""A scoped application service wrapping an installed resource extension."""

from __future__ import annotations

from functools import cached_property

from mlclient import MLClient
from mlclient.http import UNSET, UnsetType
from mlclient.services import ResourcesService


class CatalogService:
    """Application contract: catalog returns an object with integer stock."""

    def __init__(self, resources: ResourcesService):
        self.resources = resources

    def __call__(
        self,
        *,
        database: str | UnsetType | None = UNSET,
        txid: str | UnsetType | None = UNSET,
    ) -> CatalogService:
        return CatalogService(self.resources(database=database, txid=txid))

    def stock(self, sku: str) -> int:
        result = self.resources.get("catalog", {"sku": sku})
        if not isinstance(result, dict):
            raise TypeError("The catalog extension must return a JSON object")
        return int(result["stock"])


class AppClient(MLClient):
    @cached_property
    def catalog(self) -> CatalogService:
        return CatalogService(self.resources)
