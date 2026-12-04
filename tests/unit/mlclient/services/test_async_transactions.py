from __future__ import annotations

import json

import httpx
import pytest
import pytest_asyncio
import respx

from mlclient import AsyncMLClient
from mlclient.exceptions import MarkLogicError
from mlclient.services import AsyncTransactionService
from tests.utils.ml_mockers import MLRespXMocker


@pytest_asyncio.fixture
async def ml():
    async with AsyncMLClient() as ml:
        yield ml


@pytest.mark.asyncio
@respx.mock
async def test_transaction_opens_eagerly(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/transactions")
    ml_mocker.with_request_param("database", "Documents")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", "/v1/transactions/12345")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_post()

    txn = await ml.transaction(database="Documents")

    assert txn.id == "12345"
    assert txn.database == "Documents"


@pytest.mark.asyncio
@respx.mock
async def test_open_and_commit_timeouts_reach_transport(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/transactions")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", "/v1/transactions/12345")
    ml_mocker.with_empty_response_body()
    open_route = ml_mocker.mock_post()

    ml_mocker.with_url("http://localhost:8000/v1/transactions/12345")
    ml_mocker.with_request_param("result", "commit")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    commit_route = ml_mocker.mock_post()

    txn = await ml.transaction(timeout=2)
    await txn.commit(timeout=3)

    assert open_route.calls.last.request.extensions["timeout"] == {
        "connect": 2.0,
        "read": 2.0,
        "write": 2.0,
        "pool": 2.0,
    }
    assert commit_route.calls.last.request.extensions["timeout"] == {
        "connect": 3.0,
        "read": 3.0,
        "write": 3.0,
        "pool": 3.0,
    }


@pytest.mark.asyncio
@respx.mock
async def test_transaction_raises_on_open_error(ml):
    error = {
        "errorResponse": {
            "statusCode": 400,
            "status": "Bad Request",
            "messageCode": "XDMP-XXX",
            "message": "boom",
        },
    }

    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/transactions")
    ml_mocker.with_response_code(400)
    ml_mocker.with_response_content_type("application/json")
    ml_mocker.with_response_body(json.dumps(error).encode())
    ml_mocker.mock_post()

    with pytest.raises(MarkLogicError) as err:
        await ml.transaction()

    assert err.value.args[0] == "[400 Bad Request] (XDMP-XXX) boom"


@pytest.mark.asyncio
@respx.mock
async def test_unpacks_to_txid_and_database(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/transactions")
    ml_mocker.with_request_param("database", "Documents")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", "/v1/transactions/12345")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_post()

    txn = await ml.transaction(database="Documents")

    assert {**txn} == {"txid": "12345", "database": "Documents"}


@pytest.mark.asyncio
@respx.mock
async def test_unpacks_to_txid_only_without_database(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/transactions")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", "/v1/transactions/12345")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_post()

    txn = await ml.transaction()

    assert {**txn} == {"txid": "12345"}
    assert txn["database"] is None


@pytest.mark.asyncio
@respx.mock
async def test_getitem_rejects_unknown_key(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/transactions")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", "/v1/transactions/12345")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_post()

    txn = await ml.transaction()

    with pytest.raises(KeyError):
        txn["unknown"]


@pytest.mark.asyncio
@respx.mock
async def test_status_preserves_bodyless_http_failure(ml):
    route = respx.get(
        "http://localhost:8000/v1/transactions/123",
        params={"format": "json"},
    ).respond(403)
    transaction = AsyncTransactionService(ml.rest.transactions, "123")

    with pytest.raises(httpx.HTTPStatusError) as raised:
        await transaction.status()

    assert route.call_count == 1
    assert raised.value.response.url == route.calls.last.request.url
    assert raised.value.response.status_code == 403


@pytest.mark.asyncio
@respx.mock
async def test_status_returns_parsed(ml):
    body = {"transaction-status": {"transaction-id": "12345"}}

    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/transactions")
    ml_mocker.with_request_param("database", "Documents")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", "/v1/transactions/12345")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_post()

    ml_mocker.with_url("http://localhost:8000/v1/transactions/12345")
    ml_mocker.with_request_param("format", "json")
    ml_mocker.with_request_param("database", "Documents")
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_content_type("application/json; charset=UTF-8")
    ml_mocker.with_response_body(body)
    ml_mocker.mock_get()

    txn = await ml.transaction(database="Documents")

    assert await txn.status() == body


@pytest.mark.asyncio
@respx.mock
async def test_status_raises_on_error(ml):
    error = {
        "errorResponse": {
            "statusCode": 404,
            "status": "Not Found",
            "messageCode": "XDMP-NOTXN",
            "message": "no such transaction",
        },
    }

    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/transactions")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", "/v1/transactions/12345")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_post()

    ml_mocker.with_url("http://localhost:8000/v1/transactions/12345")
    ml_mocker.with_response_code(404)
    ml_mocker.with_response_content_type("application/json")
    ml_mocker.with_response_body(json.dumps(error).encode())
    ml_mocker.with_request_param("format", "json")
    ml_mocker.mock_get()

    txn = await ml.transaction()

    with pytest.raises(MarkLogicError) as err:
        await txn.status()

    assert err.value.args[0] == "[404 Not Found] (XDMP-NOTXN) no such transaction"


@pytest.mark.asyncio
@respx.mock
async def test_commit_preserves_bodyless_http_failure(ml):
    route = respx.post(
        "http://localhost:8000/v1/transactions/123",
        params={"result": "commit"},
    ).respond(403)
    transaction = AsyncTransactionService(ml.rest.transactions, "123")

    with pytest.raises(httpx.HTTPStatusError) as raised:
        await transaction.commit()

    assert route.call_count == 1
    assert raised.value.response.url == route.calls.last.request.url
    assert raised.value.response.status_code == 403


@pytest.mark.asyncio
@respx.mock
async def test_commit(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/transactions")
    ml_mocker.with_request_param("database", "Documents")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", "/v1/transactions/12345")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_post()

    ml_mocker.with_url("http://localhost:8000/v1/transactions/12345")
    ml_mocker.with_request_param("result", "commit")
    ml_mocker.with_request_param("database", "Documents")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_post()

    txn = await ml.transaction(database="Documents")

    assert await txn.commit() is None


@pytest.mark.asyncio
@respx.mock
async def test_rollback(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/transactions")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", "/v1/transactions/12345")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_post()

    ml_mocker.with_url("http://localhost:8000/v1/transactions/12345")
    ml_mocker.with_request_param("result", "rollback")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_post()

    txn = await ml.transaction()

    assert await txn.rollback() is None


@pytest.mark.asyncio
@respx.mock
async def test_commit_raises_on_error(ml):
    error = {
        "errorResponse": {
            "statusCode": 400,
            "status": "Bad Request",
            "messageCode": "XDMP-XXX",
            "message": "boom",
        },
    }

    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/transactions")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", "/v1/transactions/12345")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_post()

    ml_mocker.with_url("http://localhost:8000/v1/transactions/12345")
    ml_mocker.with_response_code(400)
    ml_mocker.with_response_content_type("application/json")
    ml_mocker.with_response_body(json.dumps(error).encode())
    ml_mocker.with_request_param("result", "commit")
    ml_mocker.mock_post()

    txn = await ml.transaction()

    with pytest.raises(MarkLogicError) as err:
        await txn.commit()

    assert err.value.args[0] == "[400 Bad Request] (XDMP-XXX) boom"


@pytest.mark.asyncio
@respx.mock
async def test_context_manager_commits_on_success(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/transactions")
    ml_mocker.with_request_param("database", "Documents")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", "/v1/transactions/12345")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_post()

    ml_mocker.with_url("http://localhost:8000/v1/transactions/12345")
    ml_mocker.with_request_param("result", "commit")
    ml_mocker.with_request_param("database", "Documents")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_post()

    async with await ml.transaction(database="Documents") as txn:
        assert txn.id == "12345"


@pytest.mark.asyncio
@respx.mock
async def test_context_manager_rolls_back_on_error(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/transactions")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", "/v1/transactions/12345")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_post()

    ml_mocker.with_url("http://localhost:8000/v1/transactions/12345")
    ml_mocker.with_request_param("result", "rollback")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_post()

    with pytest.raises(RuntimeError, match="boom"):
        async with await ml.transaction():
            raise RuntimeError("boom")


@pytest.mark.asyncio
@respx.mock
async def test_failed_rollback_is_logged_and_the_block_error_raised(ml, caplog):
    respx.post("http://localhost:8000/v1/transactions").mock(
        return_value=httpx.Response(
            303,
            headers={"Location": "/v1/transactions/12345"},
        ),
    )
    respx.post("http://localhost:8000/v1/transactions/12345").mock(
        side_effect=httpx.ConnectError("connection lost"),
    )

    with pytest.raises(RuntimeError, match="boom"):
        async with await ml.transaction():
            raise RuntimeError("boom")

    assert [r.message for r in caplog.records] == [
        "Rollback of transaction [12345] failed",
    ]
