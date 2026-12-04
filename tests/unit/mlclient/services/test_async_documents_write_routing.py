from __future__ import annotations

import json
import logging

import httpx
import pytest
import pytest_asyncio
import respx

from mlclient import AsyncMLClient
from mlclient.exceptions import MarkLogicError, WrongParametersError
from mlclient.models import (
    JSONDocument,
    Metadata,
    MetadataDocument,
    Permission,
    XMLDocument,
)
from mlclient.multipart import decode_multipart_mixed
from tests.utils import data as test_data
from tests.utils.data import MetadataSpec
from tests.utils.ml_mockers import MLDocumentsMocker, MLRespXMocker

DOCUMENTS_URL = "http://localhost:8000/v1/documents"
TRANSACTIONS_URL = "http://localhost:8000/v1/transactions"
TXID = "12345"
STORED_METADATA = {
    "collections": ["stored-c"],
    "permissions": [{"role-name": "stored-role", "capabilities": ["read"]}],
    "properties": {"stored-p": "v"},
    "quality": 3,
    "metadataValues": {"stored-k": "v"},
}
COMPLETE_METADATA = Metadata(
    collections=["c"],
    permissions=[Permission("app-reader", {Permission.READ})],
    properties={"p": "v"},
    quality=1,
    metadata_values={"k": "v"},
)
ERROR_BODY = {
    "errorResponse": {
        "statusCode": 400,
        "status": "Bad Request",
        "messageCode": "XDMP-BAD",
        "message": "XDMP-BAD: bad request",
    },
}

ml_doc_mocker = MLDocumentsMocker([])


@pytest_asyncio.fixture
async def ml():
    async with AsyncMLClient() as client:
        yield client


@pytest.mark.asyncio
@respx.mock
async def test_write_sends_documents_giving_every_category_in_one_bulk_post(ml):
    post = _mock_post({})
    doc = XMLDocument(b"<root/>", "/a.xml", metadata=COMPLETE_METADATA)

    await ml.documents.write(doc)

    assert _posted(post) == [
        ("/a.xml", "metadata", COMPLETE_METADATA.to_json()),
        ("/a.xml", None, b"<root/>"),
    ]


@pytest.mark.asyncio
@respx.mock
async def test_write_puts_the_content_of_a_document_without_metadata(ml):
    put = _mock_request("PUT", {"uri": "/a.xml"}, status_code=201)

    await ml.documents.write(XMLDocument(b"<root/>", "/a.xml"))

    request = put.calls.last.request
    assert request.content == b"<root/>"
    assert request.headers["Content-Type"] == "application/xml"


@pytest.mark.asyncio
@respx.mock
async def test_write_puts_categories_the_put_takes_as_parameters(ml):
    _mock_request(
        "PUT",
        {
            "uri": "/a.xml",
            "collection": ["c1", "c2"],
            "quality": "2",
            "value:k": "v",
        },
        status_code=201,
    )
    metadata = Metadata(collections=["c1", "c2"], quality=2, metadata_values={"k": "v"})

    await ml.documents.write(XMLDocument(b"<root/>", "/a.xml", metadata=metadata))


@pytest.mark.asyncio
@respx.mock
async def test_write_merges_permissions_with_stored_metadata_in_own_transaction(ml):
    create, commit = _mock_own_transaction()
    _mock_metadata_read({"uri": "/a.xml", "txid": TXID}, STORED_METADATA)
    post = _mock_post({"txid": TXID})
    metadata = Metadata(permissions=[Permission("app-reader", {Permission.READ})])

    await ml.documents.write(XMLDocument(b"<root/>", "/a.xml", metadata=metadata))

    assert dict(create.calls.last.request.url.params) == {"timeLimit": "120"}
    assert _posted(post) == [
        (
            "/a.xml",
            "metadata",
            {
                **STORED_METADATA,
                "permissions": [{"role-name": "app-reader", "capabilities": ["read"]}],
            },
        ),
        ("/a.xml", None, b"<root/>"),
    ]
    assert dict(commit.calls.last.request.url.params) == {"result": "commit"}


