from __future__ import annotations

import httpx
import pytest
import pytest_asyncio
import respx

from mlclient import AsyncMLClient
from mlclient.exceptions import MarkLogicError, WrongParametersError
from mlclient.models import (
    BinaryDocument,
    JSONDocument,
    MetadataDocument,
    TextDocument,
    XMLDocument,
)
from mlclient.multipart import decode_multipart_mixed
from tests.utils.ml_mockers import MLRespXMocker

NAME = "mlclient-echo"
URL = f"http://localhost:8000/v1/resources/{NAME}"
JSON_CONTENT_TYPE = "application/json; charset=UTF-8"
NOT_INSTALLED_ERROR = (
    b'{"errorResponse":{"statusCode":500, "status":"Internal Server Error", '
    b'"messageCode":"INTERNAL ERROR", "message":"RESTAPI-INVALIDREQ: '
    b"(err:FOER0000) Invalid request:  reason: Extension mlclient-echo or a "
    b"dependency does not exist: XDMP-MODNOTFOUND: (err:XQST0059) Module "
    b"/marklogic.rest.resource/mlclient-echo/assets/resource.xqy not found . "
    b'See the MarkLogic server error log for further detail."}}'
)


class CustomMetadataDocument(MetadataDocument):
    """An application's metadata-only document subclass."""


@pytest_asyncio.fixture
async def ml() -> AsyncMLClient:
    async with AsyncMLClient() as client:
        yield client


# --- parameters ---


