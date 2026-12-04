import httpx
import pytest
import respx

from mlclient import AsyncMLClient
from mlclient.calls import EvalCall
from mlclient.exceptions import WrongParametersError
from mlclient.models import DocumentsBodyPart
from tests.utils import data as test_data
from tests.utils import resources as resources_utils
from tests.utils.ml_mockers import MLRespXMocker

STRUCTURED_QUERY = resources_utils.read_test_resource_text(
    __file__,
    "structured-query.txt",
)
COMBINED_QUERY = resources_utils.get_test_resource_json(__file__, "combined-query.json")
URIS_VALUES_QUERY = resources_utils.get_test_resource_json(
    __file__,
    "uris-values-query.json",
)
URIS_VALUES_RESPONSE = resources_utils.get_test_resource_json(
    __file__,
    "uris-values-response.json",
)
VALUES_ERROR = resources_utils.get_test_resource_json(__file__, "values-error.json")
RESOURCE_NOT_FOUND_ERROR = resources_utils.get_test_resource_json(
    __file__,
    "resource-not-found-error.json",
)
ECHO_URL = "http://localhost:8000/v1/resources/mlclient-echo"


@pytest.mark.asyncio
@respx.mock
async def test_custom_call():
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/eval")
    ml_mocker.with_request_content_type("application/x-www-form-urlencoded")
    ml_mocker.with_request_body({"xquery": "1+1"})
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_body_part("xs:integer", "2")
    ml_mocker.mock_post()

    async with AsyncMLClient() as ml:
        resp = await ml.rest.call(EvalCall(xquery="1+1"))

    assert resp.status_code == httpx.codes.OK


@pytest.fixture
def xquery():
    return """xquery version '1.0-ml';

    declare variable $element() external;

    <new-parent>{$element/child::element()}</new-parent>
    """


@pytest.mark.asyncio
@respx.mock
async def test_eval(xquery):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/eval")
    ml_mocker.with_request_content_type("application/x-www-form-urlencoded")
    ml_mocker.with_request_body(
        {
            "xquery": xquery,
            "vars": '{"element": "<parent><child/></parent>"}',
        },
    )
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_body_part("element()", "<new-parent><child/></new-parent>")
    ml_mocker.mock_post()

    async with AsyncMLClient() as ml:
        resp = await ml.rest.eval.post(
            xquery=xquery,
            variables={"element": "<parent><child/></parent>"},
        )

    assert resp.status_code == httpx.codes.OK
    assert "<new-parent><child/></new-parent>" in resp.text


@pytest.mark.asyncio
@respx.mock
async def test_invoke():
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/invoke")
    ml_mocker.with_request_param("database", "Documents")
    ml_mocker.with_request_content_type("application/x-www-form-urlencoded")
    ml_mocker.with_request_body(
        {
            "module": "/ext/mlclient/words.xqy",
            "vars": '{"word1": "hello", "word2": "world"}',
        },
    )
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_body_part("string", "hello")
    ml_mocker.with_response_body_part("string", "world")
    ml_mocker.with_response_body_part("string", "hello world")
    ml_mocker.mock_post()

    async with AsyncMLClient() as ml:
        resp = await ml.rest.invoke.post(
            "/ext/mlclient/words.xqy",
            variables={"word1": "hello", "word2": "world"},
            database="Documents",
        )

    assert resp.status_code == httpx.codes.OK
    assert resp.headers["Content-Type"].startswith("multipart/mixed")
    assert "hello world" in resp.text


@pytest.mark.asyncio
@respx.mock
async def test_get_documents():
    response_body = resources_utils.read_test_resource_bytes(
        __file__,
        "test-get-documents.json",
    )
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/documents")
    ml_mocker.with_request_param("uri", "/path/to/non-existing/document.xml")
    ml_mocker.with_request_param("format", "json")
    ml_mocker.with_response_content_type("application/json; charset=UTF-8")
    ml_mocker.with_response_code(404)
    ml_mocker.with_response_body(response_body)
    ml_mocker.mock_get()

    async with AsyncMLClient() as ml:
        resp = await ml.rest.documents.get(
            uri="/path/to/non-existing/document.xml",
            data_format="json",
        )

    assert resp.status_code == httpx.codes.NOT_FOUND
    assert resp.json()["errorResponse"]["messageCode"] == "RESTAPI-NODOCUMENT"