@pytest.mark.asyncio
@respx.mock
async def test_write_creates_a_new_document_with_the_given_metadata_only(ml):
    _mock_own_transaction()
    _mock_metadata_read({"uri": "/a.xml", "txid": TXID}, _not_found("/a.xml"), 404)
    post = _mock_post({"txid": TXID})
    metadata = Metadata(properties={"p": "v"})

    await ml.documents.write(XMLDocument(b"<root/>", "/a.xml", metadata=metadata))

    assert _posted(post)[0] == ("/a.xml", "metadata", {"properties": {"p": "v"}})


@pytest.mark.asyncio
@respx.mock
async def test_write_reads_the_stored_metadata_of_many_documents_in_one_request(ml):
    _mock_own_transaction()
    mocker = _documents_mocker("GET", {"uri": ["/a.xml", "/b.xml"], "txid": TXID})
    mocker.with_request_param("category", "metadata")
    mocker.with_request_param("format", "json")
    mocker.with_response_code(200)
    mocker.with_response_documents_body_part(
        test_data.doc_metadata_body_part("/a.xml", MetadataSpec(quality=7)),
    )
    mocker.mock_get()
    post = _mock_post({"txid": TXID})
    metadata = Metadata(collections=["c"])

    await ml.documents.write(
        [
            XMLDocument(b"<root/>", "/a.xml", metadata=metadata),
            XMLDocument(b"<root/>", "/b.xml", metadata=metadata),
        ],
    )

    assert [(uri, body) for uri, category, body in _posted(post) if category] == [
        ("/a.xml", {"collections": ["c"], "quality": 7}),
        ("/b.xml", {"collections": ["c"]}),
    ]


@pytest.mark.asyncio
@respx.mock
async def test_write_raises_a_failed_read_of_stored_metadata(ml):
    _mock_request("POST", {"timeLimit": "120"}, url=TRANSACTIONS_URL, status_code=303)
    _mock_request(
        "POST",
        {"result": "rollback"},
        url=f"{TRANSACTIONS_URL}/{TXID}",
        status_code=204,
    )
    _mock_metadata_read({"uri": "/a.xml", "txid": TXID}, ERROR_BODY, 400)
    metadata = Metadata(properties={"p": "v"})

    with pytest.raises(MarkLogicError, match="XDMP-BAD"):
        await ml.documents.write(XMLDocument(b"<root/>", "/a.xml", metadata=metadata))


@pytest.mark.asyncio
@respx.mock
async def test_write_merges_a_temporal_document_without_metadata(ml):
    _mock_own_transaction()
    _mock_metadata_read({"uri": "/a.xml", "txid": TXID}, STORED_METADATA)
    post = _mock_post({"txid": TXID, "temporal-collection": "tc"})

    await ml.documents.write(
        XMLDocument(b"<root/>", "/a.xml"),
        temporal_collection="tc",
    )

    assert _posted(post)[0] == ("/a.xml", "metadata", STORED_METADATA)


@pytest.mark.asyncio
@respx.mock
async def test_write_empties_collections_of_a_metadata_document_after_the_post(ml):
    _mock_own_transaction(time_limit="180")
    _mock_metadata_read({"uri": "/a.xml", "txid": TXID}, STORED_METADATA)
    post = _mock_post({"txid": TXID})
    delete = _mock_request(
        "DELETE",
        {"uri": "/a.xml", "category": "collections", "txid": TXID},
        status_code=204,
    )

    await ml.documents.write(MetadataDocument("/a.xml", Metadata(collections=[])))

    assert _posted(post) == [
        ("/a.xml", "metadata", {**STORED_METADATA, "collections": []}),
    ]
    assert delete.call_count == 1


@pytest.mark.asyncio
@respx.mock
async def test_write_puts_the_given_categories_of_a_metadata_document(ml):
    put = _mock_request(
        "PUT",
        {"uri": "/a.xml", "category": ["collections", "permissions"]},
        status_code=204,
    )
    metadata = Metadata(
        collections=["c"],
        permissions=[Permission("app-reader", {Permission.READ})],
    )

    await ml.documents.write(MetadataDocument("/a.xml", metadata))

    assert json.loads(put.calls.last.request.content) == {
        "collections": ["c"],
        "permissions": [{"role-name": "app-reader", "capabilities": ["read"]}],
    }