@pytest.mark.asyncio
@respx.mock
async def test_get_sends_params_with_the_rs_prefix(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_request_param("rs:a", "x")
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    ml_mocker.with_response_body(b'{"method":"get", "params":{"a":"x"}}')
    ml_mocker.mock_get()

    result = await ml.resources.get(NAME, {"a": "x"})

    assert result == {"method": "get", "params": {"a": "x"}}


@pytest.mark.asyncio
@respx.mock
async def test_get_keeps_params_already_prefixed(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    ml_mocker.with_response_body(b'{"method":"get", "params":{"a":"x"}}')
    route = ml_mocker.mock_get()

    await ml.resources.get(NAME, {"rs:a": "x"})

    assert route.calls.last.request.url.params.multi_items() == [("rs:a", "x")]


@pytest.mark.asyncio
@respx.mock
async def test_get_repeats_list_params(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    ml_mocker.with_response_body(b'{"method":"get", "params":{"a":["x", "y"]}}')
    route = ml_mocker.mock_get()

    result = await ml.resources.get(NAME, {"a": ["x", "y"]})

    assert route.calls.last.request.url.params.multi_items() == [
        ("rs:a", "x"),
        ("rs:a", "y"),
    ]
    assert result == {"method": "get", "params": {"a": ["x", "y"]}}


@pytest.mark.asyncio
@respx.mock
async def test_get_serializes_booleans_and_numbers(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    ml_mocker.with_response_body(
        b'{"method":"get", "params":{"n":"3", "flag":"true", "off":"false"}}',
    )
    route = ml_mocker.mock_get()

    await ml.resources.get(NAME, {"flag": True, "off": False, "n": 3})

    assert route.calls.last.request.url.params.multi_items() == [
        ("rs:flag", "true"),
        ("rs:off", "false"),
        ("rs:n", "3"),
    ]


@pytest.mark.asyncio
@respx.mock
async def test_get_without_params(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    ml_mocker.with_response_body(b'{"method":"get", "params":{}}')
    route = ml_mocker.mock_get()

    result = await ml.resources.get(NAME)

    assert route.calls.last.request.url.params.multi_items() == []
    assert result == {"method": "get", "params": {}}


@pytest.mark.asyncio
async def test_blank_name_is_rejected_before_any_request(ml):
    with (
        MLRespXMocker().router as router,
        pytest.raises(WrongParametersError) as err,
    ):
        await ml.resources.get(" ")

    assert str(err.value) == "No resource name provided for /v1/resources/{name}!"
    assert router.calls.call_count == 0


# --- results ---


@pytest.mark.asyncio
@respx.mock
async def test_get_parses_an_xml_result(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", "application/xml; charset=UTF-8")
    ml_mocker.with_response_body(
        b'<?xml version="1.0" encoding="UTF-8"?>\n<report year="2026"/>',
    )
    ml_mocker.mock_get()

    result = await ml.resources.get(NAME)

    assert result.getroot().tag == "report"
    assert result.getroot().attrib == {"year": "2026"}


@pytest.mark.asyncio
@respx.mock
async def test_get_parses_a_multipart_result_into_a_list(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_body_part(None, '{"k":1}', "application/json")
    ml_mocker.with_response_body_part(None, "hi", "text/plain")
    ml_mocker.mock_get()

    result = await ml.resources.get(NAME)

    assert result == [{"k": 1}, "hi"]


@pytest.mark.asyncio
@respx.mock
async def test_delete_with_empty_result(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_request_param("rs:uri", "/a.json")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_delete()

    result = await ml.resources.delete(NAME, {"uri": "/a.json"})

    assert result == []


# --- bodies ---


@pytest.mark.asyncio
@respx.mock
async def test_post_without_body(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    ml_mocker.with_response_body(b'{"method":"post", "input-count":1}')
    route = ml_mocker.mock_post()

    result = await ml.resources.post(NAME)

    assert route.calls.last.request.content == b""
    assert "content-type" not in route.calls.last.request.headers
    assert result == {"method": "post", "input-count": 1}


@pytest.mark.asyncio
@respx.mock
async def test_post_sends_a_dict_as_json(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_request_param("rs:a", "x")
    ml_mocker.with_request_content_type("application/json")
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    ml_mocker.with_response_body(
        b'{"method":"post", "input-types":["application/json"]}',
    )
    route = ml_mocker.mock_post()

    result = await ml.resources.post(NAME, {"k": 1}, {"a": "x"})

    assert route.calls.last.request.content == b'{"k": 1}'
    assert result == {"method": "post", "input-types": ["application/json"]}


@pytest.mark.asyncio
@respx.mock
async def test_post_sends_a_list_as_json(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_request_content_type("application/json")
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    ml_mocker.with_response_body(
        b'{"method":"post", "input-types":["application/json"]}',
    )
    route = ml_mocker.mock_post()

    await ml.resources.post(NAME, [1, {"k": 2}])

    assert route.calls.last.request.content == b'[1, {"k": 2}]'


@pytest.mark.asyncio
@respx.mock
async def test_post_sends_an_empty_list_as_json(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_request_content_type("application/json")
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    ml_mocker.with_response_body(
        b'{"method":"post", "input-types":["application/json"]}',
    )
    route = ml_mocker.mock_post()

    await ml.resources.post(NAME, [])

    assert route.calls.last.request.content == b"[]"


@pytest.mark.asyncio
@respx.mock
async def test_post_sends_a_str_with_its_content_type(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_request_content_type("application/xml")
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    ml_mocker.with_response_body(
        b'{"method":"post", "input-types":["application/xml"]}',
    )
    route = ml_mocker.mock_post()

    await ml.resources.post(NAME, "<a/>", content_type="application/xml")

    assert route.calls.last.request.content == b"<a/>"


@pytest.mark.asyncio
@respx.mock
async def test_post_sends_bytes_with_their_content_type(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_request_content_type("application/octet-stream")
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    ml_mocker.with_response_body(
        b'{"method":"post", "input-types":["application/octet-stream"]}',
    )
    route = ml_mocker.mock_post()

    await ml.resources.post(NAME, b"\x00\x01", content_type="application/octet-stream")

    assert route.calls.last.request.content == b"\x00\x01"


@pytest.mark.parametrize(
    ("body", "media_type"),
    [
        ("<a/>", "application/xml"),
        (b"<a/>", "application/xml"),
        ('{"k":1}', "application/json"),
        (b'{"k":1}', "application/json"),
        ("hello", "text/plain"),
        (b"\x00\xff", "application/octet-stream"),
        ("", "text/plain"),
        (b"", "application/octet-stream"),
    ],
)
@pytest.mark.asyncio
@respx.mock
async def test_body_type_is_inferred_without_changing_content(ml, body, media_type):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    ml_mocker.with_response_body(b"{}")
    route = ml_mocker.mock_post()
    await ml.resources.post(NAME, body)
    sent = route.calls.last.request
    assert sent.headers["Content-Type"] == media_type
    assert sent.content == (body.encode() if isinstance(body, str) else body)


@pytest.mark.asyncio
async def test_post_unsupported_body_is_rejected(ml):
    with pytest.raises(WrongParametersError) as err:
        await ml.resources.post(NAME, 42)

    assert str(err.value) == "The body must be a dict, list, str or bytes, got int"


@pytest.mark.asyncio
async def test_post_list_mixing_documents_and_json_values_is_rejected(ml):
    with pytest.raises(WrongParametersError) as err:
        await ml.resources.post(NAME, [JSONDocument({"k": 1}, "/a.json"), {"k": 2}])

    assert str(err.value) == "A list body must hold only Documents or only JSON values!"


@pytest.mark.parametrize(
    ("document", "content_type", "content"),
    [
        (JSONDocument({"k": 1}, "/a.json"), "application/json", b'{"k": 1}'),
        (XMLDocument("<a/>", "/a.xml"), "application/xml", b"<a/>"),
        (TextDocument("hi", "/a.txt"), "text/plain", b"hi"),
        (BinaryDocument(b"\x00", "/a.png"), "image/png", b"\x00"),
    ],
)
@pytest.mark.asyncio
@respx.mock
async def test_post_sends_a_document_with_the_content_type_of_its_uri(
    ml,
    document,
    content_type,
    content,
):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_request_content_type(content_type)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    ml_mocker.with_response_body(b'{"method":"post", "input-count":1}')
    route = ml_mocker.mock_post()

    await ml.resources.post(NAME, document)

    assert route.calls.last.request.content == content


@pytest.mark.parametrize(
    ("document", "content_type"),
    [
        (JSONDocument({"k": 1}), "application/json"),
        (XMLDocument("<a/>"), "application/xml"),
        (TextDocument("hi", "/a.unknown-extension"), "text/plain"),
        (BinaryDocument(b"\x00"), "application/octet-stream"),
    ],
)
@pytest.mark.asyncio
@respx.mock
async def test_post_sends_a_document_without_a_known_uri_by_document_type(
    ml,
    document,
    content_type,
):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_request_content_type(content_type)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    ml_mocker.with_response_body(b'{"method":"post", "input-count":1}')
    ml_mocker.mock_post()

    assert await ml.resources.post(NAME, document) == {
        "method": "post",
        "input-count": 1,
    }


@pytest.mark.asyncio
@respx.mock
async def test_post_accepts_a_document_subclass(ml):
    class ProductDocument(JSONDocument):
        """A domain document inheriting its JSON content implementation."""

    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    ml_mocker.with_response_body(b'{"method":"post"}')
    route = ml_mocker.mock_post()

    result = await ml.resources.post(NAME, ProductDocument({"k": 1}))

    assert route.calls.last.request.content == b'{"k": 1}'
    assert route.calls.last.request.headers["Content-Type"] == "application/json"
    assert result == {"method": "post"}


@pytest.mark.asyncio
@respx.mock
async def test_post_sends_documents_as_multipart(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    ml_mocker.with_response_body(
        b'{"method":"post", "input-count":2, '
        b'"input-types":["application/json", "application/xml"]}',
    )
    route = ml_mocker.mock_post()

    await ml.resources.post(
        NAME,
        [JSONDocument({"k": 1}, "/a.json"), XMLDocument("<a/>")],
    )

    request = route.calls.last.request
    parts = decode_multipart_mixed(request.content, request.headers["Content-Type"])
    assert request.headers["Content-Type"].startswith("multipart/mixed; boundary=")
    assert [(part.headers, part.content) for part in parts] == [
        ({"Content-Type": "application/json"}, b'{"k": 1}'),
        ({"Content-Type": "application/xml"}, b"<a/>"),
    ]


@pytest.mark.asyncio
async def test_post_document_with_content_type_is_rejected(ml):
    with pytest.raises(WrongParametersError) as err:
        await ml.resources.post(NAME, TextDocument("hi"), content_type="text/plain")

    expected = "A Document body carries its own content type; omit content_type!"
    assert str(err.value) == expected


@pytest.mark.asyncio
@pytest.mark.parametrize("metadata_type", [MetadataDocument, CustomMetadataDocument])
async def test_post_metadata_document_is_rejected(ml, metadata_type):
    with pytest.raises(WrongParametersError) as err:
        await ml.resources.post(NAME, [metadata_type("/a.json", '{"quality": 1}')])

    expected = "A MetadataDocument has no content to send to a resource extension!"
    assert str(err.value) == expected


@pytest.mark.asyncio
@respx.mock
async def test_put_sends_a_dict_as_json(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_request_param("rs:a", "x")
    ml_mocker.with_request_content_type("application/json")
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    ml_mocker.with_response_body(
        b'{"method":"put", "input-types":["application/json"]}',
    )
    route = ml_mocker.mock_put()

    result = await ml.resources.put(NAME, {"k": 1}, {"a": "x"})

    assert route.calls.last.request.content == b'{"k": 1}'
    assert result == {"method": "put", "input-types": ["application/json"]}


@pytest.mark.asyncio
@respx.mock
async def test_put_sends_documents_as_multipart(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    ml_mocker.with_response_body(b'{"method":"put", "input-count":2}')
    route = ml_mocker.mock_put()

    await ml.resources.put(NAME, [TextDocument("a"), TextDocument("b")])

    request = route.calls.last.request
    parts = decode_multipart_mixed(request.content, request.headers["Content-Type"])
    assert [part.content for part in parts] == [b"a", b"b"]


# --- response format ---


@pytest.mark.asyncio
@respx.mock
@pytest.mark.parametrize("method", ["get", "post", "put", "delete"])
async def test_format_is_sent_as_the_accept_header(ml, method):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    ml_mocker.with_response_body(b'{"method":"%s"}' % method.encode())
    ml_mocker.with_method(method.upper())
    route = ml_mocker.mock_response()

    await getattr(ml.resources, method)(NAME, accept="xml")

    assert route.calls.last.request.headers["Accept"] == "application/xml"


@pytest.mark.asyncio
@respx.mock
async def test_get_parses_a_csv_result(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_request_header("Accept", "text/csv")
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", "text/csv; charset=UTF-8")
    ml_mocker.with_response_body(b"a,b\n1,2")
    ml_mocker.mock_get()

    assert await ml.resources.get(NAME, accept="csv") == "a,b\n1,2"


@pytest.mark.asyncio
@respx.mock
@pytest.mark.parametrize("method", ["get", "post", "put", "delete"])
@pytest.mark.parametrize(
    ("accept", "expected"),
    [
        ("JSON", "application/json"),
        ("html", "text/html"),
        ("text", "text/plain"),
        ("application/vnd.catalog+json", "application/vnd.catalog+json"),
        ("text/csv;q=0.9, */*;q=0.1", "text/csv;q=0.9, */*;q=0.1"),
    ],
)
async def test_accept_supports_short_names_and_full_headers(
    ml,
    method,
    accept,
    expected,
):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    ml_mocker.with_response_body(b'{"ok":true}')
    ml_mocker.with_method(method.upper())
    route = ml_mocker.mock_response()
    await getattr(ml.resources, method)(NAME, accept=accept)
    assert route.calls.last.request.headers["Accept"] == expected


# --- database and transaction scope ---


@pytest.mark.asyncio
@respx.mock
async def test_get_with_scope_kwargs(ml):
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url(URL)
    mocker.with_request_param("database", "request-db")
    mocker.with_request_param("txid", "request-tx")
    mocker.with_response_code(200)
    mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    mocker.with_response_body(b'{"method":"get", "params":{}}')
    mocker.mock_get()

    result = await ml.resources.get(NAME, database="request-db", txid="request-tx")

    assert result == {"method": "get", "params": {}}


@pytest.mark.asyncio
@respx.mock
async def test_post_inherits_service_scope(ml):
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url(URL)
    mocker.with_request_param("database", "service-db")
    mocker.with_request_param("txid", "service-tx")
    mocker.with_response_code(200)
    mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    mocker.with_response_body(b'{"method":"post", "input-count":1}')
    mocker.mock_post()

    result = await ml.resources(database="service-db", txid="service-tx").post(NAME)

    assert result == {"method": "post", "input-count": 1}


@pytest.mark.asyncio
@respx.mock
async def test_put_scope_kwargs_override_service_scope(ml):
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url(URL)
    mocker.with_request_param("database", "request-db")
    mocker.with_request_param("txid", "request-tx")
    mocker.with_request_content_type("application/json")
    mocker.with_response_code(200)
    mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    mocker.with_response_body(b'{"method":"put", "input-count":1}')
    mocker.mock_put()

    result = await ml.resources(database="service-db", txid="service-tx").put(
        NAME,
        {"k": 1},
        database="request-db",
        txid="request-tx",
    )

    assert result == {"method": "put", "input-count": 1}


@pytest.mark.asyncio
@respx.mock
async def test_delete_scope_kwargs_clear_service_database(ml):
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url(URL)
    mocker.with_request_param("txid", "service-tx")
    mocker.with_response_code(200)
    mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    mocker.with_response_body(b'{"method":"delete", "params":{}}')
    mocker.mock_delete()

    result = await ml.resources(database="service-db", txid="service-tx").delete(
        NAME,
        database=None,
    )

    assert result == {"method": "delete", "params": {}}


@pytest.mark.asyncio
@respx.mock
async def test_get_scope_kwargs_clear_service_transaction(ml):
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url(URL)
    mocker.with_request_param("database", "service-db")
    mocker.with_response_code(200)
    mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    mocker.with_response_body(b'{"method":"get", "params":{}}')
    mocker.mock_get()

    result = await ml.resources(database="service-db", txid="service-tx").get(
        NAME,
        txid=None,
    )

    assert result == {"method": "get", "params": {}}


@pytest.mark.asyncio
@respx.mock
async def test_overriding_scope_on_service_copy_preserves_original_scope(ml):
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url(URL)
    mocker.with_request_param("database", "catalog")
    mocker.with_request_param("txid", "tx-2")
    mocker.with_response_code(200)
    mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    mocker.with_response_body(b'{"method":"get", "params":{}}')
    mocker.mock_get()
    mocker.with_url(URL)
    mocker.with_request_param("database", "catalog")
    mocker.with_request_param("txid", "tx-1")
    mocker.with_response_code(200)
    mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    mocker.with_response_body(b'{"method":"get", "params":{}}')
    mocker.mock_get()

    original_service = ml.resources(database="catalog", txid="tx-1")
    overridden_scope_service = original_service(txid="tx-2")
    await overridden_scope_service.get(NAME)
    await original_service.get(NAME)


# --- timeout ---


@pytest.mark.asyncio
@respx.mock
async def test_get_timeout_reaches_transport_and_is_not_an_extension_param(ml):
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url(URL)
    mocker.with_request_param("rs:timeout", "30")
    mocker.with_response_code(200)
    mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    mocker.with_response_body(b'{"method":"get", "params":{"timeout":"30"}}')
    route = mocker.mock_get()

    result = await ml.resources.get(NAME, {"timeout": 30}, timeout=2)

    assert result == {"method": "get", "params": {"timeout": "30"}}
    assert route.calls.last.request.extensions["timeout"] == {
        "connect": 2.0,
        "read": 2.0,
        "write": 2.0,
        "pool": 2.0,
    }


# --- errors ---


@pytest.mark.asyncio
@respx.mock
async def test_marklogic_error_is_raised(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_response_code(500)
    ml_mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    ml_mocker.with_response_body(NOT_INSTALLED_ERROR)
    ml_mocker.mock_get()

    with pytest.raises(MarkLogicError) as err:
        await ml.resources.get(NAME)

    expected_msg = (
        "[500 Internal Server Error] (INTERNAL ERROR) RESTAPI-INVALIDREQ: "
        "(err:FOER0000) Invalid request:  "
        "reason: Extension mlclient-echo or a dependency does not exist: "
        "XDMP-MODNOTFOUND: (err:XQST0059) Module "
        "/marklogic.rest.resource/mlclient-echo/assets/resource.xqy not found . "
        "See the MarkLogic server error log for further detail."
    )
    assert str(err.value) == expected_msg


@pytest.mark.asyncio
@respx.mock
async def test_bodyless_http_failure_is_raised_with_its_response(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_response_code(403)
    ml_mocker.with_empty_response_body()
    route = ml_mocker.mock_get()

    with pytest.raises(httpx.HTTPStatusError) as raised:
        await ml.resources.get(NAME)

    assert route.call_count == 1
    assert raised.value.response.url == route.calls.last.request.url
    assert raised.value.response.status_code == 403


@pytest.mark.parametrize(
    ("value", "type_name"),
    [({"k": 1}, "dict"), ({1}, "set"), ([["x"]], "list"), ([("x",)], "tuple")],
)
@pytest.mark.asyncio
async def test_service_rejects_nested_extension_parameter_values(ml, value, type_name):
    with pytest.raises(WrongParametersError) as error:
        await ml.resources.get(NAME, {"a": value})
    assert str(error.value) == (
        "A resource extension parameter value must be a single value "
        f"or a list of single values, got {type_name}"
    )


@pytest.mark.asyncio
async def test_service_rejects_duplicate_prefixed_parameters(ml):
    with pytest.raises(WrongParametersError) as error:
        await ml.resources.get(NAME, {"a": 1, "rs:a": 2})
    assert str(error.value) == "The parameter rs:a is given twice!"


@pytest.mark.asyncio
@respx.mock
async def test_service_omits_none_and_serializes_tuple_parameters(ml):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(URL)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", JSON_CONTENT_TYPE)
    ml_mocker.with_response_body(b"{}")
    route = ml_mocker.mock_get()
    await ml.resources.get(NAME, {"a": None, "b": ("x", None, False, 0, "")})
    assert route.calls.last.request.url.params.multi_items() == [
        ("rs:b", "x"),
        ("rs:b", "false"),
        ("rs:b", "0"),
        ("rs:b", ""),
    ]