@pytest.mark.asyncio
@respx.mock
async def test_head_documents():
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/documents")
    ml_mocker.with_request_param("uri", "/some/dir/doc1.json")
    ml_mocker.with_request_param("database", "Documents")
    ml_mocker.with_request_param("txid", "12345")
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_content_type("application/json; charset=utf-8")
    ml_mocker.with_response_header("vnd.marklogic.document-format", "json")
    ml_mocker.with_response_header("ML-Effective-Timestamp", "17945794362918270")
    ml_mocker.with_empty_response_body()
    route = ml_mocker.mock_head()

    async with AsyncMLClient() as ml:
        resp = await ml.rest.documents.head(
            "/some/dir/doc1.json",
            database="Documents",
            txid="12345",
            timeout=2,
        )

    assert resp.status_code == httpx.codes.OK
    assert resp.headers["vnd.marklogic.document-format"] == "json"
    assert resp.content == b""
    assert route.calls.last.request.extensions["timeout"] == httpx.Timeout(2).as_dict()


@pytest.mark.asyncio
@respx.mock
async def test_head_documents_metadata():
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url("http://localhost:8000/v1/documents")
    ml_mocker.with_request_param("uri", "/some/dir/doc1.json")
    ml_mocker.with_request_param("category", "metadata")
    ml_mocker.with_request_param("format", "json")
    ml_mocker.with_request_header("Accept", "application/json")
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_content_type("application/json; charset=utf-8")
    ml_mocker.with_response_header("vnd.marklogic.document-format", "json")
    ml_mocker.with_response_header("ML-Effective-Timestamp", "17955379202442950")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_head()

    async with AsyncMLClient() as ml:
        resp = await ml.rest.documents.head(
            "/some/dir/doc1.json",
            category="metadata",
            data_format="json",
        )

    assert resp.status_code == httpx.codes.OK
    assert resp.headers["Content-Type"] == "application/json; charset=utf-8"
    assert resp.content == b""


@pytest.mark.asyncio
@respx.mock
async def test_post_documents():
    body_part = {
        "content-type": "application/json",
        "content-disposition": "inline",
        "content": {"root": "data"},
    }

    response_body = resources_utils.read_test_resource_bytes(
        __file__,
        "test-post-documents.json",
    )
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/documents")
    ml_mocker.with_response_content_type("application/json; charset=UTF-8")
    ml_mocker.with_response_code(500)
    ml_mocker.with_response_body(response_body)
    ml_mocker.mock_post()

    async with AsyncMLClient() as ml:
        resp = await ml.rest.documents.post([DocumentsBodyPart(**body_part)])

    assert resp.status_code == httpx.codes.INTERNAL_SERVER_ERROR
    assert resp.json() == {
        "errorResponse": {
            "statusCode": "500",
            "status": "Internal Server Error",
            "messageCode": "XDMP-AS",
            "message": "XDMP-AS: (err:XPTY0004) $uri as xs:string -- "
            "Invalid coercion: () as xs:string",
        },
    }


@pytest.mark.asyncio
@respx.mock
async def test_delete_documents():
    response_body = resources_utils.read_test_resource_bytes(
        __file__,
        "test-delete-documents.xml",
    )
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/documents")
    ml_mocker.with_request_param("uri", "/path/to/non-existing/document.xml")
    ml_mocker.with_request_param("result", "wiped")
    ml_mocker.with_response_content_type("application/xml; charset=UTF-8")
    ml_mocker.with_response_code(400)
    ml_mocker.with_response_body(response_body)
    ml_mocker.mock_delete()

    async with AsyncMLClient() as ml:
        resp = await ml.rest.documents.delete(
            uri="/path/to/non-existing/document.xml",
            wipe_temporal=True,
        )

    assert resp.status_code == httpx.codes.BAD_REQUEST
    assert (
        "Endpoint does not support query parameter: "
        "invalid parameters: result "
        "for /path/to/non-existing/document.xml"
    ) in resp.text


@pytest.mark.asyncio
@respx.mock
async def test_create_transaction():
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/transactions")
    ml_mocker.with_request_param("name", "my-txn")
    ml_mocker.with_response_code(303)
    ml_mocker.with_response_header("Location", "/v1/transactions/12345")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_post()

    async with AsyncMLClient() as ml:
        resp = await ml.rest.transactions.create(name="my-txn")

    assert resp.status_code == httpx.codes.SEE_OTHER
    assert resp.headers.get("Location") == "/v1/transactions/12345"


