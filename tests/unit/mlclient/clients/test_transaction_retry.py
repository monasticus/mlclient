import httpx
import pytest
import pytest_asyncio
import respx
from httpx_retries import Retry

from mlclient import AsyncMLClient, MLClient
from tests.utils.ml_mockers import MLRespXMocker

DOCUMENTS_URL = "http://localhost:8000/v1/documents"
METHODS = ["GET", "PUT", "DELETE"]


@pytest.fixture(autouse=True)
def _no_backoff(mocker):
    mocker.patch.object(Retry, "sleep")
    mocker.patch.object(Retry, "asleep")


@pytest.fixture
def ml():
    with MLClient() as client:
        yield client


@pytest_asyncio.fixture
async def async_ml():
    async with AsyncMLClient() as client:
        yield client


@pytest.mark.parametrize("method", METHODS)
@respx.mock
def test_request_in_a_transaction_is_sent_once(ml, method):
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url(DOCUMENTS_URL)
    mocker.with_method(method)
    mocker.with_request_param("txid", "t1")
    mocker.with_response_code(503)
    mocker.with_empty_response_body()
    route = mocker.mock_response()
    route.mock(side_effect=[httpx.Response(503), httpx.Response(200)])

    response = ml.http.request(method, "/v1/documents", params={"txid": "t1"})

    assert response.status_code == httpx.codes.SERVICE_UNAVAILABLE
    assert route.call_count == 1


@pytest.mark.parametrize("method", METHODS)
@respx.mock
def test_request_outside_a_transaction_is_retried(ml, method):
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url(DOCUMENTS_URL)
    mocker.with_method(method)
    mocker.with_response_code(503)
    mocker.with_empty_response_body()
    route = mocker.mock_response()
    route.mock(side_effect=[httpx.Response(503), httpx.Response(200)])

    response = ml.http.request(method, "/v1/documents")

    assert response.status_code == httpx.codes.OK
    assert route.call_count == 2


@pytest.mark.asyncio
@pytest.mark.parametrize("method", METHODS)
@respx.mock
async def test_async_request_in_a_transaction_is_sent_once(async_ml, method):
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url(DOCUMENTS_URL)
    mocker.with_method(method)
    mocker.with_request_param("txid", "t1")
    mocker.with_response_code(503)
    mocker.with_empty_response_body()
    route = mocker.mock_response()
    route.mock(side_effect=[httpx.Response(503), httpx.Response(200)])

    response = await async_ml.http.request(
        method,
        "/v1/documents",
        params={"txid": "t1"},
    )

    assert response.status_code == httpx.codes.SERVICE_UNAVAILABLE
    assert route.call_count == 1


@pytest.mark.asyncio
@pytest.mark.parametrize("method", METHODS)
@respx.mock
async def test_async_request_outside_a_transaction_is_retried(async_ml, method):
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url(DOCUMENTS_URL)
    mocker.with_method(method)
    mocker.with_response_code(503)
    mocker.with_empty_response_body()
    route = mocker.mock_response()
    route.mock(side_effect=[httpx.Response(503), httpx.Response(200)])

    response = await async_ml.http.request(method, "/v1/documents")

    assert response.status_code == httpx.codes.OK
    assert route.call_count == 2
