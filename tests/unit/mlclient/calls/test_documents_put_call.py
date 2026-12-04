import pytest

from mlclient import exceptions
from mlclient.calls import DocumentsPutCall


@pytest.fixture
def default_documents_put_call():
    """Returns a DocumentsPutCall instance"""
    return DocumentsPutCall(uri="/a.json", body={"a": 1})


@pytest.mark.parametrize("body", [None])
def test_validation_body_param(body):
    with pytest.raises(exceptions.WrongParametersError) as err:
        DocumentsPutCall(uri="/a.json", body=body, content_type="application/json")

    expected_msg = "No request body provided for PUT /v1/documents!"
    assert err.value.args[0] == expected_msg


@pytest.mark.parametrize("body", ["<a/>", b"<a/>"])
def test_validation_content_type_param(body):
    with pytest.raises(exceptions.WrongParametersError) as err:
        DocumentsPutCall(uri="/a.xml", body=body)

    expected_msg = "content_type is required for a str or bytes body"
    assert err.value.args[0] == expected_msg


@pytest.mark.parametrize("category", ["", "content-only", ["collections", "meta"]])
def test_validation_category_param(category):
    with pytest.raises(exceptions.WrongParametersError) as err:
        DocumentsPutCall(uri="/a.json", body={"a": 1}, category=category)

    expected_msg = (
        "The supported categories are: content, metadata, metadata-values, "
        "collections, permissions, properties, quality"
    )
    assert err.value.args[0] == expected_msg


def test_validation_system_time_requires_temporal_collection():
    with pytest.raises(exceptions.WrongParametersError) as err:
        DocumentsPutCall(
            uri="/a.json",
            body={"a": 1},
            system_time="2026-12-04T00:00:00Z",
        )

    assert err.value.args[0] == "system_time requires temporal_collection"


def test_validation_transform_params_require_transform():
    with pytest.raises(exceptions.WrongParametersError) as err:
        DocumentsPutCall(uri="/a.json", body={"a": 1}, transform_params={"p": 1})

    assert err.value.args[0] == "transform_params require transform"


def test_endpoint(default_documents_put_call):
    assert default_documents_put_call.endpoint == "/v1/documents"


def test_method(default_documents_put_call):
    assert default_documents_put_call.method == "PUT"


def test_parameters(default_documents_put_call):
    assert default_documents_put_call.params == {"uri": "/a.json"}


def test_headers(default_documents_put_call):
    assert default_documents_put_call.headers == {
        "Accept": "application/json",
        "Content-Type": "application/json",
    }


def test_dict_body(default_documents_put_call):
    assert default_documents_put_call.body == '{"a": 1}'


def test_bytes_body_with_content_type():
    call = DocumentsPutCall(uri="/a.xml", body=b"<a/>", content_type="application/xml")

    assert call.body == b"<a/>"
    assert call.headers == {
        "Accept": "application/json",
        "Content-Type": "application/xml",
    }


def test_metadata_parameters_keep_zero_quality_and_repeat_values():
    call = DocumentsPutCall(
        uri="/a.json",
        body={"a": 1},
        collections=["c-1", "c-2"],
        permissions={"rest-reader": ["read", "update"], "rest-writer": ["update"]},
        quality=0,
        metadata_values={"source": "import", "batch": "7"},
    )

    assert call.params == {
        "uri": "/a.json",
        "collection": ["c-1", "c-2"],
        "quality": 0,
        "perm:rest-reader": ["read", "update"],
        "perm:rest-writer": ["update"],
        "value:source": "import",
        "value:batch": "7",
    }


def test_metadata_body_with_categories():
    call = DocumentsPutCall(
        uri="/a.json",
        body={"collections": ["c-1"], "quality": 2},
        category=["collections", "quality"],
    )

    assert call.params == {"uri": "/a.json", "category": ["collections", "quality"]}
    assert call.body == '{"collections": ["c-1"], "quality": 2}'


@pytest.mark.parametrize(
    ("argument", "expected_msg"),
    [
        ({"data_format": "text"}, "The supported formats are: json, xml"),
        ({"extract": "props"}, "The supported extracts are: properties, document"),
        ({"repair": "partial"}, "The supported repairs are: none, full"),
    ],
)
def test_validation_enumerated_params(argument, expected_msg):
    with pytest.raises(exceptions.WrongParametersError) as err:
        DocumentsPutCall(uri="/a.json", body={"a": 1}, **argument)

    assert err.value.args[0] == expected_msg


def test_validation_temporal_document_requires_temporal_collection():
    with pytest.raises(exceptions.WrongParametersError) as err:
        DocumentsPutCall(uri="/a.json", body={"a": 1}, temporal_document="/doc.json")

    assert err.value.args[0] == "temporal_document requires temporal_collection"


def test_validation_metadata_params_with_metadata_in_body():
    with pytest.raises(exceptions.WrongParametersError) as err:
        DocumentsPutCall(
            uri="/a.json",
            body={"a": 1},
            metadata={"quality": 1},
            collections=["c-1"],
        )

    assert err.value.args[0] == (
        "Metadata request parameters cannot be combined with metadata in "
        "the body; the server ignores them"
    )