@pytest.mark.asyncio
@respx.mock
async def test_write_patches_a_temporal_metadata_document(ml):
    patch = _mock_request(
        "PATCH",
        {"uri": "/a.xml", "category": "metadata", "temporal-collection": "tc"},
        status_code=204,
    )

    await ml.documents.write(
        MetadataDocument("/a.xml", Metadata(quality=5)),
        temporal_collection="tc",
    )

    assert json.loads(patch.calls.last.request.content) == {
        "patch": [{"replace": {"select": "/quality", "content": 5}}],
    }


@pytest.mark.asyncio
@respx.mock
async def test_write_empties_properties_given_empty_after_the_post(ml):
    _mock_own_transaction(time_limit="180")
    _mock_metadata_read({"uri": "/a.xml", "txid": TXID}, STORED_METADATA)
    post = _mock_post({"txid": TXID})
    delete = _mock_request(
        "DELETE",
        {"uri": "/a.xml", "category": "properties", "txid": TXID},
        status_code=204,
    )

    await ml.documents.write(
        XMLDocument(b"<root/>", "/a.xml", metadata=Metadata(properties={})),
    )

    assert _posted(post)[0][2] == {**STORED_METADATA, "properties": {}}
    assert delete.call_count == 1
    assert [call.request.method for call in respx.calls][-3:-1] == ["POST", "DELETE"]


@pytest.mark.asyncio
@respx.mock
async def test_write_patches_empty_properties_of_a_temporal_document(ml):
    _mock_own_transaction(time_limit="180")
    _mock_metadata_read({"uri": "/a.xml", "txid": TXID}, STORED_METADATA)
    _mock_post({"txid": TXID, "temporal-collection": "tc"})
    patch = _mock_request(
        "PATCH",
        {
            "uri": "/a.xml",
            "category": "metadata",
            "txid": TXID,
            "temporal-collection": "tc",
        },
        status_code=204,
    )

    await ml.documents.write(
        XMLDocument(b"<root/>", "/a.xml", metadata=Metadata(properties={})),
        temporal_collection="tc",
    )

    assert json.loads(patch.calls.last.request.content) == {
        "patch": [{"delete": {"select": "/properties/node()"}}],
    }


@pytest.mark.asyncio
@respx.mock
async def test_write_sends_complete_and_merged_documents_in_one_post(ml):
    _mock_own_transaction()
    _mock_metadata_read({"uri": "/b.xml", "txid": TXID}, STORED_METADATA)
    post = _mock_post({"txid": TXID})
    metadata = Metadata(properties={"p": "v"})

    await ml.documents.write(
        [
            XMLDocument(b"<a/>", "/a.xml", metadata=COMPLETE_METADATA),
            XMLDocument(b"<b/>", "/b.xml", metadata=metadata),
        ],
    )

    assert [(uri, category) for uri, category, _ in _posted(post)] == [
        ("/a.xml", "metadata"),
        ("/a.xml", None),
        ("/b.xml", "metadata"),
        ("/b.xml", None),
    ]


@pytest.mark.asyncio
@respx.mock
async def test_write_puts_a_single_document_beside_the_bulk_post_in_own_transaction(ml):
    _, commit = _mock_own_transaction()
    post = _mock_post({"txid": TXID})
    put = _mock_request(
        "PUT",
        {"uri": "/b.xml", "quality": "1", "txid": TXID},
        status_code=201,
    )

    await ml.documents.write(
        [
            XMLDocument(b"<a/>", "/a.xml", metadata=COMPLETE_METADATA),
            XMLDocument(b"<b/>", "/b.xml", metadata=Metadata(quality=1)),
        ],
    )

    assert [uri for uri, _, _ in _posted(post)] == ["/a.xml", "/a.xml"]
    assert put.call_count == 1
    assert commit.call_count == 1