@pytest.mark.asyncio
@respx.mock
async def test_get_transaction():
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/transactions/12345")
    ml_mocker.with_request_param("format", "json")
    ml_mocker.with_response_content_type("application/json; charset=UTF-8")
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_body({"transaction-status": {"transaction-id": "12345"}})
    ml_mocker.mock_get()

    async with AsyncMLClient() as ml:
        resp = await ml.rest.transactions.get("12345", data_format="json")

    assert resp.status_code == httpx.codes.OK
    assert resp.json()["transaction-status"]["transaction-id"] == "12345"


@pytest.mark.asyncio
@respx.mock
async def test_post_transaction():
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/transactions/12345")
    ml_mocker.with_request_param("result", "commit")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_post()

    async with AsyncMLClient() as ml:
        resp = await ml.rest.transactions.post("12345", result="commit")

    assert resp.status_code == httpx.codes.NO_CONTENT
    assert resp.content == b""


@pytest.mark.asyncio
@respx.mock
async def test_get_search_documents():
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/search")
    ml_mocker.with_request_param("structuredQuery", STRUCTURED_QUERY)
    ml_mocker.with_request_param("pageLength", "1")
    ml_mocker.with_request_header("Accept", "multipart/mixed")
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("vnd.marklogic.result-estimate", "3")
    ml_mocker.with_response_documents_body_part(
        test_data.json_doc_body_part("/products/coffee.json"),
    )
    ml_mocker.mock_get()

    async with AsyncMLClient() as ml:
        resp = await ml.rest.search.get(
            structured_query=STRUCTURED_QUERY,
            page_length=1,
            multipart=True,
        )

    assert resp.status_code == httpx.codes.OK
    assert resp.headers["vnd.marklogic.result-estimate"] == "3"
    assert b'filename="/products/coffee.json"' in resp.content


@pytest.mark.asyncio
@respx.mock
async def test_post_search():
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/search")
    ml_mocker.with_request_param("format", "json")
    ml_mocker.with_request_content_type("application/json")
    ml_mocker.with_request_body(COMBINED_QUERY)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_body({"total": 1, "results": [{"uri": "/a.json"}]})
    ml_mocker.mock_post()

    async with AsyncMLClient() as ml:
        resp = await ml.rest.search.post(COMBINED_QUERY, data_format="json")

    assert resp.status_code == httpx.codes.OK
    assert resp.json() == {"total": 1, "results": [{"uri": "/a.json"}]}


@pytest.mark.asyncio
@respx.mock
async def test_delete_search():
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/search")
    ml_mocker.with_request_param("collection", "products")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_delete()

    async with AsyncMLClient() as ml:
        resp = await ml.rest.search.delete(collection="products")

    assert resp.status_code == httpx.codes.NO_CONTENT


@pytest.mark.asyncio
@respx.mock
async def test_delete_search_clearing_database():
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/search")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.with_request_param("database", "Documents")
    route = ml_mocker.mock_delete()

    async with AsyncMLClient() as ml:
        resp = await ml.rest.search.delete(database="Documents", clear_database=True)

    assert resp.status_code == httpx.codes.NO_CONTENT
    assert dict(route.calls.last.request.url.params) == {"database": "Documents"}


@pytest.mark.asyncio
@respx.mock
async def test_delete_search_without_filters_is_rejected_before_any_request():
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/search")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    route = ml_mocker.mock_delete()

    async with AsyncMLClient() as ml:
        with pytest.raises(WrongParametersError):
            await ml.rest.search.delete(database="Documents")

    assert not route.called


@pytest.mark.parametrize("name", ["collection", "directory"])
@pytest.mark.parametrize("value", [[], ()])
@pytest.mark.asyncio
@respx.mock
async def test_delete_search_empty_filters_are_rejected_before_any_request(name, value):
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/search")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    route = ml_mocker.mock_delete()

    async with AsyncMLClient() as ml:
        with pytest.raises(WrongParametersError):
            await ml.rest.search.delete(**{name: value})

    assert not route.called


@pytest.mark.asyncio
@respx.mock
async def test_get_values_list():
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/values")
    ml_mocker.with_request_param("format", "json")
    ml_mocker.with_request_param("options", "product-options")
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_body(
        {"values-list": {"values": [{"name": "category"}]}},
    )
    ml_mocker.mock_get()

    async with AsyncMLClient() as ml:
        resp = await ml.rest.values.get_list(
            data_format="json",
            options="product-options",
        )

    assert resp.status_code == httpx.codes.OK
    assert resp.json() == {"values-list": {"values": [{"name": "category"}]}}


