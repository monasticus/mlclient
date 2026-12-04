import asyncio
import json
import logging

import httpx
import pytest
import pytest_asyncio
import respx

from mlclient import AsyncMLClient
from mlclient._options import UNSET
from mlclient.exceptions import MarkLogicError, PartialPatchError, WrongParametersError
from mlclient.models import Permission
from tests.utils.ml_mockers import MLRespXMocker

DOCUMENTS_URL = "http://localhost:8000/v1/documents"
TRANSACTIONS_URL = "http://localhost:8000/v1/transactions"
DEADLOCK_BODY = {
    "errorResponse": {
        "statusCode": 503,
        "status": "Retryable Error",
        "messageCode": "XDMP-DEADLOCK",
        "message": "XDMP-DEADLOCK: Deadlock detected locking Documents /a.json",
    },
}
NOT_FOUND_BODY = {
    "errorResponse": {
        "statusCode": 404,
        "status": "Not Found",
        "messageCode": "XDMP-DOCNOTFOUND",
        "message": 'XDMP-DOCNOTFOUND: xdmp:document-set-quality("/b.json", 2) '
        "-- Document not found",
    },
}


@pytest_asyncio.fixture
async def ml():
    async with AsyncMLClient() as client:
        yield client


@pytest.mark.asyncio
@respx.mock
async def test_patch_metadata_modifies_every_category_in_one_patch(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PATCH")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    route = ml_mocker.mock_response()

    await ml.documents.patch_metadata(
        "/a.json",
        add_collections="c-new",
        add_permissions={"auditor": "read"},
        put_permissions={"app-writer": ["read"]},
        delete_permissions="old-role",
        put_properties={"reviewed": True},
        quality=5,
        put_metadata_values={"batch": 7},
        delete_metadata_values="tmp",
    )

    assert _patched(route) == [
        (
            {"uri": "/a.json", "category": "metadata"},
            {
                "patch": [
                    {
                        "insert": {
                            "context": "/array-node('collections')",
                            "position": "last-child",
                            "content": "c-new",
                        },
                    },
                    {"delete": {"select": '/permissions[role-name = "old-role"]'}},
                    {"delete": {"select": '/permissions[role-name = "app-writer"]'}},
                    {
                        "insert": {
                            "context": "/array-node('permissions')",
                            "position": "last-child",
                            "content": {
                                "role-name": "auditor",
                                "capabilities": ["read"],
                            },
                        },
                    },
                    {
                        "insert": {
                            "context": "/array-node('permissions')",
                            "position": "last-child",
                            "content": {
                                "role-name": "app-writer",
                                "capabilities": ["read"],
                            },
                        },
                    },
                    {"delete": {"select": '/properties/node("reviewed")'}},
                    {
                        "insert": {
                            "context": "/properties",
                            "position": "last-child",
                            "content": {"reviewed": True},
                        },
                    },
                    {"replace": {"select": "/quality", "content": 5}},
                    {"delete": {"select": '/metadataValues/node("tmp")'}},
                    {"delete": {"select": '/metadataValues/node("batch")'}},
                    {
                        "insert": {
                            "context": "/metadataValues",
                            "position": "last-child",
                            "content": {"batch": "7"},
                        },
                    },
                ],
            },
        ),
    ]


@pytest.mark.asyncio
@respx.mock
async def test_patch_metadata_replaces_categories(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PATCH")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    route = ml_mocker.mock_response()

    await ml.documents.patch_metadata(
        "/a.json",
        permissions=[Permission("app-writer", {Permission.UPDATE})],
        metadata_values={},
    )

    assert _patched(route)[0][1] == {
        "patch": [
            {"delete": {"select": "/array-node('permissions')/node()"}},
            {
                "insert": {
                    "context": "/array-node('permissions')",
                    "position": "last-child",
                    "content": {"role-name": "app-writer", "capabilities": ["update"]},
                },
            },
            {"delete": {"select": "/metadataValues/node()"}},
        ],
    }


@pytest.mark.asyncio
@respx.mock
async def test_patch_metadata_quotes_names_with_double_quotes(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PATCH")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    route = ml_mocker.mock_response()

    await ml.documents.patch_metadata("/a.json", delete_collections='say "hi"')

    assert _patched(route)[0][1] == {
        "patch": [{"delete": {"select": "/collections[. = 'say \"hi\"']"}}],
    }


@pytest.mark.asyncio
@respx.mock
async def test_patch_metadata_emptying_collections_alone_is_one_patch(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PATCH")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    route = ml_mocker.mock_response()

    await ml.documents.patch_metadata("/a.json", collections=[], properties={})

    assert _patched(route) == [
        (
            {"uri": "/a.json", "category": "metadata"},
            {
                "patch": [
                    {"delete": {"select": "/array-node('collections')/node()"}},
                    {"delete": {"select": "/properties/node()"}},
                ],
            },
        ),
    ]


@pytest.mark.asyncio
@respx.mock
async def test_patch_metadata_splits_a_possible_emptying_in_own_transaction(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(TRANSACTIONS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_response_code(303)
    for name, value in {"Location": "/v1/transactions/12345"}.items():
        ml_mocker.with_response_header(name, value)
    ml_mocker.with_empty_response_body()
    create = ml_mocker.mock_response()
    ml_mocker.with_url(f"{TRANSACTIONS_URL}/12345")
    ml_mocker.with_method("POST")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    finish = ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PATCH")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    route = ml_mocker.mock_response()

    await ml.documents.patch_metadata("/a.json", delete_collections="c-1", quality=5)

    assert dict(create.calls[0].request.url.params) == {"timeLimit": "3600"}
    assert _patched(route) == [
        (
            {"uri": "/a.json", "category": "metadata", "txid": "12345"},
            {"patch": [{"delete": {"select": '/collections[. = "c-1"]'}}]},
        ),
        (
            {"uri": "/a.json", "category": "metadata", "txid": "12345"},
            {"patch": [{"replace": {"select": "/quality", "content": 5}}]},
        ),
    ]
    assert dict(finish.calls[0].request.url.params) == {"result": "commit"}


@pytest.mark.asyncio
@respx.mock
async def test_patch_metadata_retries_a_split_document_after_a_deadlock(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(TRANSACTIONS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_response_code(303)
    for name, value in {"Location": "/v1/transactions/12345"}.items():
        ml_mocker.with_response_header(name, value)
    ml_mocker.with_empty_response_body()
    create = ml_mocker.mock_response()
    ml_mocker.with_url(f"{TRANSACTIONS_URL}/12345")
    ml_mocker.with_method("POST")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    finish = ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PATCH")
    route = ml_mocker.with_patch_side_effect(
        [
            httpx.Response(503, json=DEADLOCK_BODY),
            httpx.Response(204),
            httpx.Response(204),
        ],
    )

    await ml.documents.patch_metadata("/a.json", delete_collections="c-1", quality=5)

    assert create.call_count == 2
    assert [dict(call.request.url.params)["result"] for call in finish.calls] == [
        "rollback",
        "commit",
    ]
    assert route.call_count == 3


@pytest.mark.asyncio
@respx.mock
async def test_patch_metadata_reports_a_deadlock_repeated_on_every_attempt(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(TRANSACTIONS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_response_code(303)
    for name, value in {"Location": "/v1/transactions/12345"}.items():
        ml_mocker.with_response_header(name, value)
    ml_mocker.with_empty_response_body()
    create = ml_mocker.mock_response()
    ml_mocker.with_url(f"{TRANSACTIONS_URL}/12345")
    ml_mocker.with_method("POST")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PATCH")
    ml_mocker.with_response_code(503)
    ml_mocker.with_response_body(DEADLOCK_BODY)
    ml_mocker.mock_response()

    with pytest.raises(PartialPatchError) as err:
        await ml.documents.patch_metadata(
            "/a.json",
            delete_collections="c-1",
            quality=5,
        )

    assert create.call_count == 3
    assert list(err.value.failed) == ["/a.json"]


@pytest.mark.asyncio
@respx.mock
async def test_patch_metadata_rolls_back_a_split_document_that_fails(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(TRANSACTIONS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_response_code(303)
    for name, value in {"Location": "/v1/transactions/12345"}.items():
        ml_mocker.with_response_header(name, value)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(f"{TRANSACTIONS_URL}/12345")
    ml_mocker.with_method("POST")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    finish = ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PATCH")
    ml_mocker.with_patch_side_effect(
        [httpx.Response(204), httpx.Response(404, json=NOT_FOUND_BODY)],
    )

    with pytest.raises(PartialPatchError) as err:
        await ml.documents.patch_metadata("/a.json", delete_properties="p", quality=2)

    assert dict(finish.calls[0].request.url.params) == {"result": "rollback"}
    assert list(err.value.failed) == ["/a.json"]
    assert err.value.patched == []


@pytest.mark.asyncio
@respx.mock
async def test_patch_metadata_reports_each_document_outcome(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PATCH")
    for name, value in {"uri": "/a.json"}.items():
        ml_mocker.with_request_param(name, value)
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PATCH")
    for name, value in {"uri": "/b.json"}.items():
        ml_mocker.with_request_param(name, value)
    ml_mocker.with_response_code(404)
    ml_mocker.with_response_body(NOT_FOUND_BODY)
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PATCH")
    for name, value in {"uri": "/c.json"}.items():
        ml_mocker.with_request_param(name, value)
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    not_sent = ml_mocker.mock_response()

    with pytest.raises(PartialPatchError) as err:
        await ml.documents.patch_metadata(
            ["/a.json", "/b.json", "/a.json", "/c.json"],
            quality=2,
        )

    assert err.value.patched == ["/a.json"]
    assert list(err.value.failed) == ["/b.json"]
    assert isinstance(err.value.failed["/b.json"], MarkLogicError)
    assert err.value.unknown == []
    assert err.value.not_sent == ["/c.json"]
    assert err.value.__cause__ is err.value.failed["/b.json"]
    assert str(err.value) == (
        "patch_metadata stopped part-way: 1 patched, 1 failed, 0 unknown, 1 not sent"
    )
    assert not not_sent.called


@pytest.mark.asyncio
@respx.mock
async def test_patch_metadata_reports_an_unexpected_error_as_unknown(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PATCH")
    ml_mocker.with_patch_side_effect(
        [httpx.Response(204), ValueError("unexpected")],
    )

    with pytest.raises(PartialPatchError) as err:
        await ml.documents.patch_metadata(
            ["/a.json", "/b.json"],
            quality=2,
            concurrency=1,
        )

    assert err.value.patched == ["/a.json"]
    assert err.value.unknown == ["/b.json"]
    assert isinstance(err.value.__cause__, ValueError)


@pytest.mark.asyncio
@respx.mock
async def test_patch_metadata_reports_a_request_without_answer_as_unknown(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PATCH")
    ml_mocker.with_patch_side_effect(httpx.ReadTimeout("timed out"))

    with pytest.raises(PartialPatchError) as err:
        await ml.documents.patch_metadata(["/a.json", "/b.json"], quality=2)

    assert err.value.unknown == ["/a.json"]
    assert err.value.failed == {}
    assert err.value.not_sent == ["/b.json"]
    assert isinstance(err.value.__cause__, httpx.ReadTimeout)


@pytest.mark.asyncio
@respx.mock
async def test_patch_metadata_in_caller_transaction_raises_the_error(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PATCH")
    ml_mocker.with_response_code(404)
    ml_mocker.with_response_body(NOT_FOUND_BODY)
    route = ml_mocker.mock_response()

    with pytest.raises(MarkLogicError):
        await ml.documents.patch_metadata(
            ["/a.json", "/b.json"],
            delete_collections="c-1",
            quality=2,
            txid="777",
            database="Documents",
            temporal_collection="tc",
        )

    assert dict(route.calls[0].request.url.params) == {
        "uri": "/a.json",
        "category": "metadata",
        "database": "Documents",
        "txid": "777",
        "temporal-collection": "tc",
    }
    assert route.call_count == 1


@pytest.mark.parametrize(
    ("changes", "expected_msg"),
    [
        ({}, "patch_metadata requires at least one change"),
        (
            {"collections": ["a"], "add_collections": "b", "delete_collections": "c"},
            "collections replaces the category and cannot be combined with "
            "add_collections, delete_collections",
        ),
        (
            {"add_collections": ["a", "b"], "delete_collections": ["b", "a"]},
            "Collection names cannot be both added and deleted: a, b",
        ),
        (
            {"add_permissions": {"r": "read"}, "put_permissions": {"r": "update"}},
            "Role names cannot be both added and put: r",
        ),
        (
            {"add_permissions": {"r": "read"}, "delete_permissions": "r"},
            "Role names cannot be both added and deleted: r",
        ),
        (
            {"put_permissions": {"r": "read"}, "delete_permissions": "r"},
            "Role names cannot be both put and deleted: r",
        ),
        (
            {"put_properties": {"p": 1}, "delete_properties": "p"},
            "Property names cannot be both put and deleted: p",
        ),
        (
            {"put_metadata_values": {"m": 1}, "delete_metadata_values": ["m"]},
            "Metadata value names cannot be both put and deleted: m",
        ),
    ],
)
@pytest.mark.asyncio
@respx.mock
async def test_patch_metadata_rejects_contradicting_changes(ml, changes, expected_msg):
    with pytest.raises(WrongParametersError) as err:
        await ml.documents.patch_metadata("/a.json", **changes)

    assert str(err.value) == expected_msg
    assert respx.calls.call_count == 0


@pytest.mark.parametrize(
    ("changes", "error_type", "expected_msg"),
    [
        ({"add_collections": " "}, ValueError, "Collection name must not be blank"),
        (
            {"add_permissions": {"r": "raed"}},
            ValueError,
            "Unknown capability: raed; allowed: execute, insert, node-update, read, "
            "update",
        ),
        ({"quality": "5"}, TypeError, "Quality must be an int, not str"),
        (
            {"put_properties": ["p"]},
            TypeError,
            "Properties must be a mapping, not list",
        ),
        (
            {"put_metadata_values": {"m": [1]}},
            TypeError,
            "Metadata value 'm' must be a str, int, float or bool, not list",
        ),
    ],
)
@pytest.mark.asyncio
@respx.mock
async def test_patch_metadata_rejects_invalid_values(
    ml,
    changes,
    error_type,
    expected_msg,
):
    with pytest.raises(error_type) as err:
        await ml.documents.patch_metadata("/a.json", **changes)

    assert str(err.value) == expected_msg
    assert respx.calls.call_count == 0


@pytest.mark.asyncio
@respx.mock
async def test_patch_metadata_logs_the_requests(ml, caplog):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PATCH")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()

    with caplog.at_level(logging.DEBUG, logger="mlclient.services.documents"):
        await ml.documents.patch_metadata(["/a.json", "/b.json"], quality=1)

    assert [
        r.message for r in caplog.records if r.name == "mlclient.services.documents"
    ] == [
        "patch_metadata: 2 documents -> PATCH-M (2 requests, no transaction)",
    ]


@pytest.mark.parametrize(
    ("timeout", "time_limit"),
    [
        (10, "30"),
        (httpx.Timeout(5, read=2), "30"),
        (100, "200"),
        (4000, "3600"),
        (httpx.Timeout(5, read=None), "3600"),
        (None, "3600"),
        (UNSET, "3600"),
    ],
)
@pytest.mark.asyncio
@respx.mock
async def test_patch_metadata_own_transaction_time_limit(ml, timeout, time_limit):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(TRANSACTIONS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_response_code(303)
    for name, value in {"Location": "/v1/transactions/1"}.items():
        ml_mocker.with_response_header(name, value)
    ml_mocker.with_empty_response_body()
    create = ml_mocker.mock_response()
    ml_mocker.with_url(f"{TRANSACTIONS_URL}/1")
    ml_mocker.with_method("POST")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PATCH")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()

    await ml.documents.patch_metadata(
        "/a.json",
        collections=[],
        quality=1,
        timeout=timeout,
    )

    assert dict(create.calls[0].request.url.params) == {"timeLimit": time_limit}


@pytest.mark.parametrize(
    ("changes", "patches"),
    [
        ({"collections": [], "properties": {}}, 1),
        ({"delete_collections": "c-1"}, 1),
        ({"collections": [], "metadata_values": {}}, 2),
        ({"delete_collections": "c-1", "delete_properties": "p"}, 2),
        ({"properties": {}, "add_permissions": {"r": "read"}}, 2),
        ({"add_collections": "c-1", "quality": 1}, 1),
    ],
)
@pytest.mark.asyncio
@respx.mock
async def test_patch_metadata_splits_only_when_an_emptying_meets_a_write(
    ml,
    changes,
    patches,
):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(TRANSACTIONS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_response_code(303)
    for name, value in {"Location": "/v1/transactions/1"}.items():
        ml_mocker.with_response_header(name, value)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(f"{TRANSACTIONS_URL}/1")
    ml_mocker.with_method("POST")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PATCH")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    route = ml_mocker.mock_response()

    await ml.documents.patch_metadata("/a.json", **changes)

    assert route.call_count == patches


@pytest.mark.asyncio
@respx.mock
async def test_patch_metadata_rejects_concurrency_below_one(ml):
    with pytest.raises(WrongParametersError) as err:
        await ml.documents.patch_metadata("/a.json", quality=1, concurrency=0)

    assert str(err.value) == "concurrency must be at least 1"
    assert respx.calls.call_count == 0


@pytest.mark.asyncio
@respx.mock
async def test_patch_metadata_lets_requests_in_flight_finish(ml):
    b_in_flight = asyncio.Event()

    async def answer(request):
        if request.url.params["uri"] == "/a.json":
            await b_in_flight.wait()
            return httpx.Response(404, json=NOT_FOUND_BODY)
        b_in_flight.set()
        await asyncio.sleep(0.01)
        return httpx.Response(204)

    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PATCH")
    route = ml_mocker.with_patch_side_effect(answer)

    with pytest.raises(PartialPatchError) as err:
        await ml.documents.patch_metadata(
            ["/a.json", "/b.json", "/c.json", "/d.json"],
            quality=2,
            concurrency=2,
        )

    assert list(err.value.failed) == ["/a.json"]
    assert err.value.patched == ["/b.json"]
    assert err.value.not_sent == ["/c.json", "/d.json"]
    assert route.call_count == 2


@pytest.mark.asyncio
@respx.mock
async def test_patch_metadata_replaces_properties_with_new_ones(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PATCH")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    route = ml_mocker.mock_response()

    await ml.documents.patch_metadata("/a.json", properties={"only": {"n": 1}})

    assert _patched(route)[0][1] == {
        "patch": [
            {"delete": {"select": "/properties/node()"}},
            {
                "insert": {
                    "context": "/properties",
                    "position": "last-child",
                    "content": {"only": {"n": 1}},
                },
            },
        ],
    }


@pytest.mark.asyncio
@respx.mock
async def test_patch_metadata_rejects_emptying_collections_of_a_temporal_document(ml):
    with pytest.raises(WrongParametersError, match=r"collections=\[\] cannot be"):
        await ml.documents.patch_metadata(
            "/a.json",
            collections=[],
            temporal_collection="tc",
        )

    assert respx.calls.call_count == 0


@pytest.mark.asyncio
@respx.mock
async def test_patch_metadata_replaces_collections_of_a_temporal_document(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PATCH")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    route = ml_mocker.mock_response()

    await ml.documents.patch_metadata(
        "/a.json",
        collections=["c"],
        temporal_collection="tc",
    )

    assert dict(route.calls.last.request.url.params) == {
        "uri": "/a.json",
        "category": "metadata",
        "temporal-collection": "tc",
    }


@pytest.mark.asyncio
@respx.mock
async def test_patch_metadata_rejects_a_name_with_both_quotes(ml):
    with pytest.raises(WrongParametersError) as err:
        await ml.documents.patch_metadata("/a.json", delete_collections='it\'s "x"')

    assert str(err.value) == (
        'A name with both \' and " cannot be selected in a patch: it\'s "x"'
    )
    assert respx.calls.call_count == 0


@pytest.mark.asyncio
@respx.mock
async def test_patch_metadata_in_caller_transaction_patches_every_document(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PATCH")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    route = ml_mocker.mock_response()

    await ml.documents.patch_metadata(["/a.json", "/b.json"], quality=1, txid="777")

    assert [call.request.url.params["txid"] for call in route.calls] == ["777", "777"]
    assert [call.request.url.params["uri"] for call in route.calls] == [
        "/a.json",
        "/b.json",
    ]


@pytest.mark.asyncio
@pytest.mark.parametrize("collections", [(), iter(())])
@respx.mock
async def test_patch_metadata_rejects_empty_iterables_for_temporal_collections(
    ml,
    collections,
):
    with pytest.raises(
        WrongParametersError,
        match=r"collections=\[\] cannot be patched",
    ):
        await ml.documents.patch_metadata(
            "/a.json",
            collections=collections,
            temporal_collection="tc",
        )


@pytest.mark.asyncio
@respx.mock
@pytest.mark.parametrize(
    ("changes", "select"),
    [
        ({"collections": iter(())}, "/array-node('collections')/node()"),
        ({"properties": {"removed": None}}, "/properties/node()"),
    ],
)
async def test_patch_metadata_normalizes_categories_before_splitting_emptying(
    ml, changes, select,
):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(TRANSACTIONS_URL)
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", "/v1/transactions/1")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_post()
    ml_mocker.with_url(f"{TRANSACTIONS_URL}/1")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_post()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    route = ml_mocker.mock_patch()

    await ml.documents.patch_metadata("/a.json", **changes, quality=1)

    assert route.call_count == 2
    assert [body for _, body in _patched(route)] == [
        {"patch": [{"delete": {"select": select}}]},
        {"patch": [{"replace": {"select": "/quality", "content": 1}}]},
    ]


def _patched(route):
    return [
        (dict(call.request.url.params.multi_items()), json.loads(call.request.content))
        for call in route.calls
    ]