@pytest.mark.asyncio
@respx.mock
async def test_write_retries_its_own_transaction_after_a_deadlocked_put(ml):
    create, commit = _mock_own_transaction()
    _mock_request(
        "POST",
        {"result": "rollback"},
        url=f"{TRANSACTIONS_URL}/{TXID}",
        status_code=204,
    )
    _mock_post({"txid": TXID})
    put = _documents_mocker(
        "PUT",
        {"uri": "/b.xml", "quality": "1", "txid": TXID},
    ).with_put_side_effect([_deadlock_response(), httpx.Response(201)])

    await ml.documents.write(
        [
            XMLDocument(b"<a/>", "/a.xml", metadata=COMPLETE_METADATA),
            XMLDocument(b"<b/>", "/b.xml", metadata=Metadata(quality=1)),
        ],
    )

    assert (create.call_count, put.call_count, commit.call_count) == (2, 2, 1)


@pytest.mark.asyncio
@respx.mock
async def test_write_in_caller_transaction_opens_no_transaction(ml):
    _mock_metadata_read({"uri": "/a.xml", "txid": "caller"}, STORED_METADATA)
    _mock_post({"txid": "caller"})
    metadata = Metadata(properties={"p": "v"})

    await ml.documents.write(
        XMLDocument(b"<root/>", "/a.xml", metadata=metadata),
        txid="caller",
    )


@pytest.mark.asyncio
@respx.mock
async def test_write_rolls_back_its_own_transaction_on_failure(ml):
    _mock_request("POST", {"timeLimit": "120"}, url=TRANSACTIONS_URL, status_code=303)
    rollback = _mock_request(
        "POST",
        {"result": "rollback"},
        url=f"{TRANSACTIONS_URL}/{TXID}",
        status_code=204,
    )
    _mock_metadata_read({"uri": "/a.xml", "txid": TXID}, STORED_METADATA)
    _mock_request("POST", {"txid": TXID}, status_code=400, body=ERROR_BODY)
    metadata = Metadata(properties={"p": "v"})

    with pytest.raises(MarkLogicError, match="XDMP-BAD"):
        await ml.documents.write(XMLDocument(b"<root/>", "/a.xml", metadata=metadata))

    assert rollback.call_count == 1


@pytest.mark.asyncio
@respx.mock
async def test_write_with_metadata_reset_ok_posts_empty_categories_as_omitted(ml):
    post = _mock_post({})
    metadata = Metadata(collections=[], quality=2)

    await ml.documents.write(
        JSONDocument({"a": 1}, "/a.json", metadata=metadata),
        metadata_reset_ok=True,
    )

    assert _posted(post)[0] == ("/a.json", "metadata", {"quality": 2})


@pytest.mark.asyncio
@respx.mock
async def test_write_retries_its_own_transaction_after_a_deadlock(ml):
    create, commit = _mock_own_transaction()
    rollback = _mock_request(
        "POST",
        {"result": "rollback"},
        url=f"{TRANSACTIONS_URL}/{TXID}",
        status_code=204,
    )
    _mock_metadata_read({"uri": "/a.xml", "txid": TXID}, STORED_METADATA)
    post = _documents_mocker("POST", {"txid": TXID}).with_post_side_effect(
        [_deadlock_response(), ml_doc_mocker.post_documents_side_effect],
    )
    metadata = Metadata(properties={"p": "v"})

    await ml.documents.write(XMLDocument(b"<root/>", "/a.xml", metadata=metadata))

    assert (create.call_count, rollback.call_count, commit.call_count) == (2, 1, 1)
    assert post.call_count == 2


@pytest.mark.asyncio
@respx.mock
async def test_write_raises_a_deadlock_repeated_on_every_attempt(ml):
    create = _mock_request(
        "POST",
        {"timeLimit": "120"},
        url=TRANSACTIONS_URL,
        status_code=303,
    )
    _mock_request(
        "POST",
        {"result": "rollback"},
        url=f"{TRANSACTIONS_URL}/{TXID}",
        status_code=204,
    )
    _mock_metadata_read({"uri": "/a.xml", "txid": TXID}, STORED_METADATA)
    _documents_mocker("POST", {"txid": TXID}).with_post_side_effect(
        lambda _: _deadlock_response(),
    )
    metadata = Metadata(properties={"p": "v"})

    with pytest.raises(MarkLogicError, match="XDMP-DEADLOCK"):
        await ml.documents.write(XMLDocument(b"<root/>", "/a.xml", metadata=metadata))

    assert create.call_count == 3