@pytest.mark.asyncio
@respx.mock
async def test_get_values():
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/values/category")
    ml_mocker.with_request_param("options", "product-options")
    ml_mocker.with_request_param("format", "json")
    ml_mocker.with_response_code(400)
    ml_mocker.with_response_content_type("application/json; charset=UTF-8")
    ml_mocker.with_response_body(VALUES_ERROR)
    ml_mocker.mock_get()

    async with AsyncMLClient() as ml:
        resp = await ml.rest.values.get(
            "category",
            options="product-options",
            data_format="json",
        )

    assert resp.status_code == httpx.codes.BAD_REQUEST
    assert resp.json()["errorResponse"]["messageCode"] == "REST-INVALIDPARAM"


@pytest.mark.asyncio
@respx.mock
async def test_get_values_of_a_named_definition():
    body = resources_utils.get_test_resource_json(__file__, "named-values.json")
    url = "http://localhost:8000/v1/values/category"
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(url)
    ml_mocker.with_request_param("options", "product-options")
    ml_mocker.with_request_param("format", "json")
    ml_mocker.with_request_param("limit", "5")
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_body(body)
    route = ml_mocker.mock_get()

    async with AsyncMLClient() as ml:
        resp = await ml.rest.values.get(
            "category",
            options="product-options",
            data_format="json",
            limit=5,
        )

    assert resp.status_code == httpx.codes.OK
    assert resp.json() == body
    request = route.calls.last.request
    assert dict(request.url.params) == {
        "options": "product-options",
        "format": "json",
        "limit": "5",
    }
    assert request.headers["Accept"] == "application/json"


@pytest.mark.asyncio
@respx.mock
async def test_post_values():
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/values/uris")
    ml_mocker.with_request_param("format", "json")
    ml_mocker.with_request_content_type("application/json")
    ml_mocker.with_request_body(URIS_VALUES_QUERY)
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_body(URIS_VALUES_RESPONSE)
    ml_mocker.mock_post()

    async with AsyncMLClient() as ml:
        resp = await ml.rest.values.post("uris", URIS_VALUES_QUERY, data_format="json")

    assert resp.status_code == httpx.codes.OK
    assert resp.json() == URIS_VALUES_RESPONSE


@pytest.mark.asyncio
@respx.mock
async def test_get_resource():
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(ECHO_URL)
    ml_mocker.with_request_param("rs:a", "x")
    ml_mocker.with_request_param("rs:a", "y")
    ml_mocker.with_request_param("rs:flag", "true")
    ml_mocker.with_request_param("database", "Documents")
    ml_mocker.with_request_header("Accept", "application/json")
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", "application/json; charset=UTF-8")
    ml_mocker.with_response_body(
        b'{"method":"get", "params":{"flag":"true", "a":["x", "y"]}}',
    )
    ml_mocker.mock_get()

    async with AsyncMLClient() as ml:
        resp = await ml.rest.resources.get(
            "mlclient-echo",
            params={"rs:a": ["x", "y"], "rs:flag": "true"},
            accept="application/json",
            database="Documents",
        )

    assert resp.status_code == httpx.codes.OK
    assert resp.json() == {"method": "get", "params": {"flag": "true", "a": ["x", "y"]}}


@pytest.mark.asyncio
@respx.mock
async def test_get_resource_of_an_unknown_extension():
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/resources/mlclient-missing")
    ml_mocker.with_response_code(500)
    ml_mocker.with_response_body(RESOURCE_NOT_FOUND_ERROR)
    ml_mocker.mock_get()

    async with AsyncMLClient() as ml:
        resp = await ml.rest.resources.get("mlclient-missing")

    assert resp.status_code == httpx.codes.INTERNAL_SERVER_ERROR
    assert resp.json() == RESOURCE_NOT_FOUND_ERROR


@pytest.mark.asyncio
@respx.mock
async def test_post_resource():
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(ECHO_URL)
    ml_mocker.with_request_param("rs:a", "x")
    ml_mocker.with_request_param("txid", "12345")
    ml_mocker.with_request_content_type("application/json")
    ml_mocker.with_request_body({"k": 1})
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", "application/json; charset=UTF-8")
    ml_mocker.with_response_body(
        b'{"method":"post", "input-count":1, "params":{"a":"x"}, '
        b'"input-types":["application/json"]}',
    )
    ml_mocker.mock_post()

    async with AsyncMLClient() as ml:
        resp = await ml.rest.resources.post(
            "mlclient-echo",
            params={"rs:a": "x"},
            body='{"k": 1}',
            content_type="application/json",
            txid="12345",
        )

    assert resp.status_code == httpx.codes.OK
    assert resp.json()["input-types"] == ["application/json"]


