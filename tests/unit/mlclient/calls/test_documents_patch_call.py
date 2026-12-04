import pytest

from mlclient import exceptions
from mlclient.calls import DocumentsPatchCall

_PATCH = {"patch": [{"replace": {"select": "/quality", "content": 5}}]}


@pytest.fixture
def default_documents_patch_call():
    """Returns a DocumentsPatchCall instance"""
    return DocumentsPatchCall(uri="/a.json", body=_PATCH)


@pytest.mark.parametrize("body", [None, "", "  "])
def test_validation_body_param(body):
    with pytest.raises(exceptions.WrongParametersError) as err:
        DocumentsPatchCall(uri="/a.json", body=body)

    expected_msg = "No request body provided for PATCH /v1/documents!"
    assert err.value.args[0] == expected_msg


def test_validation_json_body_must_be_object():
    with pytest.raises(exceptions.WrongParametersError) as err:
        DocumentsPatchCall(uri="/a.json", body="[1]")

    assert err.value.args[0] == "PATCH /v1/documents requires a JSON object or XML body"


@pytest.mark.parametrize("category", ["", "meta", ["metadata", "content-only"]])
def test_validation_category_param(category):
    with pytest.raises(exceptions.WrongParametersError) as err:
        DocumentsPatchCall(uri="/a.json", body=_PATCH, category=category)

    expected_msg = (
        "The supported categories are: content, metadata, metadata-values, "
        "collections, permissions, properties, quality"
    )
    assert err.value.args[0] == expected_msg


def test_validation_system_time_requires_temporal_collection():
    with pytest.raises(exceptions.WrongParametersError) as err:
        DocumentsPatchCall(
            uri="/a.json",
            body=_PATCH,
            system_time="2026-12-04T00:00:00Z",
        )

    assert err.value.args[0] == "system_time requires temporal_collection"


def test_endpoint(default_documents_patch_call):
    assert default_documents_patch_call.endpoint == "/v1/documents"


def test_method(default_documents_patch_call):
    assert default_documents_patch_call.method == "PATCH"


def test_parameters(default_documents_patch_call):
    assert default_documents_patch_call.params == {"uri": "/a.json"}


def test_headers_for_dict_body(default_documents_patch_call):
    assert default_documents_patch_call.headers == {
        "Accept": "application/json",
        "Content-Type": "application/json",
    }


def test_dict_body(default_documents_patch_call):
    assert default_documents_patch_call.body == _PATCH


def test_stringified_dict_body():
    call = DocumentsPatchCall(
        uri="/a.json",
        body='{"patch": [{"replace": {"select": "/quality", "content": 5}}]}',
    )

    assert call.body == _PATCH
    assert call.headers["Content-Type"] == "application/json"


def test_xml_body():
    body = (
        '<rapi:patch xmlns:rapi="http://marklogic.com/rest-api">'
        '<rapi:replace select="rapi:quality">7</rapi:replace>'
        "</rapi:patch>"
    )
    call = DocumentsPatchCall(uri="/a.json", body=body, category="metadata")

    assert call.body == body
    assert call.headers == {
        "Accept": "application/json",
        "Content-Type": "application/xml",
    }


def test_validation_format_param():
    with pytest.raises(exceptions.WrongParametersError) as err:
        DocumentsPatchCall(uri="/a.json", body=_PATCH, data_format="text")

    assert err.value.args[0] == "The supported formats are: json, xml"


@pytest.mark.parametrize(
    ("argument", "expected_msg"),
    [
        (
            {"temporal_document": "/doc.json"},
            "temporal_document requires temporal_collection",
        ),
        (
            {"source_document": "/v1.json"},
            "source_document requires temporal_collection",
        ),
    ],
)
def test_validation_temporal_documents_require_temporal_collection(
    argument,
    expected_msg,
):
    with pytest.raises(exceptions.WrongParametersError) as err:
        DocumentsPatchCall(uri="/a.json", body=_PATCH, **argument)

    assert err.value.args[0] == expected_msg


def test_fully_parametrized_call():
    call = DocumentsPatchCall(
        uri="/a.json",
        body=_PATCH,
        category=["collections", "quality"],
        database="Documents",
        data_format="json",
        txid="12345",
        temporal_collection="tc",
        temporal_document="/logical.json",
        source_document="/logical.v1.json",
        system_time="2026-12-04T00:00:00Z",
        version_id=7,
    )

    assert call.method == "PATCH"
    assert call.endpoint == "/v1/documents"
    assert call.headers == {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "If-Match": "7",
    }
    assert call.params == {
        "uri": "/a.json",
        "category": ["collections", "quality"],
        "database": "Documents",
        "format": "json",
        "txid": "12345",
        "temporal-collection": "tc",
        "temporal-document": "/logical.json",
        "source-document": "/logical.v1.json",
        "system-time": "2026-12-04T00:00:00Z",
    }
    assert call.body == _PATCH