@pytest.mark.asyncio
@respx.mock
async def test_write_in_caller_transaction_raises_a_deadlock(ml):
    _mock_metadata_read({"uri": "/a.xml", "txid": "caller"}, STORED_METADATA)
    post = _documents_mocker("POST", {"txid": "caller"}).with_post_side_effect(
        lambda _: _deadlock_response(),
    )
    metadata = Metadata(properties={"p": "v"})

    with pytest.raises(MarkLogicError, match="XDMP-DEADLOCK"):
        await ml.documents.write(
            XMLDocument(b"<root/>", "/a.xml", metadata=metadata),
            txid="caller",
        )

    assert post.call_count == 1


@pytest.mark.asyncio
@respx.mock
async def test_write_deletes_collections_of_a_temporal_metadata_document_by_name(ml):
    _mock_own_transaction(time_limit="180")
    _mock_metadata_read(
        {"uri": "/a.xml", "txid": TXID},
        {**STORED_METADATA, "collections": ["stored-c", "tc", "/a.xml", "latest"]},
    )
    _mock_post({"txid": TXID, "temporal-collection": "tc"})
    patch = _mock_request(
        "PATCH",
        {
            "uri": "/a.xml",
            "category": "metadata",
            "txid": TXID,
            "temporal-collection": "tc",
        },
        status_code=204,
    )

    await ml.documents.write(
        MetadataDocument("/a.xml", Metadata(collections=[])),
        temporal_collection="tc",
    )

    assert json.loads(patch.calls.last.request.content) == {
        "patch": [{"delete": {"select": '/collections[. = "stored-c"]'}}],
    }


@pytest.mark.asyncio
@respx.mock
async def test_write_sends_no_patch_for_a_temporal_document_without_own_collections(ml):
    _mock_own_transaction(time_limit="180")
    _mock_metadata_read({"uri": "/a.xml", "txid": TXID}, _not_found("/a.xml"), 404)
    _mock_post({"txid": TXID, "temporal-collection": "tc"})
    metadata = Metadata(
        collections=[],
        permissions=[],
        properties={"p": "v"},
        quality=0,
        metadata_values={},
    )

    await ml.documents.write(
        MetadataDocument("/a.xml", metadata),
        temporal_collection="tc",
    )


@pytest.mark.parametrize(
    ("data", "kwargs", "expected_msg"),
    [
        (
            [XMLDocument(b"<a/>", "/a.xml"), XMLDocument(b"<b/>", "/a.xml")],
            {},
            r"URI \[/a.xml\] is written twice in one write",
        ),
        (
            [Metadata(quality=1), XMLDocument(b"<a/>", "/a.xml")],
            {},
            "A bare Metadata part .* is valid only with metadata_reset_ok=True",
        ),
        (
            MetadataDocument("/a.xml", Metadata()),
            {},
            r"Metadata-only document \[/a.xml\] gives no metadata category",
        ),
        (
            MetadataDocument("/a.xml", Metadata(quality=1)),
            {"transform": "t"},
            "transform applies to content and cannot be combined",
        ),
        (
            MetadataDocument("/a.xml", Metadata(quality=1)),
            {"metadata_reset_ok": True},
            "cannot be written with metadata_reset_ok=True",
        ),
    ],
)
@pytest.mark.asyncio
@respx.mock
async def test_write_rejects_an_invalid_plan_before_any_request(
    ml,
    data,
    kwargs,
    expected_msg,
):
    with pytest.raises(WrongParametersError, match=expected_msg):
        await ml.documents.write(data, **kwargs)

    assert respx.calls.call_count == 0


