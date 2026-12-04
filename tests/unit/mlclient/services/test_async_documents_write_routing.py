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
    BinaryDocument,
    JSONDocument,
    Metadata,
    MetadataDocument,
    Permission,
    TextDocument,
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
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("POST")
    post = ml_mocker.with_post_side_effect(ml_doc_mocker.post_documents_side_effect)
    doc = XMLDocument(b"<root/>", "/a.xml", metadata=COMPLETE_METADATA)

    await ml.documents.write(doc)

    assert _posted(post) == [
        ("/a.xml", "metadata", COMPLETE_METADATA.to_json()),
        ("/a.xml", None, b"<root/>"),
    ]


@pytest.mark.asyncio
@respx.mock
async def test_write_puts_the_content_of_a_document_without_metadata(ml):
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PUT")
    ml_mocker.with_request_param("uri", "/a.xml")
    ml_mocker.with_response_code(201)
    ml_mocker.with_empty_response_body()
    put = ml_mocker.mock_response()

    await ml.documents.write(XMLDocument(b"<root/>", "/a.xml"))

    request = put.calls.last.request
    assert request.content == b"<root/>"
    assert request.headers["Content-Type"] == "application/xml"


@pytest.mark.asyncio
@respx.mock
async def test_write_puts_categories_the_put_takes_as_parameters(ml):
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PUT")
    ml_mocker.with_request_param("uri", "/a.xml")
    ml_mocker.with_request_param("collection", "c1")
    ml_mocker.with_request_param("collection", "c2")
    ml_mocker.with_request_param("quality", "2")
    ml_mocker.with_request_param("value:k", "v")
    ml_mocker.with_response_code(201)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    metadata = Metadata(collections=["c1", "c2"], quality=2, metadata_values={"k": "v"})

    await ml.documents.write(XMLDocument(b"<root/>", "/a.xml", metadata=metadata))


