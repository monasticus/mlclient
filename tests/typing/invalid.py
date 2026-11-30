"""Each marked consumer error must continue to be rejected by mypy."""

from mlclient import AsyncMLClient, MLClient, MLClientManager
from mlclient.services import AsyncResourcesService, CtsService, ResourcesService


def rejected(client: MLClient, manager: MLClientManager) -> None:
    MLClient(retry="twice")  # error: arg-type
    manager.get_config("content", rety=2)  # error: call-arg
    CtsService(client.rest).uris(database=1)  # error: call-overload
    CtsService(client.rest).uris(output_type=int)  # error: arg-type


def rejected_resource_transports(client: MLClient, async_client: AsyncMLClient) -> None:
    ResourcesService(async_client.rest)  # error: arg-type
    AsyncResourcesService(client.rest)  # error: arg-type