@pytest.mark.asyncio
@respx.mock
async def test_write_logs_the_paths_it_uses(ml, caplog):
    _mock_own_transaction(time_limit="180")
    _mock_metadata_read({"uri": "/b.xml", "txid": TXID}, STORED_METADATA)
    _mock_post({"txid": TXID})
    _mock_request(
        "DELETE",
        {"uri": "/b.xml", "category": "properties", "txid": TXID},
        status_code=204,
    )

    with caplog.at_level(logging.DEBUG, logger="mlclient.services.documents"):
        await ml.documents.write(
            [
                XMLDocument(b"<a/>", "/a.xml", metadata=COMPLETE_METADATA),
                XMLDocument(b"<b/>", "/b.xml", metadata=Metadata(properties={})),
            ],
        )

    assert [
        record.getMessage()
        for record in caplog.records
        if record.getMessage().startswith("write:")
    ] == [
        "write: 1 documents -> RMW-B (2 requests, own transaction)",
        "write: 1 documents -> POST-B (0 requests, own transaction)",
        "write: 1 documents -> empty properties (1 requests, own transaction)",
    ]


def _mock_own_transaction(time_limit: str = "120") -> tuple[respx.Route, respx.Route]:
    create = _mock_request(
        "POST",
        {"timeLimit": time_limit},
        url=TRANSACTIONS_URL,
        status_code=303,
    )
    commit = _mock_request(
        "POST",
        {"result": "commit"},
        url=f"{TRANSACTIONS_URL}/{TXID}",
        status_code=204,
    )
    return create, commit


def _mock_metadata_read(
    params: dict,
    body: dict,
    status_code: int = 200,
) -> respx.Route:
    mocker = _documents_mocker("GET", params)
    mocker.with_request_param("category", "metadata")
    mocker.with_request_param("format", "json")
    mocker.with_response_code(status_code)
    mocker.with_response_body(body)
    return mocker.mock_get()


def _mock_post(params: dict) -> respx.Route:
    mocker = _documents_mocker("POST", params)
    return mocker.with_post_side_effect(ml_doc_mocker.post_documents_side_effect)


def _mock_request(
    method: str,
    params: dict,
    *,
    url: str = DOCUMENTS_URL,
    status_code: int,
    body: dict | None = None,
) -> respx.Route:
    mocker = _documents_mocker(method, params, url=url)
    mocker.with_response_code(status_code)
    if status_code == 303:
        mocker.with_response_header("Location", f"/v1/transactions/{TXID}")
    if body is None:
        mocker.with_empty_response_body()
    else:
        mocker.with_response_body(body)
    return mocker.mock_response()


def _documents_mocker(
    method: str,
    params: dict,
    *,
    url: str = DOCUMENTS_URL,
) -> MLRespXMocker:
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url(url)
    mocker.with_method(method)
    for name, values in params.items():
        for value in values if isinstance(values, list) else [values]:
            mocker.with_request_param(name, value)
    return mocker


def _posted(route: respx.Route) -> list[tuple[str, str | None, dict | bytes]]:
    request = route.calls.last.request
    parts = decode_multipart_mixed(request.content, request.headers["Content-Type"])
    posted = []
    for part in parts:
        disposition = part.headers["Content-Disposition"]
        uri = disposition.split('filename="')[1].split('"')[0]
        category = "metadata" if "category=metadata" in disposition else None
        body = json.loads(part.content) if category else part.content
        posted.append((uri, category, body))
    return posted


def _not_found(uri: str) -> dict:
    return {
        "errorResponse": {
            "statusCode": 404,
            "status": "Not Found",
            "messageCode": "RESTAPI-NODOCUMENT",
            "message": "RESTAPI-NODOCUMENT: (err:FOER0000) Resource or document "
            f"does not exist:  category: metadata message: {uri}",
        },
    }


def _deadlock_response() -> httpx.Response:
    return httpx.Response(
        503,
        json={
            "errorResponse": {
                "statusCode": 503,
                "status": "Retryable Error",
                "messageCode": "XDMP-DEADLOCK",
                "message": "XDMP-DEADLOCK: Deadlock detected locking Documents /a.xml",
            },
        },
    )