@pytest.mark.asyncio
@respx.mock
async def test_write_merges_permissions_with_stored_metadata_in_own_transaction(ml):
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url(TRANSACTIONS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("timeLimit", "3600")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", f"/v1/transactions/{TXID}")
    ml_mocker.with_empty_response_body()
    create = ml_mocker.mock_response()
    ml_mocker.with_url(f"{TRANSACTIONS_URL}/{TXID}")
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("result", "commit")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    commit = ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("GET")
    ml_mocker.with_request_param("category", "metadata")
    ml_mocker.with_request_param("format", "json")
    ml_mocker.with_request_param("uri", "/a.xml")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_body(STORED_METADATA)
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("txid", TXID)
    post = ml_mocker.with_post_side_effect(ml_doc_mocker.post_documents_side_effect)
    metadata = Metadata(permissions=[Permission("app-reader", {Permission.READ})])

    await ml.documents.write(XMLDocument(b"<root/>", "/a.xml", metadata=metadata))

    assert dict(create.calls.last.request.url.params) == {"timeLimit": "3600"}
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
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url(TRANSACTIONS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("timeLimit", "3600")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", f"/v1/transactions/{TXID}")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(f"{TRANSACTIONS_URL}/{TXID}")
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("result", "commit")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("GET")
    ml_mocker.with_request_param("category", "metadata")
    ml_mocker.with_request_param("format", "json")
    ml_mocker.with_request_param("uri", "/a.xml")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_response_code(404)
    ml_mocker.with_response_body(_not_found("/a.xml"))
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("txid", TXID)
    post = ml_mocker.with_post_side_effect(ml_doc_mocker.post_documents_side_effect)
    metadata = Metadata(properties={"p": "v"})

    await ml.documents.write(XMLDocument(b"<root/>", "/a.xml", metadata=metadata))

    assert _posted(post)[0] == ("/a.xml", "metadata", {"properties": {"p": "v"}})


@pytest.mark.asyncio
@respx.mock
async def test_write_reads_the_stored_metadata_of_many_documents_in_one_request(ml):
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url(TRANSACTIONS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("timeLimit", "3600")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", f"/v1/transactions/{TXID}")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(f"{TRANSACTIONS_URL}/{TXID}")
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("result", "commit")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("GET")
    ml_mocker.with_request_param("uri", "/a.xml")
    ml_mocker.with_request_param("uri", "/b.xml")
    ml_mocker.with_request_param("txid", TXID)
    mocker = ml_mocker
    mocker.with_request_param("category", "metadata")
    mocker.with_request_param("format", "json")
    mocker.with_response_code(200)
    mocker.with_response_documents_body_part(
        test_data.doc_metadata_body_part("/a.xml", MetadataSpec(quality=7)),
    )
    mocker.mock_get()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("txid", TXID)
    post = ml_mocker.with_post_side_effect(ml_doc_mocker.post_documents_side_effect)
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
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url(TRANSACTIONS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("timeLimit", "3600")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", f"/v1/transactions/{TXID}")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(f"{TRANSACTIONS_URL}/{TXID}")
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("result", "rollback")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("GET")
    ml_mocker.with_request_param("category", "metadata")
    ml_mocker.with_request_param("format", "json")
    ml_mocker.with_request_param("uri", "/a.xml")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_response_code(400)
    ml_mocker.with_response_body(ERROR_BODY)
    ml_mocker.mock_response()
    metadata = Metadata(properties={"p": "v"})

    with pytest.raises(MarkLogicError, match="XDMP-BAD"):
        await ml.documents.write(XMLDocument(b"<root/>", "/a.xml", metadata=metadata))


@pytest.mark.asyncio
@respx.mock
async def test_write_merges_a_temporal_document_without_metadata(ml):
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url(TRANSACTIONS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("timeLimit", "3600")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", f"/v1/transactions/{TXID}")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(f"{TRANSACTIONS_URL}/{TXID}")
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("result", "commit")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("GET")
    ml_mocker.with_request_param("category", "metadata")
    ml_mocker.with_request_param("format", "json")
    ml_mocker.with_request_param("uri", "/a.xml")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_body(STORED_METADATA)
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_request_param("temporal-collection", "tc")
    post = ml_mocker.with_post_side_effect(ml_doc_mocker.post_documents_side_effect)

    await ml.documents.write(
        XMLDocument(b"<root/>", "/a.xml"),
        temporal_collection="tc",
    )

    assert _posted(post)[0] == ("/a.xml", "metadata", STORED_METADATA)


@pytest.mark.asyncio
@respx.mock
async def test_write_empties_collections_of_a_metadata_document_after_the_post(ml):
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url(TRANSACTIONS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("timeLimit", "3600")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", f"/v1/transactions/{TXID}")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(f"{TRANSACTIONS_URL}/{TXID}")
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("result", "commit")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("GET")
    ml_mocker.with_request_param("category", "metadata")
    ml_mocker.with_request_param("format", "json")
    ml_mocker.with_request_param("uri", "/a.xml")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_body(STORED_METADATA)
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("txid", TXID)
    post = ml_mocker.with_post_side_effect(ml_doc_mocker.post_documents_side_effect)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("DELETE")
    ml_mocker.with_request_param("uri", "/a.xml")
    ml_mocker.with_request_param("category", "collections")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    delete = ml_mocker.mock_response()

    await ml.documents.write(MetadataDocument("/a.xml", Metadata(collections=[])))

    assert _posted(post) == [
        ("/a.xml", "metadata", {**STORED_METADATA, "collections": []}),
    ]
    assert delete.call_count == 1


@pytest.mark.asyncio
@respx.mock
async def test_write_puts_the_given_categories_of_a_metadata_document(ml):
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PUT")
    ml_mocker.with_request_param("uri", "/a.xml")
    ml_mocker.with_request_param("category", "collections")
    ml_mocker.with_request_param("category", "permissions")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    put = ml_mocker.mock_response()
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
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PATCH")
    ml_mocker.with_request_param("uri", "/a.xml")
    ml_mocker.with_request_param("category", "metadata")
    ml_mocker.with_request_param("temporal-collection", "tc")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    patch = ml_mocker.mock_response()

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
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url(TRANSACTIONS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("timeLimit", "3600")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", f"/v1/transactions/{TXID}")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(f"{TRANSACTIONS_URL}/{TXID}")
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("result", "commit")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("GET")
    ml_mocker.with_request_param("category", "metadata")
    ml_mocker.with_request_param("format", "json")
    ml_mocker.with_request_param("uri", "/a.xml")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_body(STORED_METADATA)
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("txid", TXID)
    post = ml_mocker.with_post_side_effect(ml_doc_mocker.post_documents_side_effect)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("DELETE")
    ml_mocker.with_request_param("uri", "/a.xml")
    ml_mocker.with_request_param("category", "properties")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    delete = ml_mocker.mock_response()

    await ml.documents.write(
        XMLDocument(b"<root/>", "/a.xml", metadata=Metadata(properties={})),
    )

    assert _posted(post)[0][2] == {**STORED_METADATA, "properties": {}}
    assert delete.call_count == 1
    assert [call.request.method for call in respx.calls][-3:-1] == ["POST", "DELETE"]


@pytest.mark.asyncio
@respx.mock
async def test_write_patches_empty_properties_of_a_temporal_document(ml):
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url(TRANSACTIONS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("timeLimit", "3600")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", f"/v1/transactions/{TXID}")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(f"{TRANSACTIONS_URL}/{TXID}")
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("result", "commit")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("GET")
    ml_mocker.with_request_param("category", "metadata")
    ml_mocker.with_request_param("format", "json")
    ml_mocker.with_request_param("uri", "/a.xml")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_body(STORED_METADATA)
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_request_param("temporal-collection", "tc")
    ml_mocker.with_post_side_effect(ml_doc_mocker.post_documents_side_effect)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PATCH")
    ml_mocker.with_request_param("uri", "/a.xml")
    ml_mocker.with_request_param("category", "metadata")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_request_param("temporal-collection", "tc")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    patch = ml_mocker.mock_response()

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
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url(TRANSACTIONS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("timeLimit", "3600")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", f"/v1/transactions/{TXID}")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(f"{TRANSACTIONS_URL}/{TXID}")
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("result", "commit")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("GET")
    ml_mocker.with_request_param("category", "metadata")
    ml_mocker.with_request_param("format", "json")
    ml_mocker.with_request_param("uri", "/b.xml")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_body(STORED_METADATA)
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("txid", TXID)
    post = ml_mocker.with_post_side_effect(ml_doc_mocker.post_documents_side_effect)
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
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url(TRANSACTIONS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("timeLimit", "3600")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", f"/v1/transactions/{TXID}")
    ml_mocker.with_empty_response_body()
    _ = ml_mocker.mock_response()
    ml_mocker.with_url(f"{TRANSACTIONS_URL}/{TXID}")
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("result", "commit")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    commit = ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("txid", TXID)
    post = ml_mocker.with_post_side_effect(ml_doc_mocker.post_documents_side_effect)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PUT")
    ml_mocker.with_request_param("uri", "/b.xml")
    ml_mocker.with_request_param("quality", "1")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_response_code(201)
    ml_mocker.with_empty_response_body()
    put = ml_mocker.mock_response()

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
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url(TRANSACTIONS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("timeLimit", "3600")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", f"/v1/transactions/{TXID}")
    ml_mocker.with_empty_response_body()
    create = ml_mocker.mock_response()
    ml_mocker.with_url(f"{TRANSACTIONS_URL}/{TXID}")
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("result", "commit")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    commit = ml_mocker.mock_response()
    ml_mocker.with_url(f"{TRANSACTIONS_URL}/{TXID}")
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("result", "rollback")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_post_side_effect(ml_doc_mocker.post_documents_side_effect)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PUT")
    ml_mocker.with_request_param("uri", "/b.xml")
    ml_mocker.with_request_param("quality", "1")
    ml_mocker.with_request_param("txid", TXID)
    put = ml_mocker.with_put_side_effect([_deadlock_response(), httpx.Response(201)])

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
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("GET")
    ml_mocker.with_request_param("category", "metadata")
    ml_mocker.with_request_param("format", "json")
    ml_mocker.with_request_param("uri", "/a.xml")
    ml_mocker.with_request_param("txid", "caller")
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_body(STORED_METADATA)
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("txid", "caller")
    ml_mocker.with_post_side_effect(ml_doc_mocker.post_documents_side_effect)
    metadata = Metadata(properties={"p": "v"})

    await ml.documents.write(
        XMLDocument(b"<root/>", "/a.xml", metadata=metadata),
        txid="caller",
    )


@pytest.mark.asyncio
@respx.mock
async def test_write_rolls_back_its_own_transaction_on_failure(ml):
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url(TRANSACTIONS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("timeLimit", "3600")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", f"/v1/transactions/{TXID}")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(f"{TRANSACTIONS_URL}/{TXID}")
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("result", "rollback")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    rollback = ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("GET")
    ml_mocker.with_request_param("category", "metadata")
    ml_mocker.with_request_param("format", "json")
    ml_mocker.with_request_param("uri", "/a.xml")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_body(STORED_METADATA)
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_response_code(400)
    ml_mocker.with_response_body(ERROR_BODY)
    ml_mocker.mock_response()
    metadata = Metadata(properties={"p": "v"})

    with pytest.raises(MarkLogicError, match="XDMP-BAD"):
        await ml.documents.write(XMLDocument(b"<root/>", "/a.xml", metadata=metadata))

    assert rollback.call_count == 1


@pytest.mark.asyncio
@respx.mock
async def test_write_with_metadata_reset_ok_posts_empty_categories_as_omitted(ml):
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("POST")
    post = ml_mocker.with_post_side_effect(ml_doc_mocker.post_documents_side_effect)
    metadata = Metadata(collections=[], quality=2)

    await ml.documents.write(
        JSONDocument({"a": 1}, "/a.json", metadata=metadata),
        metadata_reset_ok=True,
    )

    assert _posted(post)[0] == ("/a.json", "metadata", {"quality": 2})


@pytest.mark.asyncio
@respx.mock
async def test_write_retries_its_own_transaction_after_a_deadlock(ml):
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url(TRANSACTIONS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("timeLimit", "3600")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", f"/v1/transactions/{TXID}")
    ml_mocker.with_empty_response_body()
    create = ml_mocker.mock_response()
    ml_mocker.with_url(f"{TRANSACTIONS_URL}/{TXID}")
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("result", "commit")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    commit = ml_mocker.mock_response()
    ml_mocker.with_url(f"{TRANSACTIONS_URL}/{TXID}")
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("result", "rollback")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    rollback = ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("GET")
    ml_mocker.with_request_param("category", "metadata")
    ml_mocker.with_request_param("format", "json")
    ml_mocker.with_request_param("uri", "/a.xml")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_body(STORED_METADATA)
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("txid", TXID)
    post = ml_mocker.with_post_side_effect(
        [_deadlock_response(), ml_doc_mocker.post_documents_side_effect],
    )
    metadata = Metadata(properties={"p": "v"})

    await ml.documents.write(XMLDocument(b"<root/>", "/a.xml", metadata=metadata))

    assert (create.call_count, rollback.call_count, commit.call_count) == (2, 1, 1)
    assert post.call_count == 2


@pytest.mark.asyncio
@respx.mock
async def test_write_raises_a_deadlock_repeated_on_every_attempt(ml):
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url(TRANSACTIONS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("timeLimit", "3600")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", f"/v1/transactions/{TXID}")
    ml_mocker.with_empty_response_body()
    create = ml_mocker.mock_response()
    ml_mocker.with_url(f"{TRANSACTIONS_URL}/{TXID}")
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("result", "rollback")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("GET")
    ml_mocker.with_request_param("category", "metadata")
    ml_mocker.with_request_param("format", "json")
    ml_mocker.with_request_param("uri", "/a.xml")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_body(STORED_METADATA)
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_post_side_effect(lambda _: _deadlock_response())
    metadata = Metadata(properties={"p": "v"})

    with pytest.raises(MarkLogicError, match="XDMP-DEADLOCK"):
        await ml.documents.write(XMLDocument(b"<root/>", "/a.xml", metadata=metadata))

    assert create.call_count == 3


@pytest.mark.asyncio
@respx.mock
async def test_write_in_caller_transaction_raises_a_deadlock(ml):
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("GET")
    ml_mocker.with_request_param("category", "metadata")
    ml_mocker.with_request_param("format", "json")
    ml_mocker.with_request_param("uri", "/a.xml")
    ml_mocker.with_request_param("txid", "caller")
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_body(STORED_METADATA)
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("txid", "caller")
    post = ml_mocker.with_post_side_effect(lambda _: _deadlock_response())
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
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url(TRANSACTIONS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("timeLimit", "3600")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", f"/v1/transactions/{TXID}")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(f"{TRANSACTIONS_URL}/{TXID}")
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("result", "commit")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("GET")
    ml_mocker.with_request_param("category", "metadata")
    ml_mocker.with_request_param("format", "json")
    ml_mocker.with_request_param("uri", "/a.xml")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_body(
        {**STORED_METADATA, "collections": ["stored-c", "tc", "/a.xml", "latest"]},
    )
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_request_param("temporal-collection", "tc")
    ml_mocker.with_post_side_effect(ml_doc_mocker.post_documents_side_effect)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("PATCH")
    ml_mocker.with_request_param("uri", "/a.xml")
    ml_mocker.with_request_param("category", "metadata")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_request_param("temporal-collection", "tc")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    patch = ml_mocker.mock_response()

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
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url(TRANSACTIONS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("timeLimit", "3600")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", f"/v1/transactions/{TXID}")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(f"{TRANSACTIONS_URL}/{TXID}")
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("result", "commit")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("GET")
    ml_mocker.with_request_param("category", "metadata")
    ml_mocker.with_request_param("format", "json")
    ml_mocker.with_request_param("uri", "/a.xml")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_response_code(404)
    ml_mocker.with_response_body(_not_found("/a.xml"))
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_request_param("temporal-collection", "tc")
    ml_mocker.with_post_side_effect(ml_doc_mocker.post_documents_side_effect)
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
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url(TRANSACTIONS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("timeLimit", "3600")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", f"/v1/transactions/{TXID}")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(f"{TRANSACTIONS_URL}/{TXID}")
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("result", "commit")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("GET")
    ml_mocker.with_request_param("category", "metadata")
    ml_mocker.with_request_param("format", "json")
    ml_mocker.with_request_param("uri", "/b.xml")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_body(STORED_METADATA)
    ml_mocker.mock_response()
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("POST")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_post_side_effect(ml_doc_mocker.post_documents_side_effect)
    ml_mocker.with_url(DOCUMENTS_URL)
    ml_mocker.with_method("DELETE")
    ml_mocker.with_request_param("uri", "/b.xml")
    ml_mocker.with_request_param("category", "properties")
    ml_mocker.with_request_param("txid", TXID)
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()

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


@pytest.mark.asyncio
@pytest.mark.parametrize("metadata", [None, Metadata(collections=["c"])])
@pytest.mark.parametrize("metadata_reset_ok", [False, True])
@pytest.mark.parametrize(
    "document",
    [
        XMLDocument(b"<root/>", "/no-extension"),
        JSONDocument({"answer": 42}, "/no-extension"),
        BinaryDocument(b"<root/>", "/no-extension"),
        TextDocument("hello", "/no-extension"),
    ],
)
@respx.mock
async def test_write_preserves_the_document_type_without_a_uri_extension(
    ml,
    document,
    metadata,
    metadata_reset_ok,
):
    document = document.copy(metadata=metadata)
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url(DOCUMENTS_URL)
    if metadata_reset_ok:
        route = mocker.with_post_side_effect(ml_doc_mocker.post_documents_side_effect)
    else:
        mocker.with_request_param("uri", document.uri)
        if metadata is not None:
            mocker.with_request_param("collection", "c")
        mocker.with_response_code(201)
        mocker.with_empty_response_body()
        route = mocker.mock_put()

    await ml.documents.write(document, metadata_reset_ok=metadata_reset_ok)

    assert route.call_count == 1
    request = route.calls.last.request
    if metadata_reset_ok:
        parts = decode_multipart_mixed(request.content, request.headers["Content-Type"])
        content, content_type = parts[-1].content, parts[-1].headers["Content-Type"]
    else:
        content, content_type = request.content, request.headers["Content-Type"]
    assert content == document.content_bytes
    assert (
        content_type
        == {
            "xml": "application/xml",
            "json": "application/json",
            "text": "text/plain",
            "binary": "application/octet-stream",
        }[document.doc_type.value]
    )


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