@pytest.mark.parametrize("category", ["quality", ["collections", "quality"]])
def test_validation_metadata_params_without_content(category):
    with pytest.raises(exceptions.WrongParametersError) as err:
        DocumentsPutCall(
            uri="/a.json",
            body={"quality": 1},
            category=category,
            properties={"p": "1"},
        )

    assert err.value.args[0] == (
        "Metadata request parameters require content in the request"
    )


@pytest.mark.parametrize("category", ["content", "metadata", ["content", "content"]])
def test_validation_multipart_category(category):
    with pytest.raises(exceptions.WrongParametersError) as err:
        DocumentsPutCall(
            uri="/a.json",
            body={"a": 1},
            metadata={"quality": 1},
            category=category,
        )

    assert err.value.args[0] == (
        "A body with metadata requires category to name content and metadata"
    )


def test_metadata_params_with_content_category():
    call = DocumentsPutCall(
        uri="/a.json",
        body={"a": 1},
        category="content",
        properties={"decade": "70"},
    )

    assert call.params == {
        "uri": "/a.json",
        "category": "content",
        "prop:decade": "70",
    }


def test_multipart_body_with_metadata():
    call = DocumentsPutCall(
        uri="/a.json",
        body={"a": 1},
        metadata={"collections": ["c-1"]},
    )
    boundary = call.headers["Content-Type"].replace("multipart/mixed; boundary=", "")

    assert call.params == {"uri": "/a.json", "category": ["content", "metadata"]}
    assert (
        call.body
        == (
            f"--{boundary}\r\n"
            "Content-Type: application/json\r\n"
            "Content-Disposition: inline; category=metadata\r\n"
            "\r\n"
            '{"collections": ["c-1"]}\r\n'
            f"--{boundary}\r\n"
            "Content-Type: application/json\r\n"
            "Content-Disposition: inline\r\n"
            "\r\n"
            '{"a": 1}\r\n'
            f"--{boundary}--\r\n"
        ).encode()
    )


def test_multipart_body_with_xml_metadata_and_categories():
    metadata = (
        '<rapi:metadata xmlns:rapi="http://marklogic.com/rest-api">'
        "<rapi:quality>6</rapi:quality></rapi:metadata>"
    )
    call = DocumentsPutCall(
        uri="/a.xml",
        body=b"<a/>",
        content_type="application/xml",
        metadata=metadata,
        category=["content", "quality"],
    )
    boundary = call.headers["Content-Type"].replace("multipart/mixed; boundary=", "")

    assert call.params == {"uri": "/a.xml", "category": ["content", "quality"]}
    assert (
        call.body
        == (
            f"--{boundary}\r\n"
            "Content-Type: application/xml\r\n"
            "Content-Disposition: inline; category=metadata\r\n"
            "\r\n"
            f"{metadata}\r\n"
            f"--{boundary}\r\n"
            "Content-Type: application/xml\r\n"
            "Content-Disposition: inline\r\n"
            "\r\n"
            "<a/>\r\n"
            f"--{boundary}--\r\n"
        ).encode()
    )


@pytest.mark.parametrize(("version_id", "header"), [(0, "0"), ("1234", "1234")])
def test_version_id_header(version_id, header):
    call = DocumentsPutCall(uri="/a.json", body={"a": 1}, version_id=version_id)

    assert call.headers == {
        "Accept": "application/json",
        "If-Match": header,
        "Content-Type": "application/json",
    }


def test_fully_parametrized_call():
    call = DocumentsPutCall(
        uri="/a.xml",
        body="<a/>",
        content_type="application/xml",
        category="content",
        database="Documents",
        data_format="xml",
        collections=["c-1"],
        quality=3,
        permissions={"rest-reader": ["read"]},
        properties={"decade": "70"},
        metadata_values={"source": "import"},
        extract="properties",
        repair="full",
        transform="tag",
        transform_params={"tag": "w"},
        forest_name="Documents",
        txid="12345",
        temporal_collection="tc",
        temporal_document="/logical.xml",
        system_time="2026-12-04T00:00:00Z",
        version_id="1234",
    )

    assert call.method == "PUT"
    assert call.endpoint == "/v1/documents"
    assert call.headers == {
        "Accept": "application/json",
        "If-Match": "1234",
        "Content-Type": "application/xml",
    }
    assert call.params == {
        "uri": "/a.xml",
        "category": "content",
        "database": "Documents",
        "format": "xml",
        "extract": "properties",
        "repair": "full",
        "transform": "tag",
        "forest-name": "Documents",
        "txid": "12345",
        "temporal-collection": "tc",
        "temporal-document": "/logical.xml",
        "system-time": "2026-12-04T00:00:00Z",
        "collection": ["c-1"],
        "quality": 3,
        "perm:rest-reader": ["read"],
        "prop:decade": "70",
        "value:source": "import",
        "trans:tag": "w",
    }
    assert call.body == "<a/>"


@pytest.mark.parametrize("body", ["", "  ", b"", b"  "])
@pytest.mark.parametrize("content_type", ["text/plain", "application/octet-stream"])
def test_empty_or_whitespace_document_content_is_preserved(body, content_type):
    call = DocumentsPutCall(uri="/a", body=body, content_type=content_type)

    assert call.body == body
    assert call.headers["Content-Type"] == content_type