@pytest.mark.asyncio
@respx.mock
async def test_put_resource():
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(ECHO_URL)
    ml_mocker.with_request_param("rs:a", "x")
    ml_mocker.with_request_content_type("application/xml")
    ml_mocker.with_request_body("<a/>")
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", "application/json; charset=UTF-8")
    ml_mocker.with_response_body(
        b'{"method":"put", "input-count":1, "params":{"a":"x"}, '
        b'"input-types":["application/xml"]}',
    )
    ml_mocker.mock_put()

    async with AsyncMLClient() as ml:
        resp = await ml.rest.resources.put(
            "mlclient-echo",
            params={"rs:a": "x"},
            body="<a/>",
            content_type="application/xml",
        )

    assert resp.status_code == httpx.codes.OK
    assert resp.json()["input-types"] == ["application/xml"]


@pytest.mark.asyncio
@respx.mock
async def test_put_resource_str_body_without_content_type_is_rejected():
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(ECHO_URL)
    ml_mocker.with_response_code(200)
    ml_mocker.with_empty_response_body()
    route = ml_mocker.mock_put()

    async with AsyncMLClient() as ml:
        with pytest.raises(WrongParametersError) as err:
            await ml.rest.resources.put("mlclient-echo", body="<a/>")

    assert str(err.value) == "A str or bytes body requires a content_type!"
    assert not route.called


@pytest.mark.asyncio
@respx.mock
async def test_delete_resource():
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url(ECHO_URL)
    ml_mocker.with_request_param("rs:a", "x")
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_header("Content-Type", "application/json; charset=UTF-8")
    ml_mocker.with_response_body(
        b'{"method":"delete", "input-count":0, "params":{"a":"x"}, "input-types":[]}',
    )
    ml_mocker.mock_delete()

    async with AsyncMLClient() as ml:
        resp = await ml.rest.resources.delete("mlclient-echo", params={"rs:a": "x"})

    assert resp.status_code == httpx.codes.OK
    assert resp.json()["method"] == "delete"


@pytest.mark.asyncio
@respx.mock
async def test_raw_resource_parameters_and_body_are_not_rewritten():
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/resources/echo")
    ml_mocker.with_response_code(200)
    ml_mocker.with_response_body({})
    route = ml_mocker.mock_post()
    body = ' {"k" : 1} \n'
    async with AsyncMLClient() as ml:
        await ml.rest.resources.post(
            "echo",
            params={"a": "x", "rs:a": "y"},
            body=body,
            content_type="application/custom+json",
        )
    request = route.calls.last.request
    assert request.url.params.multi_items() == [("a", "x"), ("rs:a", "y")]
    assert request.content == body.encode()
    assert request.headers["Content-Type"] == "application/custom+json"


@pytest.mark.asyncio
@respx.mock
async def test_put_documents():
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/documents")
    ml_mocker.with_request_param("uri", "/a.json")
    ml_mocker.with_request_param("collection", "c-1")
    ml_mocker.with_request_param("collection", "c-2")
    ml_mocker.with_request_param("quality", "0")
    ml_mocker.with_request_param("perm:rest-reader", "read")
    ml_mocker.with_request_param("perm:rest-reader", "update")
    ml_mocker.with_request_param("value:source", "import")
    ml_mocker.with_request_content_type("application/json")
    ml_mocker.with_request_body({"a": 1})
    ml_mocker.with_response_code(201)
    ml_mocker.with_response_header("Location", "/v1/documents?uri=/a.json")
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_put()

    async with AsyncMLClient() as ml:
        resp = await ml.rest.documents.put(
            "/a.json",
            {"a": 1},
            collections=["c-1", "c-2"],
            permissions={"rest-reader": ["read", "update"]},
            quality=0,
            metadata_values={"source": "import"},
        )

    assert resp.status_code == httpx.codes.CREATED
    assert resp.headers.get("Location") == "/v1/documents?uri=/a.json"


@pytest.mark.asyncio
@respx.mock
async def test_patch_documents():
    patch = {"patch": [{"replace": {"select": "/quality", "content": 5}}]}
    ml_mocker = MLRespXMocker(use_router=False)
    ml_mocker.with_url("http://localhost:8000/v1/documents")
    ml_mocker.with_request_param("uri", "/a.json")
    ml_mocker.with_request_param("category", "metadata")
    ml_mocker.with_request_content_type("application/json")
    ml_mocker.with_request_body(patch)
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_patch()

    async with AsyncMLClient() as ml:
        resp = await ml.rest.documents.patch("/a.json", patch, category="metadata")

    assert resp.status_code == httpx.codes.NO_CONTENT
    assert resp.content == b""
