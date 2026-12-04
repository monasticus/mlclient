from __future__ import annotations

import json
import xml.etree.ElementTree as ElemTree
import zlib
from pathlib import Path

import httpx
import pytest
import respx

from mlclient import MLClient
from mlclient.exceptions import MarkLogicError, WrongParametersError
from mlclient.models import (
    BinaryDocument,
    Category,
    Document,
    DocumentType,
    JSONDocument,
    Metadata,
    MetadataDocument,
    TextDocument,
    XMLDocument,
)
from tests.utils import data as test_data
from tests.utils import resources as resources_utils
from tests.utils.data import MetadataSpec
from tests.utils.ml_mockers import MLDocumentsMocker, MLRespXMocker

DOC_BODY_PARTS = [
    test_data.binary_doc_body_part("/some/dir/doc4.zip"),
    test_data.xml_doc_body_part("/some/dir/doc1.xml"),
    test_data.text_doc_body_part("/some/dir/doc3.xqy"),
    test_data.json_doc_body_part("/some/dir/doc2.json"),
]


ml_doc_mocker = MLDocumentsMocker(DOC_BODY_PARTS)

ml_mocker = MLRespXMocker(
    router_base_url="http://localhost:8000/v1/documents",
    strict_params=False,
)
ml_mocker.with_get_side_effect(side_effect=ml_doc_mocker.get_documents_side_effect)
ml_mocker.with_post_side_effect(side_effect=ml_doc_mocker.post_documents_side_effect)
ml_mocker.with_delete_side_effect(
    side_effect=ml_doc_mocker.delete_documents_side_effect,
)


@pytest.fixture(autouse=True)
def ml() -> MLClient:
    return MLClient()


@pytest.fixture(autouse=True)
def _setup_and_teardown(ml):
    ml.connect()

    yield

    ml.disconnect()


@ml_mocker.router
def test_read_non_existing_doc(ml):
    uri = "/some/dir/doc5.xml"

    with pytest.raises(MarkLogicError) as err:
        ml.documents.read(uri)

    expected_error = (
        "[404 Not Found] (RESTAPI-NODOCUMENT) "
        "RESTAPI-NODOCUMENT: (err:FOER0000) "
        "Resource or document does not exist:  "
        f"category: content message: {uri}"
    )
    assert err.value.args[0] == expected_error


@ml_mocker.router
def test_read_xml_doc(ml):
    uri = "/some/dir/doc1.xml"

    document = ml.documents.read(uri)

    assert isinstance(document, XMLDocument)
    assert document.uri == uri
    assert document.doc_type == DocumentType.XML
    assert isinstance(document.content, ElemTree.ElementTree)
    assert document.content.getroot().tag == "root"
    assert document.content.getroot().text is None
    assert document.content.getroot().attrib == {}
    assert document.temporal_collection is None
    assert document.metadata.given == set()


@ml_mocker.router
def test_read_xml_doc_using_uri_list(ml):
    uri = "/some/dir/doc1.xml"

    docs = ml.documents.read([uri])
    assert isinstance(docs, dict)
    assert len(docs) == 1

    document = docs[uri]
    assert isinstance(document, XMLDocument)
    assert document.uri == uri
    assert document.doc_type == DocumentType.XML
    assert isinstance(document.content, ElemTree.ElementTree)
    assert document.content.getroot().tag == "root"
    assert document.content.getroot().text is None
    assert document.content.getroot().attrib == {}
    assert document.temporal_collection is None
    assert document.metadata.given == set()


@ml_mocker.router
def test_read_json_doc(ml):
    uri = "/some/dir/doc2.json"

    document = ml.documents.read(uri)

    assert isinstance(document, JSONDocument)
    assert document.uri == uri
    assert document.doc_type == DocumentType.JSON
    assert isinstance(document.content, dict)
    assert document.content == {"root": {"child": "data"}}
    assert document.temporal_collection is None
    assert document.metadata.given == set()


@ml_mocker.router
def test_read_json_doc_using_uri_list(ml):
    uri = "/some/dir/doc2.json"

    docs = ml.documents.read([uri])
    assert isinstance(docs, dict)
    assert len(docs) == 1

    document = docs[uri]
    assert isinstance(document, JSONDocument)
    assert document.uri == uri
    assert document.doc_type == DocumentType.JSON
    assert isinstance(document.content, dict)
    assert document.content == {"root": {"child": "data"}}
    assert document.temporal_collection is None
    assert document.metadata.given == set()


@ml_mocker.router
def test_read_text_doc(ml):
    uri = "/some/dir/doc3.xqy"

    document = ml.documents.read(uri)

    assert isinstance(document, TextDocument)
    assert document.uri == uri
    assert document.doc_type == DocumentType.TEXT
    assert isinstance(document.content, str)
    assert document.content == 'xquery version "1.0-ml";\n\nfn:current-date()'
    assert document.temporal_collection is None
    assert document.metadata.given == set()


@ml_mocker.router
def test_read_text_doc_using_uri_list(ml):
    uri = "/some/dir/doc3.xqy"

    docs = ml.documents.read([uri])
    assert isinstance(docs, dict)
    assert len(docs) == 1

    document = docs[uri]
    assert isinstance(document, TextDocument)
    assert document.uri == uri
    assert document.doc_type == DocumentType.TEXT
    assert isinstance(document.content, str)
    assert document.content == 'xquery version "1.0-ml";\n\nfn:current-date()'
    assert document.temporal_collection is None
    assert document.metadata.given == set()


@ml_mocker.router
def test_read_binary_doc(ml):
    uri = "/some/dir/doc4.zip"
    content = zlib.compress(b'xquery version "1.0-ml";\n\nfn:current-date()')

    document = ml.documents.read(uri)

    assert isinstance(document, BinaryDocument)
    assert document.uri == uri
    assert document.doc_type == DocumentType.BINARY
    assert isinstance(document.content, bytes)
    assert document.content == content
    assert document.temporal_collection is None
    assert document.metadata.given == set()


@ml_mocker.router
def test_read_binary_doc_using_uri_list(ml):
    uri = "/some/dir/doc4.zip"
    content = zlib.compress(b'xquery version "1.0-ml";\n\nfn:current-date()')

    docs = ml.documents.read([uri])
    assert isinstance(docs, dict)
    assert len(docs) == 1

    document = docs[uri]
    assert isinstance(document, BinaryDocument)
    assert document.uri == uri
    assert document.doc_type == DocumentType.BINARY
    assert isinstance(document.content, bytes)
    assert document.content == content
    assert document.temporal_collection is None
    assert document.metadata.given == set()


@ml_mocker.router
def test_read_existing_and_non_existing_doc(ml):
    uris = [
        "/some/dir/doc1.xml",
        "/some/dir/doc5.xml",
    ]

    docs = ml.documents.read(uris)
    assert isinstance(docs, dict)
    assert len(docs) == 1

    document = docs["/some/dir/doc1.xml"]
    assert isinstance(document, XMLDocument)
    assert document.uri == "/some/dir/doc1.xml"
    assert document.doc_type == DocumentType.XML
    assert isinstance(document.content, ElemTree.ElementTree)
    assert document.content.getroot().tag == "root"
    assert document.content.getroot().text is None
    assert document.content.getroot().attrib == {}
    assert document.temporal_collection is None
    assert document.metadata.given == set()


@ml_mocker.router
def test_read_multiple_docs(ml):
    uris = [
        "/some/dir/doc1.xml",
        "/some/dir/doc2.json",
        "/some/dir/doc3.xqy",
        "/some/dir/doc4.zip",
    ]

    docs = ml.documents.read(uris)

    assert isinstance(docs, dict)
    assert len(docs) == 4

    xml_doc = docs["/some/dir/doc1.xml"]
    assert isinstance(xml_doc, XMLDocument)
    assert xml_doc.uri == "/some/dir/doc1.xml"
    assert xml_doc.doc_type == DocumentType.XML
    assert isinstance(xml_doc.content, ElemTree.ElementTree)
    assert xml_doc.content.getroot().tag == "root"
    assert xml_doc.content.getroot().text is None
    assert xml_doc.content.getroot().attrib == {}
    assert xml_doc.temporal_collection is None
    assert xml_doc.metadata.given == set()

    json_doc = docs["/some/dir/doc2.json"]
    assert isinstance(json_doc, JSONDocument)
    assert json_doc.uri == "/some/dir/doc2.json"
    assert json_doc.doc_type == DocumentType.JSON
    assert isinstance(json_doc.content, dict)
    assert json_doc.content == {"root": {"child": "data"}}
    assert json_doc.temporal_collection is None
    assert json_doc.metadata.given == set()

    xqy_doc = docs["/some/dir/doc3.xqy"]
    assert isinstance(xqy_doc, TextDocument)
    assert xqy_doc.uri == "/some/dir/doc3.xqy"
    assert xqy_doc.doc_type == DocumentType.TEXT
    assert isinstance(xqy_doc.content, str)
    assert xqy_doc.content == 'xquery version "1.0-ml";\n\nfn:current-date()'
    assert xqy_doc.temporal_collection is None
    assert xqy_doc.metadata.given == set()

    zip_content = zlib.compress(b'xquery version "1.0-ml";\n\nfn:current-date()')
    zip_doc = docs["/some/dir/doc4.zip"]
    assert isinstance(zip_doc, BinaryDocument)
    assert zip_doc.uri == "/some/dir/doc4.zip"
    assert zip_doc.doc_type == DocumentType.BINARY
    assert isinstance(zip_doc.content, bytes)
    assert zip_doc.content == zip_content
    assert zip_doc.temporal_collection is None
    assert zip_doc.metadata.given == set()


@ml_mocker.router
def test_read_multiple_non_existing_docs(ml):
    uris = [
        "/some/dir/doc5.xml",
        "/some/dir/doc6.xml",
    ]

    docs = ml.documents.read(uris)

    assert docs == {}


@ml_mocker.router
def test_read_multiple_existing_and_non_existing_docs(ml):
    uris = [
        "/some/dir/doc1.xml",
        "/some/dir/doc2.json",
        "/some/dir/doc5.xml",
        "/some/dir/doc6.json",
    ]

    docs = ml.documents.read(uris)

    assert isinstance(docs, dict)
    assert len(docs) == 2

    xml_doc = docs["/some/dir/doc1.xml"]
    assert isinstance(xml_doc, XMLDocument)
    assert xml_doc.uri == "/some/dir/doc1.xml"
    assert xml_doc.doc_type == DocumentType.XML
    assert isinstance(xml_doc.content, ElemTree.ElementTree)
    assert xml_doc.content.getroot().tag == "root"
    assert xml_doc.content.getroot().text is None
    assert xml_doc.content.getroot().attrib == {}
    assert xml_doc.temporal_collection is None
    assert xml_doc.metadata.given == set()

    json_doc = docs["/some/dir/doc2.json"]
    assert isinstance(json_doc, JSONDocument)
    assert json_doc.uri == "/some/dir/doc2.json"
    assert json_doc.doc_type == DocumentType.JSON
    assert isinstance(json_doc.content, dict)
    assert json_doc.content == {"root": {"child": "data"}}
    assert json_doc.temporal_collection is None
    assert json_doc.metadata.given == set()


@ml_mocker.router
def test_read_doc_with_full_metadata(ml):
    with ml_doc_mocker.scoped(fresh=False):
        ml_doc_mocker.mock_document(
            test_data.doc_full_metadata_body_part(
                "/some/dir/doc1.xml",
                MetadataSpec(collections=["xml"]),
                metadata_category=True,
            ),
        )
        uri = "/some/dir/doc1.xml"

        document = ml.documents.read(uri, category=["content", "metadata"])

    assert isinstance(document, XMLDocument)
    assert document.uri == uri
    assert document.doc_type == DocumentType.XML
    assert isinstance(document.content, ElemTree.ElementTree)
    assert document.content.getroot().tag == "root"
    assert document.content.getroot().text is None
    assert document.content.getroot().attrib == {}
    assert document.metadata is not None
    assert document.temporal_collection is None
    assert document.metadata.collections == ["xml"]
    assert document.metadata.metadata_values == {}
    assert document.metadata.permissions == []
    assert document.metadata.properties == {}
    assert document.metadata.quality == 0


@ml_mocker.router
def test_read_doc_with_single_metadata_category(ml):
    with ml_doc_mocker.scoped(fresh=False):
        ml_doc_mocker.mock_document(
            test_data.doc_metadata_body_part(
                "/some/dir/doc1.xml",
                MetadataSpec(collections=["xml"]),
            ),
        )
        uri = "/some/dir/doc1.xml"

        document = ml.documents.read(uri, category=["content", "collections"])

    assert isinstance(document, XMLDocument)
    assert document.uri == uri
    assert document.doc_type == DocumentType.XML
    assert isinstance(document.content, ElemTree.ElementTree)
    assert document.content.getroot().tag == "root"
    assert document.content.getroot().text is None
    assert document.content.getroot().attrib == {}
    assert document.metadata is not None
    assert document.temporal_collection is None
    assert document.metadata.collections == ["xml"]
    assert document.metadata.metadata_values is None
    assert document.metadata.permissions is None
    assert document.metadata.properties is None
    assert document.metadata.quality is None


@ml_mocker.router
def test_read_doc_with_two_metadata_categories(ml):
    with ml_doc_mocker.scoped(fresh=False):
        ml_doc_mocker.mock_document(
            test_data.doc_metadata_body_part(
                "/some/dir/doc1.xml",
                MetadataSpec(collections=["xml"], quality=0),
            ),
        )
        uri = "/some/dir/doc1.xml"

        document = ml.documents.read(
            uri,
            category=["content", "collections", "quality"],
        )

    assert isinstance(document, XMLDocument)
    assert document.uri == uri
    assert document.doc_type == DocumentType.XML
    assert isinstance(document.content, ElemTree.ElementTree)
    assert document.content.getroot().tag == "root"
    assert document.content.getroot().text is None
    assert document.content.getroot().attrib == {}
    assert document.metadata is not None
    assert document.temporal_collection is None
    assert document.metadata.collections == ["xml"]
    assert document.metadata.metadata_values is None
    assert document.metadata.permissions is None
    assert document.metadata.properties is None
    assert document.metadata.quality == 0


@ml_mocker.router
def test_read_doc_with_all_metadata_categories(ml):
    with ml_doc_mocker.scoped(fresh=False):
        ml_doc_mocker.mock_document(
            test_data.doc_full_metadata_body_part(
                "/some/dir/doc1.xml",
                MetadataSpec(collections=["xml"]),
            ),
        )
        uri = "/some/dir/doc1.xml"

        document = ml.documents.read(
            uri,
            category=[
                "content",
                "metadata-values",
                "collections",
                "permissions",
                "properties",
                "quality",
            ],
        )

    assert isinstance(document, XMLDocument)
    assert document.uri == uri
    assert document.doc_type == DocumentType.XML
    assert isinstance(document.content, ElemTree.ElementTree)
    assert document.content.getroot().tag == "root"
    assert document.content.getroot().text is None
    assert document.content.getroot().attrib == {}
    assert document.metadata is not None
    assert document.temporal_collection is None
    assert document.metadata.collections == ["xml"]
    assert document.metadata.metadata_values == {}
    assert document.metadata.permissions == []
    assert document.metadata.properties == {}
    assert document.metadata.quality == 0


@ml_mocker.router
def test_read_doc_with_full_metadata_when_content_follows_metadata_in_response(
    ml,
):
    with ml_doc_mocker.scoped():
        ml_doc_mocker.mock_document(
            test_data.doc_full_metadata_body_part(
                "/some/dir/doc1.xml",
                MetadataSpec(collections=["xml"]),
                metadata_category=True,
            ),
            test_data.xml_doc_body_part("/some/dir/doc1.xml"),
        )
        uri = "/some/dir/doc1.xml"

        document = ml.documents.read(uri, category=["content", "metadata"])

    assert isinstance(document, XMLDocument)
    assert document.uri == uri
    assert document.doc_type == DocumentType.XML
    assert isinstance(document.content, ElemTree.ElementTree)
    assert document.content.getroot().tag == "root"
    assert document.content.getroot().text is None
    assert document.content.getroot().attrib == {}
    assert document.metadata is not None
    assert document.temporal_collection is None
    assert document.metadata.collections == ["xml"]
    assert document.metadata.metadata_values == {}
    assert document.metadata.permissions == []
    assert document.metadata.properties == {}
    assert document.metadata.quality == 0


@ml_mocker.router
def test_read_full_metadata_without_content(ml):
    with ml_doc_mocker.scoped(fresh=False):
        ml_doc_mocker.mock_document(
            test_data.doc_full_metadata_body_part(
                "/some/dir/doc1.xml",
                MetadataSpec(collections=["xml"]),
                metadata_category=True,
            ),
        )
        uri = "/some/dir/doc1.xml"

        document = ml.documents.read(uri, category=["metadata"])

    assert isinstance(document, MetadataDocument)
    assert document.uri == uri
    assert document.doc_type is None
    assert document.content is None
    assert document.metadata is not None
    assert document.temporal_collection is None
    assert document.metadata.collections == ["xml"]
    assert document.metadata.metadata_values == {}
    assert document.metadata.permissions == []
    assert document.metadata.properties == {}
    assert document.metadata.quality == 0


@ml_mocker.router
def test_read_doc_with_full_metadata_using_category_enum(ml):
    with ml_doc_mocker.scoped(fresh=False):
        ml_doc_mocker.mock_document(
            test_data.doc_full_metadata_body_part(
                "/some/dir/doc1.xml",
                MetadataSpec(collections=["xml"]),
                metadata_category=True,
            ),
        )
        uri = "/some/dir/doc1.xml"

        document = ml.documents.read(
            uri,
            category=[Category.CONTENT, Category.METADATA],
        )

    assert isinstance(document, XMLDocument)
    assert document.uri == uri
    assert document.metadata is not None
    assert document.metadata.collections == ["xml"]


@ml_mocker.router
def test_read_full_metadata_without_content_using_category_enum(ml):
    with ml_doc_mocker.scoped(fresh=False):
        ml_doc_mocker.mock_document(
            test_data.doc_full_metadata_body_part(
                "/some/dir/doc1.xml",
                MetadataSpec(collections=["xml"]),
                metadata_category=True,
            ),
        )
        uri = "/some/dir/doc1.xml"

        document = ml.documents.read(uri, category=[Category.METADATA])

    assert isinstance(document, MetadataDocument)
    assert document.uri == uri
    assert document.content is None
    assert document.metadata is not None
    assert document.metadata.collections == ["xml"]


@ml_mocker.router
def test_read_single_metadata_category_without_content(ml):
    with ml_doc_mocker.scoped(fresh=False):
        ml_doc_mocker.mock_document(
            test_data.doc_metadata_body_part(
                "/some/dir/doc1.xml",
                MetadataSpec(collections=["xml"]),
            ),
        )
        uri = "/some/dir/doc1.xml"

        document = ml.documents.read(uri, category=["collections"])

    assert isinstance(document, MetadataDocument)
    assert document.uri == uri
    assert document.doc_type is None
    assert document.content is None
    assert document.metadata is not None
    assert document.temporal_collection is None
    assert document.metadata.collections == ["xml"]
    assert document.metadata.metadata_values is None
    assert document.metadata.permissions is None
    assert document.metadata.properties is None
    assert document.metadata.quality is None


@ml_mocker.router
def test_read_two_metadata_categories_without_content(ml):
    with ml_doc_mocker.scoped(fresh=False):
        ml_doc_mocker.mock_document(
            test_data.doc_metadata_body_part(
                "/some/dir/doc1.xml",
                MetadataSpec(collections=["xml"], quality=0),
            ),
        )
        uri = "/some/dir/doc1.xml"

        document = ml.documents.read(uri, category=["collections", "quality"])

    assert isinstance(document, MetadataDocument)
    assert document.uri == uri
    assert document.doc_type is None
    assert document.content is None
    assert document.metadata is not None
    assert document.temporal_collection is None
    assert document.metadata.collections == ["xml"]
    assert document.metadata.metadata_values is None
    assert document.metadata.permissions is None
    assert document.metadata.properties is None
    assert document.metadata.quality == 0


@ml_mocker.router
def test_read_all_metadata_categories_without_content(ml):
    with ml_doc_mocker.scoped(fresh=False):
        ml_doc_mocker.mock_document(
            test_data.doc_full_metadata_body_part(
                "/some/dir/doc1.xml",
                MetadataSpec(collections=["xml"]),
            ),
        )
        uri = "/some/dir/doc1.xml"

        document = ml.documents.read(
            uri,
            category=[
                "metadata-values",
                "collections",
                "permissions",
                "properties",
                "quality",
            ],
        )

    assert isinstance(document, MetadataDocument)
    assert document.uri == uri
    assert document.doc_type is None
    assert document.content is None
    assert document.metadata is not None
    assert document.temporal_collection is None
    assert document.metadata.collections == ["xml"]
    assert document.metadata.metadata_values == {}
    assert document.metadata.permissions == []
    assert document.metadata.properties == {}
    assert document.metadata.quality == 0


@ml_mocker.router
def test_read_multiple_docs_with_full_metadata(ml):
    with ml_doc_mocker.scoped(fresh=False):
        ml_doc_mocker.mock_document(
            test_data.doc_full_metadata_body_part(
                "/some/dir/doc1.xml",
                MetadataSpec(collections=["xml"]),
                metadata_category=True,
            ),
            test_data.doc_full_metadata_body_part(
                "/some/dir/doc2.json",
                MetadataSpec(collections=["json"], quality=1),
                metadata_category=True,
            ),
        )
        uris = [
            "/some/dir/doc1.xml",
            "/some/dir/doc2.json",
        ]

        docs = ml.documents.read(uris, category=["content", "metadata"])

    assert isinstance(docs, dict)
    assert len(docs) == 2

    xml_doc = docs["/some/dir/doc1.xml"]
    assert isinstance(xml_doc, XMLDocument)
    assert xml_doc.uri == "/some/dir/doc1.xml"
    assert xml_doc.doc_type == DocumentType.XML
    assert isinstance(xml_doc.content, ElemTree.ElementTree)
    assert xml_doc.content.getroot().tag == "root"
    assert xml_doc.content.getroot().text is None
    assert xml_doc.content.getroot().attrib == {}
    assert xml_doc.metadata is not None
    assert xml_doc.temporal_collection is None
    assert xml_doc.metadata.collections == ["xml"]
    assert xml_doc.metadata.metadata_values == {}
    assert xml_doc.metadata.permissions == []
    assert xml_doc.metadata.properties == {}
    assert xml_doc.metadata.quality == 0

    json_doc = docs["/some/dir/doc2.json"]
    assert isinstance(json_doc, JSONDocument)
    assert json_doc.uri == "/some/dir/doc2.json"
    assert json_doc.doc_type == DocumentType.JSON
    assert isinstance(json_doc.content, dict)
    assert json_doc.content == {"root": {"child": "data"}}
    assert json_doc.metadata is not None
    assert json_doc.temporal_collection is None
    assert json_doc.metadata.collections == ["json"]
    assert json_doc.metadata.metadata_values == {}
    assert json_doc.metadata.permissions == []
    assert json_doc.metadata.properties == {}
    assert json_doc.metadata.quality == 1


@ml_mocker.router
def test_read_multiple_docs_with_single_metadata_category(ml):
    with ml_doc_mocker.scoped(fresh=False):
        ml_doc_mocker.mock_document(
            test_data.doc_metadata_body_part(
                "/some/dir/doc1.xml",
                MetadataSpec(collections=["xml"]),
            ),
            test_data.doc_metadata_body_part(
                "/some/dir/doc2.json",
                MetadataSpec(collections=["json"]),
            ),
        )
        uris = [
            "/some/dir/doc1.xml",
            "/some/dir/doc2.json",
        ]

        docs = ml.documents.read(uris, category=["content", "collections"])

    assert isinstance(docs, dict)
    assert len(docs) == 2

    xml_doc = docs["/some/dir/doc1.xml"]
    assert isinstance(xml_doc, XMLDocument)
    assert xml_doc.uri == "/some/dir/doc1.xml"
    assert xml_doc.doc_type == DocumentType.XML
    assert isinstance(xml_doc.content, ElemTree.ElementTree)
    assert xml_doc.content.getroot().tag == "root"
    assert xml_doc.content.getroot().text is None
    assert xml_doc.content.getroot().attrib == {}
    assert xml_doc.metadata is not None
    assert xml_doc.temporal_collection is None
    assert xml_doc.metadata.collections == ["xml"]
    assert xml_doc.metadata.metadata_values is None
    assert xml_doc.metadata.permissions is None
    assert xml_doc.metadata.properties is None
    assert xml_doc.metadata.quality is None

    json_doc = docs["/some/dir/doc2.json"]
    assert isinstance(json_doc, JSONDocument)
    assert json_doc.uri == "/some/dir/doc2.json"
    assert json_doc.doc_type == DocumentType.JSON
    assert isinstance(json_doc.content, dict)
    assert json_doc.content == {"root": {"child": "data"}}
    assert json_doc.metadata is not None
    assert json_doc.temporal_collection is None
    assert json_doc.metadata.collections == ["json"]
    assert json_doc.metadata.metadata_values is None
    assert json_doc.metadata.permissions is None
    assert json_doc.metadata.properties is None
    assert json_doc.metadata.quality is None


@ml_mocker.router
def test_read_multiple_docs_with_two_metadata_categories(ml):
    with ml_doc_mocker.scoped(fresh=False):
        ml_doc_mocker.mock_document(
            test_data.doc_metadata_body_part(
                "/some/dir/doc1.xml",
                MetadataSpec(collections=["xml"], quality=0),
            ),
            test_data.doc_metadata_body_part(
                "/some/dir/doc2.json",
                MetadataSpec(collections=["json"], quality=1),
            ),
        )
        uris = [
            "/some/dir/doc1.xml",
            "/some/dir/doc2.json",
        ]

        docs = ml.documents.read(
            uris,
            category=["content", "collections", "quality"],
        )

    assert isinstance(docs, dict)
    assert len(docs) == 2

    xml_doc = docs["/some/dir/doc1.xml"]
    assert isinstance(xml_doc, XMLDocument)
    assert xml_doc.uri == "/some/dir/doc1.xml"
    assert xml_doc.doc_type == DocumentType.XML
    assert isinstance(xml_doc.content, ElemTree.ElementTree)
    assert xml_doc.content.getroot().tag == "root"
    assert xml_doc.content.getroot().text is None
    assert xml_doc.content.getroot().attrib == {}
    assert xml_doc.metadata is not None
    assert xml_doc.temporal_collection is None
    assert xml_doc.metadata.collections == ["xml"]
    assert xml_doc.metadata.metadata_values is None
    assert xml_doc.metadata.permissions is None
    assert xml_doc.metadata.properties is None
    assert xml_doc.metadata.quality == 0

    json_doc = docs["/some/dir/doc2.json"]
    assert isinstance(json_doc, JSONDocument)
    assert json_doc.uri == "/some/dir/doc2.json"
    assert json_doc.doc_type == DocumentType.JSON
    assert isinstance(json_doc.content, dict)
    assert json_doc.content == {"root": {"child": "data"}}
    assert json_doc.metadata is not None
    assert json_doc.temporal_collection is None
    assert json_doc.metadata.collections == ["json"]
    assert json_doc.metadata.metadata_values is None
    assert json_doc.metadata.permissions is None
    assert json_doc.metadata.properties is None
    assert json_doc.metadata.quality == 1


@ml_mocker.router
def test_read_multiple_docs_with_all_metadata_categories(ml):
    with ml_doc_mocker.scoped(fresh=False):
        ml_doc_mocker.mock_document(
            test_data.doc_full_metadata_body_part(
                "/some/dir/doc1.xml",
                MetadataSpec(collections=["xml"]),
            ),
            test_data.doc_full_metadata_body_part(
                "/some/dir/doc2.json",
                MetadataSpec(collections=["json"], quality=1),
            ),
        )
        uris = [
            "/some/dir/doc1.xml",
            "/some/dir/doc2.json",
        ]

        docs = ml.documents.read(
            uris,
            category=[
                "content",
                "metadata-values",
                "collections",
                "permissions",
                "properties",
                "quality",
            ],
        )

    assert isinstance(docs, dict)
    assert len(docs) == 2

    xml_doc = docs["/some/dir/doc1.xml"]
    assert isinstance(xml_doc, XMLDocument)
    assert xml_doc.uri == "/some/dir/doc1.xml"
    assert xml_doc.doc_type == DocumentType.XML
    assert isinstance(xml_doc.content, ElemTree.ElementTree)
    assert xml_doc.content.getroot().tag == "root"
    assert xml_doc.content.getroot().text is None
    assert xml_doc.content.getroot().attrib == {}
    assert xml_doc.metadata is not None
    assert xml_doc.temporal_collection is None
    assert xml_doc.metadata.collections == ["xml"]
    assert xml_doc.metadata.metadata_values == {}
    assert xml_doc.metadata.permissions == []
    assert xml_doc.metadata.properties == {}
    assert xml_doc.metadata.quality == 0

    json_doc = docs["/some/dir/doc2.json"]
    assert isinstance(json_doc, JSONDocument)
    assert json_doc.uri == "/some/dir/doc2.json"
    assert json_doc.doc_type == DocumentType.JSON
    assert isinstance(json_doc.content, dict)
    assert json_doc.content == {"root": {"child": "data"}}
    assert json_doc.metadata is not None
    assert json_doc.temporal_collection is None
    assert json_doc.metadata.collections == ["json"]
    assert json_doc.metadata.metadata_values == {}
    assert json_doc.metadata.permissions == []
    assert json_doc.metadata.properties == {}
    assert json_doc.metadata.quality == 1


@ml_mocker.router
def test_read_multiple_docs_full_metadata_without_content(ml):
    with ml_doc_mocker.scoped(fresh=False):
        ml_doc_mocker.mock_document(
            test_data.doc_full_metadata_body_part(
                "/some/dir/doc1.xml",
                MetadataSpec(collections=["xml"]),
                metadata_category=True,
            ),
            test_data.doc_full_metadata_body_part(
                "/some/dir/doc2.json",
                MetadataSpec(collections=["json"], quality=1),
                metadata_category=True,
            ),
        )
        uris = [
            "/some/dir/doc1.xml",
            "/some/dir/doc2.json",
        ]

        docs = ml.documents.read(uris, category=["metadata"])

    assert isinstance(docs, dict)
    assert len(docs) == 2

    xml_doc = docs["/some/dir/doc1.xml"]
    assert isinstance(xml_doc, MetadataDocument)
    assert xml_doc.uri == "/some/dir/doc1.xml"
    assert xml_doc.doc_type is None
    assert xml_doc.content is None
    assert xml_doc.metadata is not None
    assert xml_doc.temporal_collection is None
    assert xml_doc.metadata.collections == ["xml"]
    assert xml_doc.metadata.metadata_values == {}
    assert xml_doc.metadata.permissions == []
    assert xml_doc.metadata.properties == {}
    assert xml_doc.metadata.quality == 0

    json_doc = docs["/some/dir/doc2.json"]
    assert isinstance(json_doc, MetadataDocument)
    assert json_doc.uri == "/some/dir/doc2.json"
    assert json_doc.doc_type is None
    assert json_doc.content is None
    assert json_doc.metadata is not None
    assert json_doc.temporal_collection is None
    assert json_doc.metadata.collections == ["json"]
    assert json_doc.metadata.metadata_values == {}
    assert json_doc.metadata.permissions == []
    assert json_doc.metadata.properties == {}
    assert json_doc.metadata.quality == 1


@ml_mocker.router
def test_read_multiple_docs_single_metadata_category_without_content(ml):
    with ml_doc_mocker.scoped(fresh=False):
        ml_doc_mocker.mock_document(
            test_data.doc_metadata_body_part(
                "/some/dir/doc1.xml",
                MetadataSpec(collections=["xml"]),
            ),
            test_data.doc_metadata_body_part(
                "/some/dir/doc2.json",
                MetadataSpec(collections=["json"]),
            ),
        )
        uris = [
            "/some/dir/doc1.xml",
            "/some/dir/doc2.json",
        ]

        docs = ml.documents.read(uris, category=["collections"])

    assert isinstance(docs, dict)
    assert len(docs) == 2

    xml_doc = docs["/some/dir/doc1.xml"]
    assert isinstance(xml_doc, MetadataDocument)
    assert xml_doc.uri == "/some/dir/doc1.xml"
    assert xml_doc.doc_type is None
    assert xml_doc.content is None
    assert xml_doc.metadata is not None
    assert xml_doc.temporal_collection is None
    assert xml_doc.metadata.collections == ["xml"]
    assert xml_doc.metadata.metadata_values is None
    assert xml_doc.metadata.permissions is None
    assert xml_doc.metadata.properties is None
    assert xml_doc.metadata.quality is None

    json_doc = docs["/some/dir/doc2.json"]
    assert isinstance(json_doc, MetadataDocument)
    assert json_doc.uri == "/some/dir/doc2.json"
    assert json_doc.doc_type is None
    assert json_doc.content is None
    assert json_doc.metadata is not None
    assert json_doc.temporal_collection is None
    assert json_doc.metadata.collections == ["json"]
    assert json_doc.metadata.metadata_values is None
    assert json_doc.metadata.permissions is None
    assert json_doc.metadata.properties is None
    assert json_doc.metadata.quality is None


@ml_mocker.router
def test_read_multiple_docs_two_metadata_categories_without_content(ml):
    with ml_doc_mocker.scoped(fresh=False):
        ml_doc_mocker.mock_document(
            test_data.doc_metadata_body_part(
                "/some/dir/doc1.xml",
                MetadataSpec(collections=["xml"], quality=0),
            ),
            test_data.doc_metadata_body_part(
                "/some/dir/doc2.json",
                MetadataSpec(collections=["json"], quality=1),
            ),
        )
        uris = [
            "/some/dir/doc1.xml",
            "/some/dir/doc2.json",
        ]

        docs = ml.documents.read(uris, category=["collections", "quality"])

    assert isinstance(docs, dict)
    assert len(docs) == 2

    xml_doc = docs["/some/dir/doc1.xml"]
    assert isinstance(xml_doc, MetadataDocument)
    assert xml_doc.uri == "/some/dir/doc1.xml"
    assert xml_doc.doc_type is None
    assert xml_doc.content is None
    assert xml_doc.metadata is not None
    assert xml_doc.temporal_collection is None
    assert xml_doc.metadata.collections == ["xml"]
    assert xml_doc.metadata.metadata_values is None
    assert xml_doc.metadata.permissions is None
    assert xml_doc.metadata.properties is None
    assert xml_doc.metadata.quality == 0

    json_doc = docs["/some/dir/doc2.json"]
    assert isinstance(json_doc, MetadataDocument)
    assert json_doc.uri == "/some/dir/doc2.json"
    assert json_doc.doc_type is None
    assert json_doc.content is None
    assert json_doc.metadata is not None
    assert json_doc.temporal_collection is None
    assert json_doc.metadata.collections == ["json"]
    assert json_doc.metadata.metadata_values is None
    assert json_doc.metadata.permissions is None
    assert json_doc.metadata.properties is None
    assert json_doc.metadata.quality == 1


@ml_mocker.router
def test_read_multiple_docs_all_metadata_categories_without_content(ml):
    with ml_doc_mocker.scoped(fresh=False):
        ml_doc_mocker.mock_document(
            test_data.doc_full_metadata_body_part(
                "/some/dir/doc1.xml",
                MetadataSpec(collections=["xml"]),
            ),
            test_data.doc_full_metadata_body_part(
                "/some/dir/doc2.json",
                MetadataSpec(collections=["json"], quality=1),
            ),
        )
        uris = [
            "/some/dir/doc1.xml",
            "/some/dir/doc2.json",
        ]

        docs = ml.documents.read(
            uris,
            category=[
                "metadata-values",
                "collections",
                "permissions",
                "properties",
                "quality",
            ],
        )

    assert isinstance(docs, dict)
    assert len(docs) == 2

    xml_doc = docs["/some/dir/doc1.xml"]
    assert isinstance(xml_doc, MetadataDocument)
    assert xml_doc.uri == "/some/dir/doc1.xml"
    assert xml_doc.doc_type is None
    assert xml_doc.content is None
    assert xml_doc.metadata is not None
    assert xml_doc.temporal_collection is None
    assert xml_doc.metadata.collections == ["xml"]
    assert xml_doc.metadata.metadata_values == {}
    assert xml_doc.metadata.permissions == []
    assert xml_doc.metadata.properties == {}
    assert xml_doc.metadata.quality == 0

    json_doc = docs["/some/dir/doc2.json"]
    assert isinstance(json_doc, MetadataDocument)
    assert json_doc.uri == "/some/dir/doc2.json"
    assert json_doc.doc_type is None
    assert json_doc.content is None
    assert json_doc.metadata is not None
    assert json_doc.temporal_collection is None
    assert json_doc.metadata.collections == ["json"]
    assert json_doc.metadata.metadata_values == {}
    assert json_doc.metadata.permissions == []
    assert json_doc.metadata.properties == {}
    assert json_doc.metadata.quality == 1


@ml_mocker.router
def test_read_single_doc_using_custom_database(ml):
    uri = "/some/dir/doc1.xml"

    document = ml.documents.read(uri, database="Documents")

    assert isinstance(document, XMLDocument)
    assert document.uri == uri
    assert document.doc_type == DocumentType.XML
    assert isinstance(document.content, ElemTree.ElementTree)
    assert document.content.getroot().tag == "root"
    assert document.content.getroot().text is None
    assert document.content.getroot().attrib == {}
    assert document.temporal_collection is None
    assert document.metadata.given == set()


@ml_mocker.router
def test_read_multiple_docs_using_custom_database(ml):
    uris = [
        "/some/dir/doc1.xml",
        "/some/dir/doc2.json",
        "/some/dir/doc3.xqy",
        "/some/dir/doc4.zip",
    ]

    docs = ml.documents.read(uris, database="Documents")

    assert isinstance(docs, dict)
    assert len(docs) == 4

    xml_doc = docs["/some/dir/doc1.xml"]
    assert isinstance(xml_doc, XMLDocument)
    assert xml_doc.uri == "/some/dir/doc1.xml"
    assert xml_doc.doc_type == DocumentType.XML
    assert isinstance(xml_doc.content, ElemTree.ElementTree)
    assert xml_doc.content.getroot().tag == "root"
    assert xml_doc.content.getroot().text is None
    assert xml_doc.content.getroot().attrib == {}
    assert xml_doc.temporal_collection is None
    assert xml_doc.metadata.given == set()

    json_doc = docs["/some/dir/doc2.json"]
    assert isinstance(json_doc, JSONDocument)
    assert json_doc.uri == "/some/dir/doc2.json"
    assert json_doc.doc_type == DocumentType.JSON
    assert isinstance(json_doc.content, dict)
    assert json_doc.content == {"root": {"child": "data"}}
    assert json_doc.temporal_collection is None
    assert json_doc.metadata.given == set()

    xqy_doc = docs["/some/dir/doc3.xqy"]
    assert isinstance(xqy_doc, TextDocument)
    assert xqy_doc.uri == "/some/dir/doc3.xqy"
    assert xqy_doc.doc_type == DocumentType.TEXT
    assert isinstance(xqy_doc.content, str)
    assert xqy_doc.content == 'xquery version "1.0-ml";\n\nfn:current-date()'
    assert xqy_doc.temporal_collection is None
    assert xqy_doc.metadata.given == set()

    zip_content = zlib.compress(b'xquery version "1.0-ml";\n\nfn:current-date()')
    zip_doc = docs["/some/dir/doc4.zip"]
    assert isinstance(zip_doc, BinaryDocument)
    assert zip_doc.uri == "/some/dir/doc4.zip"
    assert zip_doc.doc_type == DocumentType.BINARY
    assert isinstance(zip_doc.content, bytes)
    assert zip_doc.content == zip_content
    assert zip_doc.temporal_collection is None
    assert zip_doc.metadata.given == set()


@respx.mock
def test_read_forwards_txid(ml):
    uri = "/some/dir/doc1.xml"

    mocker = MLRespXMocker(use_router=False)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", uri)
    mocker.with_request_param("txid", "txn-123")
    mocker.with_request_param("format", "json")
    mocker.with_get_side_effect(side_effect=ml_doc_mocker.get_documents_side_effect)

    ml.documents.read(uri, txid="txn-123")


@respx.mock
def test_read_forwards_transform_and_timestamp(ml):
    uri = "/some/dir/doc1.xml"

    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", uri)
    mocker.with_request_param("format", "json")
    mocker.with_request_param("transform", "tag")
    mocker.with_request_param("trans:tag", "x")
    mocker.with_request_param("timestamp", "17945705371973500")
    mocker.with_get_side_effect(side_effect=ml_doc_mocker.get_documents_side_effect)

    doc = ml.documents.read(
        uri,
        transform="tag",
        transform_params={"tag": "x"},
        timestamp="17945705371973500",
    )

    assert doc.uri == uri


@respx.mock
def test_read_accepts_timestamp_when_scoped_txid_is_cleared(ml):
    uri = "/some/dir/doc1.xml"

    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", uri)
    mocker.with_request_param("format", "json")
    mocker.with_request_param("timestamp", "17945705371973500")
    mocker.with_get_side_effect(side_effect=ml_doc_mocker.get_documents_side_effect)

    documents = ml.documents(txid="txn-123")
    doc = documents.read(uri, timestamp="17945705371973500", txid=None)

    assert doc.uri == uri


@ml_mocker.router
def test_create_xml_document_from_bytes(ml):
    uri = "/some/dir/doc1.xml"
    content = b"<root><child>data</child></root>"
    doc = XMLDocument(content, uri)

    ml.documents.write(doc, metadata_reset_ok=True)
    resp = _last_post_response()

    documents = resp["documents"]
    assert len(documents) == 1
    assert documents[0]["uri"] == uri
    assert documents[0]["mime-type"] == "application/xml"
    assert documents[0]["category"] == ["metadata", "content"]


@ml_mocker.router
def test_create_json_document_from_string(ml):
    uri = "/some/dir/doc2.json"
    content = '{"root":{"child":"data"}}'
    doc = JSONDocument(content, uri)

    ml.documents.write(doc, metadata_reset_ok=True)
    resp = _last_post_response()

    documents = resp["documents"]
    assert len(documents) == 1
    assert documents[0]["uri"] == uri
    assert documents[0]["mime-type"] == "application/json"
    assert documents[0]["category"] == ["metadata", "content"]


@ml_mocker.router
def test_create_xml_document(ml):
    uri = "/some/dir/doc1.xml"
    content_str = "<root><child>data</child></root>"
    content = ElemTree.ElementTree(ElemTree.fromstring(content_str))
    doc = XMLDocument(content, uri)

    ml.documents.write(doc, metadata_reset_ok=True)
    resp = _last_post_response()

    documents = resp["documents"]
    assert len(documents) == 1
    assert documents[0]["uri"] == uri
    assert documents[0]["mime-type"] == "application/xml"
    assert documents[0]["category"] == ["metadata", "content"]


@ml_mocker.router
def test_create_json_document(ml):
    uri = "/some/dir/doc2.json"
    content = {"root": {"child": "data"}}
    doc = JSONDocument(content, uri)

    ml.documents.write(doc, metadata_reset_ok=True)
    resp = _last_post_response()

    documents = resp["documents"]
    assert len(documents) == 1
    assert documents[0]["uri"] == uri
    assert documents[0]["mime-type"] == "application/json"
    assert documents[0]["category"] == ["metadata", "content"]


@ml_mocker.router
def test_create_text_document(ml):
    uri = "/some/dir/doc3.xqy"
    content = 'xquery version "1.0-ml";\n\nfn:current-date()'
    doc = TextDocument(content, uri)

    ml.documents.write(doc, metadata_reset_ok=True)
    resp = _last_post_response()

    documents = resp["documents"]
    assert len(documents) == 1
    assert documents[0]["uri"] == uri
    assert documents[0]["mime-type"] == "application/vnd.marklogic-xdmp"
    assert documents[0]["category"] == ["metadata", "content"]


@ml_mocker.router
def test_create_binary_document(ml):
    uri = "/some/dir/doc4.zip"
    content = zlib.compress(b'xquery version "1.0-ml";\n\nfn:current-date()')
    doc = BinaryDocument(content, uri)

    ml.documents.write(doc, metadata_reset_ok=True)
    resp = _last_post_response()

    documents = resp["documents"]
    assert len(documents) == 1
    assert documents[0]["uri"] == uri
    assert documents[0]["mime-type"] == "application/zip"
    assert documents[0]["category"] == ["metadata", "content"]


@respx.mock
def test_create_metadata_document_when_doc_exists(ml):
    uri = "/some/dir/doc1.xml"
    doc = MetadataDocument(uri, Metadata(collections=["test-collection"]))
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url("http://localhost:8000/v1/documents")
    ml_mocker.with_method("PUT")
    ml_mocker.with_request_param("uri", uri)
    ml_mocker.with_request_param("category", "collections")
    ml_mocker.with_response_code(204)
    ml_mocker.with_empty_response_body()
    route = ml_mocker.mock_response()

    result = ml.documents.write(doc)

    assert result is None
    assert json.loads(route.calls.last.request.content) == {
        "collections": ["test-collection"],
    }


@respx.mock
def test_create_metadata_document_when_doc_does_not_exists(ml):
    uri = "/some/dir/doc1.xml"
    doc = MetadataDocument(uri, Metadata(collections=["test-collection"]))
    message = (
        "RESTAPI-NODOCUMENT: (err:FOER0000) Resource or document does not exist:  "
        f"category: collections message: {uri}"
    )
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url("http://localhost:8000/v1/documents")
    ml_mocker.with_method("PUT")
    ml_mocker.with_request_param("uri", uri)
    ml_mocker.with_request_param("category", "collections")
    ml_mocker.with_response_code(404)
    ml_mocker.with_response_body(
        {
            "errorResponse": {
                "statusCode": 404,
                "status": "Not Found",
                "messageCode": "RESTAPI-NODOCUMENT",
                "message": message,
            },
        },
    )
    ml_mocker.mock_response()

    with pytest.raises(MarkLogicError) as err:
        ml.documents.write(doc)

    assert err.value.args[0] == f"[404 Not Found] (RESTAPI-NODOCUMENT) {message}"


@ml_mocker.router
def test_create_multiple_documents(ml):
    doc_1_uri = "/some/dir/doc1.xml"
    doc_1_content_str = "<root><child>data</child></root>"
    doc_1_content = ElemTree.ElementTree(ElemTree.fromstring(doc_1_content_str))
    doc_1 = XMLDocument(doc_1_content, doc_1_uri)

    doc_2_uri = "/some/dir/doc2.json"
    doc_2_content = {"root": {"child": "data"}}
    doc_2 = JSONDocument(doc_2_content, doc_2_uri)

    doc_3_uri = "/some/dir/doc3.xqy"
    doc_3_content = 'xquery version "1.0-ml";\n\nfn:current-date()'
    doc_3 = TextDocument(doc_3_content, doc_3_uri)

    doc_4_uri = "/some/dir/doc4.zip"
    doc_4_content = zlib.compress(b'xquery version "1.0-ml";\n\nfn:current-date()')
    doc_4 = BinaryDocument(doc_4_content, doc_4_uri)

    ml.documents.write([doc_1, doc_2, doc_3, doc_4], metadata_reset_ok=True)
    resp = _last_post_response()

    documents = resp["documents"]
    assert len(documents) == 4

    doc_1_info = next(
        doc_info for doc_info in documents if doc_info["uri"].endswith(".xml")
    )
    assert doc_1_info["uri"] == doc_1_uri
    assert doc_1_info["mime-type"] == "application/xml"
    assert doc_1_info["category"] == ["metadata", "content"]

    doc_2_info = next(
        doc_info for doc_info in documents if doc_info["uri"].endswith(".json")
    )
    assert doc_2_info["uri"] == doc_2_uri
    assert doc_2_info["mime-type"] == "application/json"
    assert doc_2_info["category"] == ["metadata", "content"]

    doc_3_info = next(
        doc_info for doc_info in documents if doc_info["uri"].endswith(".xqy")
    )
    assert doc_3_info["uri"] == doc_3_uri
    assert doc_3_info["mime-type"] == "application/vnd.marklogic-xdmp"
    assert doc_3_info["category"] == ["metadata", "content"]

    doc_4_info = next(
        doc_info for doc_info in documents if doc_info["uri"].endswith(".zip")
    )
    assert doc_4_info["uri"] == doc_4_uri
    assert doc_4_info["mime-type"] == "application/zip"
    assert doc_4_info["category"] == ["metadata", "content"]


@ml_mocker.router
def test_create_xml_document_with_raw_bytes_metadata(ml):
    uri = "/some/dir/doc1.xml"
    content = b"<root><child>data</child></root>"
    metadata = b'{"collections": ["test-collection"]}'
    doc = XMLDocument(content, uri, metadata)

    ml.documents.write(doc, metadata_reset_ok=True)
    resp = _last_post_response()

    documents = resp["documents"]
    assert len(documents) == 1
    assert documents[0]["uri"] == uri
    assert documents[0]["mime-type"] == "application/xml"
    assert documents[0]["category"] == ["metadata", "content"]


@ml_mocker.router
def test_create_xml_document_with_raw_string_metadata(ml):
    uri = "/some/dir/doc1.xml"
    content = "<root><child>data</child></root>"
    metadata = '{"collections": ["test-collection"]}'
    doc = XMLDocument(content, uri, metadata)

    ml.documents.write(doc, metadata_reset_ok=True)
    resp = _last_post_response()

    documents = resp["documents"]
    assert len(documents) == 1
    assert documents[0]["uri"] == uri
    assert documents[0]["mime-type"] == "application/xml"
    assert documents[0]["category"] == ["metadata", "content"]


@ml_mocker.router
def test_create_xml_document_with_metadata(ml):
    uri = "/some/dir/doc1.xml"
    content_str = "<root><child>data</child></root>"
    content = ElemTree.ElementTree(ElemTree.fromstring(content_str))
    metadata = Metadata(collections=["test-collection"])
    doc = XMLDocument(content, uri, metadata)

    ml.documents.write(doc, metadata_reset_ok=True)
    resp = _last_post_response()

    documents = resp["documents"]
    assert len(documents) == 1
    assert documents[0]["uri"] == uri
    assert documents[0]["mime-type"] == "application/xml"
    assert documents[0]["category"] == ["metadata", "content"]


@ml_mocker.router
def test_create_json_document_with_metadata(ml):
    uri = "/some/dir/doc2.json"
    content = {"root": {"child": "data"}}
    metadata = Metadata(collections=["test-collection"])
    doc = JSONDocument(content, uri, metadata)

    ml.documents.write(doc, metadata_reset_ok=True)
    resp = _last_post_response()

    documents = resp["documents"]
    assert len(documents) == 1
    assert documents[0]["uri"] == uri
    assert documents[0]["mime-type"] == "application/json"
    assert documents[0]["category"] == ["metadata", "content"]


@ml_mocker.router
def test_create_text_document_with_metadata(ml):
    uri = "/some/dir/doc3.xqy"
    content = 'xquery version "1.0-ml";\n\nfn:current-date()'
    metadata = Metadata(collections=["test-collection"])
    doc = TextDocument(content, uri, metadata)

    ml.documents.write(doc, metadata_reset_ok=True)
    resp = _last_post_response()

    documents = resp["documents"]
    assert len(documents) == 1
    assert documents[0]["uri"] == uri
    assert documents[0]["mime-type"] == "application/vnd.marklogic-xdmp"
    assert documents[0]["category"] == ["metadata", "content"]


@ml_mocker.router
def test_create_binary_document_with_metadata(ml):
    uri = "/some/dir/doc4.zip"
    content = zlib.compress(b'xquery version "1.0-ml";\n\nfn:current-date()')
    metadata = Metadata(collections=["test-collection"])
    doc = BinaryDocument(content, uri, metadata)

    ml.documents.write(doc, metadata_reset_ok=True)
    resp = _last_post_response()

    documents = resp["documents"]
    assert len(documents) == 1
    assert documents[0]["uri"] == uri
    assert documents[0]["mime-type"] == "application/zip"
    assert documents[0]["category"] == ["metadata", "content"]


@ml_mocker.router
def test_create_multiple_documents_with_metadata(ml):
    metadata = Metadata(collections=["test-collection"])

    doc_1_uri = "/some/dir/doc1.xml"
    doc_1_content_str = "<root><child>data</child></root>"
    doc_1_content = ElemTree.ElementTree(ElemTree.fromstring(doc_1_content_str))
    doc_1 = XMLDocument(doc_1_content, doc_1_uri, metadata)

    doc_2_uri = "/some/dir/doc2.json"
    doc_2_content = {"root": {"child": "data"}}
    doc_2 = JSONDocument(doc_2_content, doc_2_uri, metadata)

    doc_3_uri = "/some/dir/doc3.xqy"
    doc_3_content = 'xquery version "1.0-ml";\n\nfn:current-date()'
    doc_3 = TextDocument(doc_3_content, doc_3_uri, metadata)

    doc_4_uri = "/some/dir/doc4.zip"
    doc_4_content = zlib.compress(b'xquery version "1.0-ml";\n\nfn:current-date()')
    doc_4 = BinaryDocument(doc_4_content, doc_4_uri, metadata)

    ml.documents.write([doc_1, doc_2, doc_3, doc_4], metadata_reset_ok=True)
    resp = _last_post_response()

    documents = resp["documents"]
    assert len(documents) == 4

    doc_1_info = next(
        doc_info for doc_info in documents if doc_info["uri"].endswith(".xml")
    )
    assert doc_1_info["uri"] == doc_1_uri
    assert doc_1_info["mime-type"] == "application/xml"
    assert doc_1_info["category"] == ["metadata", "content"]

    doc_2_info = next(
        doc_info for doc_info in documents if doc_info["uri"].endswith(".json")
    )
    assert doc_2_info["uri"] == doc_2_uri
    assert doc_2_info["mime-type"] == "application/json"
    assert doc_2_info["category"] == ["metadata", "content"]

    doc_3_info = next(
        doc_info for doc_info in documents if doc_info["uri"].endswith(".xqy")
    )
    assert doc_3_info["uri"] == doc_3_uri
    assert doc_3_info["mime-type"] == "application/vnd.marklogic-xdmp"
    assert doc_3_info["category"] == ["metadata", "content"]

    doc_4_info = next(
        doc_info for doc_info in documents if doc_info["uri"].endswith(".zip")
    )
    assert doc_4_info["uri"] == doc_4_uri
    assert doc_4_info["mime-type"] == "application/zip"
    assert doc_4_info["category"] == ["metadata", "content"]


@ml_mocker.router
def test_create_single_document_with_default_metadata(ml):
    default_metadata = Metadata(collections=["test-collection"])

    uri = "/some/dir/doc1.xml"
    content = b"<root><child>data</child></root>"
    doc = XMLDocument(content, uri)

    ml.documents.write([default_metadata, doc], metadata_reset_ok=True)
    resp = _last_post_response()

    documents = resp["documents"]
    assert len(documents) == 1
    assert documents[0]["uri"] == uri
    assert documents[0]["mime-type"] == "application/xml"
    assert documents[0]["category"] == ["metadata", "content"]


@ml_mocker.router
def test_create_multiple_documents_with_default_metadata(ml):
    default_metadata = Metadata(collections=["test-collection"])

    doc_1_uri = "/some/dir/doc1.xml"
    doc_1_content_str = "<root><child>data</child></root>"
    doc_1_content = ElemTree.ElementTree(ElemTree.fromstring(doc_1_content_str))
    doc_1 = XMLDocument(doc_1_content, doc_1_uri)

    doc_2_uri = "/some/dir/doc2.json"
    doc_2_content = {"root": {"child": "data"}}
    doc_2 = JSONDocument(doc_2_content, doc_2_uri)

    doc_3_uri = "/some/dir/doc3.xqy"
    doc_3_content = 'xquery version "1.0-ml";\n\nfn:current-date()'
    doc_3 = TextDocument(doc_3_content, doc_3_uri)

    doc_4_uri = "/some/dir/doc4.zip"
    doc_4_content = zlib.compress(b'xquery version "1.0-ml";\n\nfn:current-date()')
    doc_4 = BinaryDocument(doc_4_content, doc_4_uri)

    ml.documents.write(
        [default_metadata, doc_1, doc_2, doc_3, doc_4],
        metadata_reset_ok=True,
    )
    resp = _last_post_response()

    documents = resp["documents"]
    assert len(documents) == 4

    doc_1_info = next(
        doc_info for doc_info in documents if doc_info["uri"].endswith(".xml")
    )
    assert doc_1_info["uri"] == doc_1_uri
    assert doc_1_info["mime-type"] == "application/xml"
    assert doc_1_info["category"] == ["metadata", "content"]

    doc_2_info = next(
        doc_info for doc_info in documents if doc_info["uri"].endswith(".json")
    )
    assert doc_2_info["uri"] == doc_2_uri
    assert doc_2_info["mime-type"] == "application/json"
    assert doc_2_info["category"] == ["metadata", "content"]

    doc_3_info = next(
        doc_info for doc_info in documents if doc_info["uri"].endswith(".xqy")
    )
    assert doc_3_info["uri"] == doc_3_uri
    assert doc_3_info["mime-type"] == "application/vnd.marklogic-xdmp"
    assert doc_3_info["category"] == ["metadata", "content"]

    doc_4_info = next(
        doc_info for doc_info in documents if doc_info["uri"].endswith(".zip")
    )
    assert doc_4_info["uri"] == doc_4_uri
    assert doc_4_info["mime-type"] == "application/zip"
    assert doc_4_info["category"] == ["metadata", "content"]


@ml_mocker.router
def test_create_only_default_metadata(ml):
    default_metadata = Metadata(collections=["test-collection"])

    ml.documents.write(default_metadata, metadata_reset_ok=True)
    resp = _last_post_response()

    documents = resp["documents"]
    assert len(documents) == 0


@ml_mocker.router
def test_create_single_document_using_custom_database(ml):
    uri = "/some/dir/doc1.xml"
    content = b"<root><child>data</child></root>"
    doc = XMLDocument(content, uri)

    ml.documents.write(doc, database="Documents", metadata_reset_ok=True)
    resp = _last_post_response()

    documents = resp["documents"]
    assert len(documents) == 1
    assert documents[0]["uri"] == uri
    assert documents[0]["mime-type"] == "application/xml"
    assert documents[0]["category"] == ["metadata", "content"]


@ml_mocker.router
def test_create_multiple_documents_using_custom_database(ml):
    doc_1_uri = "/some/dir/doc1.xml"
    doc_1_content_str = "<root><child>data</child></root>"
    doc_1_content = ElemTree.ElementTree(ElemTree.fromstring(doc_1_content_str))
    doc_1 = XMLDocument(doc_1_content, doc_1_uri)

    doc_2_uri = "/some/dir/doc2.json"
    doc_2_content = {"root": {"child": "data"}}
    doc_2 = JSONDocument(doc_2_content, doc_2_uri)

    doc_3_uri = "/some/dir/doc3.xqy"
    doc_3_content = 'xquery version "1.0-ml";\n\nfn:current-date()'
    doc_3 = TextDocument(doc_3_content, doc_3_uri)

    doc_4_uri = "/some/dir/doc4.zip"
    doc_4_content = zlib.compress(b'xquery version "1.0-ml";\n\nfn:current-date()')
    doc_4 = BinaryDocument(doc_4_content, doc_4_uri)

    ml.documents.write(
        [doc_1, doc_2, doc_3, doc_4],
        database="Documents",
        metadata_reset_ok=True,
    )
    resp = _last_post_response()

    documents = resp["documents"]
    assert len(documents) == 4

    doc_1_info = next(
        doc_info for doc_info in documents if doc_info["uri"].endswith(".xml")
    )
    assert doc_1_info["uri"] == doc_1_uri
    assert doc_1_info["mime-type"] == "application/xml"
    assert doc_1_info["category"] == ["metadata", "content"]

    doc_2_info = next(
        doc_info for doc_info in documents if doc_info["uri"].endswith(".json")
    )
    assert doc_2_info["uri"] == doc_2_uri
    assert doc_2_info["mime-type"] == "application/json"
    assert doc_2_info["category"] == ["metadata", "content"]

    doc_3_info = next(
        doc_info for doc_info in documents if doc_info["uri"].endswith(".xqy")
    )
    assert doc_3_info["uri"] == doc_3_uri
    assert doc_3_info["mime-type"] == "application/vnd.marklogic-xdmp"
    assert doc_3_info["category"] == ["metadata", "content"]

    doc_4_info = next(
        doc_info for doc_info in documents if doc_info["uri"].endswith(".zip")
    )
    assert doc_4_info["uri"] == doc_4_uri
    assert doc_4_info["mime-type"] == "application/zip"
    assert doc_4_info["category"] == ["metadata", "content"]


@respx.mock
def test_write_forwards_txid(ml):
    doc = XMLDocument(b"<root/>", "/some/dir/doc1.xml")
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url("http://localhost:8000/v1/documents")
    ml_mocker.with_method("PUT")
    ml_mocker.with_request_param("uri", "/some/dir/doc1.xml")
    ml_mocker.with_request_param("txid", "txn-123")
    ml_mocker.with_response_code(201)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()

    ml.documents.write(doc, txid="txn-123")


@respx.mock
def test_create_document_with_temporal_collection(ml):
    doc = XMLDocument(b"<root/>", "/some/dir/doc1.xml")
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("txid", "txn-123")
    mocker.with_request_param("temporal-collection", "temporal-collection")
    mocker.with_post_side_effect(side_effect=ml_doc_mocker.post_documents_side_effect)

    ml.documents.write(
        doc,
        temporal_collection="temporal-collection",
        metadata_reset_ok=True,
        txid="txn-123",
    )


@respx.mock
def test_write_forwards_transform_and_system_time(ml):
    doc = XMLDocument(b"<root/>", "/some/dir/doc1.xml")

    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("transform", "tag")
    mocker.with_request_param("trans:tag", "w")
    mocker.with_request_param("temporal-collection", "temporal-collection")
    mocker.with_request_param("system-time", "2026-11-13T00:00:00Z")
    mocker.with_post_side_effect(side_effect=ml_doc_mocker.post_documents_side_effect)

    ml.documents.write(
        doc,
        metadata_reset_ok=True,
        transform="tag",
        transform_params={"tag": "w"},
        temporal_collection="temporal-collection",
        system_time="2026-11-13T00:00:00Z",
    )

    assert respx.calls.call_count == 1


@respx.mock
def test_write_accepts_document_with_the_same_temporal_collection(ml):
    doc = XMLDocument(b"<root/>", "/some/dir/doc1.xml", temporal_collection="tc")

    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("temporal-collection", "tc")
    mocker.with_post_side_effect(side_effect=ml_doc_mocker.post_documents_side_effect)

    ml.documents.write(doc, temporal_collection="tc", metadata_reset_ok=True)

    assert respx.calls.call_count == 1


@pytest.mark.parametrize(
    ("call_value", "shown"),
    [(None, "None"), ("other", "'other'")],
)
@respx.mock
def test_write_rejects_document_with_another_temporal_collection(
    ml,
    call_value,
    shown,
):
    docs = [
        XMLDocument(b"<root/>", "/some/dir/doc1.xml"),
        XMLDocument(b"<root/>", "/some/dir/doc2.xml", temporal_collection="tc"),
    ]

    with pytest.raises(WrongParametersError, match="belongs to temporal") as err:
        ml.documents.write(docs, temporal_collection=call_value)

    assert str(err.value) == (
        "Document [/some/dir/doc2.xml] belongs to temporal collection [tc], but "
        f"the write uses temporal_collection={shown}; pass "
        "temporal_collection='tc' to write it as a temporal document"
    )
    assert respx.calls.call_count == 0


@ml_mocker.router
def test_read_sets_temporal_collection(ml):
    uri = "/some/dir/doc1.xml"

    document = ml.documents.read(uri, temporal_collection="tc")
    docs = ml.documents.read([uri])

    assert document.temporal_collection == "tc"
    assert docs[uri].temporal_collection is None


@ml_mocker.router
def test_read_metadata_only_sets_temporal_collection(ml):
    with ml_doc_mocker.scoped(fresh=False):
        ml_doc_mocker.mock_document(
            test_data.doc_metadata_body_part(
                "/some/dir/doc1.xml",
                MetadataSpec(collections=["xml"]),
            ),
        )
        document = ml.documents.read(
            "/some/dir/doc1.xml",
            category=["collections"],
            temporal_collection="tc",
        )

    assert document.temporal_collection == "tc"


@respx.mock
def test_delete_preserves_bodyless_http_failure(ml):
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", "/example.json")
    mocker.with_response_code(403)
    mocker.with_empty_response_body()
    route = mocker.mock_delete()

    with pytest.raises(httpx.HTTPStatusError) as raised:
        ml.documents.delete("/example.json")

    assert route.call_count == 1
    assert raised.value.response.url == route.calls.last.request.url
    assert raised.value.response.status_code == 403


@respx.mock
def test_delete_single_document(ml):
    uri = "/some/dir/doc1.xml"

    mocker = MLRespXMocker(use_router=False)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", uri)
    mocker.with_response_code(204)
    mocker.with_empty_response_body()
    mocker.mock_delete()

    try:
        ml.documents.delete(uri)
    except MarkLogicError as err:
        pytest.fail(str(err))


@respx.mock
def test_delete_multiple_documents(ml):
    uris = [
        "/some/dir/doc1.xml",
        "/some/dir/doc2.json",
        "/some/dir/doc3.xqy",
        "/some/dir/doc4.zip",
    ]

    mocker = MLRespXMocker(use_router=False)
    mocker.with_url("http://localhost:8000/v1/documents")
    for uri in uris:
        mocker.with_request_param("uri", uri)
    mocker.with_response_code(204)
    mocker.with_empty_response_body()
    mocker.mock_delete()

    try:
        ml.documents.delete(uris)
    except MarkLogicError as err:
        pytest.fail(str(err))


@respx.mock
def test_delete_batches_preserve_request_timeout(ml):
    uris = [f"/{index}-" + "x" * 1024 for index in range(60)]
    mocker = MLRespXMocker(use_router=False)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_response_code(204)
    mocker.with_empty_response_body()
    route = mocker.mock_delete()

    ml.documents.delete(uris, timeout=2)

    assert route.call_count > 1
    assert all(
        call.request.extensions["timeout"] == httpx.Timeout(2).as_dict()
        for call in route.calls
    )


@respx.mock
def test_delete_document_with_single_category(ml):
    uri = "/some/dir/doc1.xml"

    mocker = MLRespXMocker(use_router=False)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", uri)
    mocker.with_request_param("category", "collections")
    mocker.with_response_code(204)
    mocker.with_empty_response_body()
    mocker.mock_delete()

    try:
        ml.documents.delete(uri, category="collections")
    except MarkLogicError as err:
        pytest.fail(str(err))


@respx.mock
def test_delete_document_with_multiple_categories(ml):
    uri = "/some/dir/doc1.xml"

    mocker = MLRespXMocker(use_router=False)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", uri)
    mocker.with_request_param("category", "properties")
    mocker.with_request_param("category", "collections")
    mocker.with_response_code(204)
    mocker.with_empty_response_body()
    mocker.mock_delete()

    try:
        ml.documents.delete(uri, category=["properties", "collections"])
    except MarkLogicError as err:
        pytest.fail(str(err))


@respx.mock
def test_delete_document_with_single_category_enum(ml):
    uri = "/some/dir/doc1.xml"

    mocker = MLRespXMocker(use_router=False)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", uri)
    mocker.with_request_param("category", "collections")
    mocker.with_response_code(204)
    mocker.with_empty_response_body()
    mocker.mock_delete()

    try:
        ml.documents.delete(uri, category=Category.COLLECTIONS)
    except MarkLogicError as err:
        pytest.fail(str(err))


@respx.mock
def test_delete_document_with_multiple_category_enums(ml):
    uri = "/some/dir/doc1.xml"

    mocker = MLRespXMocker(use_router=False)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", uri)
    mocker.with_request_param("category", "properties")
    mocker.with_request_param("category", "collections")
    mocker.with_response_code(204)
    mocker.with_empty_response_body()
    mocker.mock_delete()

    try:
        ml.documents.delete(
            uri,
            category=[Category.PROPERTIES, Category.COLLECTIONS],
        )
    except MarkLogicError as err:
        pytest.fail(str(err))


@respx.mock
def test_delete_document_with_custom_database(ml):
    uri = "/some/dir/doc1.xml"

    mocker = MLRespXMocker(use_router=False)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", uri)
    mocker.with_request_param("database", "Documents")
    mocker.with_response_code(204)
    mocker.with_empty_response_body()
    mocker.mock_delete()

    try:
        ml.documents.delete(uri, database="Documents")
    except MarkLogicError as err:
        pytest.fail(str(err))


@respx.mock
def test_delete_document_with_non_existing_database(ml):
    uri = "/some/dir/doc1.xml"

    response_body_path = resources_utils.get_test_resource_path(
        __file__,
        "test-delete-document-with-non-existing-database.xml",
    )

    mocker = MLRespXMocker(use_router=False)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", uri)
    mocker.with_request_param("database", "Document")
    mocker.with_response_content_type("application/xml; charset=UTF-8")
    mocker.with_response_code(404)
    mocker.with_response_body(Path(response_body_path).read_bytes())
    mocker.mock_delete()

    with pytest.raises(MarkLogicError) as err:
        ml.documents.delete(uri, database="Document")

    expected_error = (
        "[404 Not Found] (XDMP-NOSUCHDB) XDMP-NOSUCHDB: No such database Document"
    )
    assert err.value.args[0] == expected_error


@respx.mock
def test_delete_forwards_txid(ml):
    uri = "/some/dir/doc1.xml"

    mocker = MLRespXMocker(use_router=False)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", uri)
    mocker.with_request_param("txid", "txn-123")
    mocker.with_response_code(204)
    mocker.with_empty_response_body()
    mocker.mock_delete()

    try:
        ml.documents.delete(uri, txid="txn-123")
    except MarkLogicError as err:
        pytest.fail(str(err))


@respx.mock
def test_delete_document_with_temporal_collection(ml):
    uri = "/some/dir/doc1.xml"

    mocker = MLRespXMocker(use_router=False)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", uri)
    mocker.with_request_param("temporal-collection", "temporal-collection")
    mocker.with_response_header(
        "x-marklogic-system-time",
        "2023-11-28T06:46:51.297376Z",
    )
    mocker.with_response_code(204)
    mocker.with_empty_response_body()
    mocker.mock_delete()

    try:
        ml.documents.delete(uri, temporal_collection="temporal-collection")
    except MarkLogicError as err:
        pytest.fail(str(err))


@respx.mock
def test_delete_document_with_wipe_temporal(ml):
    uri = "/some/dir/doc1.xml"

    mocker = MLRespXMocker(use_router=False)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", uri)
    mocker.with_request_param("temporal-collection", "temporal-collection")
    mocker.with_request_param("result", "wiped")
    mocker.with_response_header(
        "x-marklogic-system-time",
        "2023-11-28T09:02:48.09751Z",
    )
    mocker.with_response_code(204)
    mocker.with_empty_response_body()
    mocker.mock_delete()

    try:
        ml.documents.delete(
            uri,
            temporal_collection="temporal-collection",
            wipe_temporal=True,
        )
    except MarkLogicError as err:
        pytest.fail(str(err))


@ml_mocker.router
def test_read_stream_single_uri(ml):
    uri = "/some/dir/doc1.xml"

    docs = list(ml.documents.read_stream([uri]))

    assert len(docs) == 1

    document = docs[0]
    assert isinstance(document, XMLDocument)
    assert document.uri == uri
    assert document.doc_type == DocumentType.XML
    assert isinstance(document.content, ElemTree.ElementTree)
    assert document.content.getroot().tag == "root"
    assert document.temporal_collection is None
    assert document.metadata.given == set()


@ml_mocker.router
def test_read_stream_multiple_uris(ml):
    uris = [
        "/some/dir/doc1.xml",
        "/some/dir/doc2.json",
        "/some/dir/doc3.xqy",
        "/some/dir/doc4.zip",
    ]

    docs = list(ml.documents.read_stream(uris))

    assert len(docs) == 4
    assert any(isinstance(doc, XMLDocument) for doc in docs)
    assert any(isinstance(doc, JSONDocument) for doc in docs)
    assert any(isinstance(doc, TextDocument) for doc in docs)
    assert any(isinstance(doc, BinaryDocument) for doc in docs)


@ml_mocker.router
def test_read_stream_single_uri_is_not_batched(ml):
    uri = "/some/dir/doc1.xml"

    docs = list(ml.documents.read_stream(uri))

    assert len(docs) == 1
    assert ml_mocker.router.calls.call_count == 1


@ml_mocker.router
def test_read_stream_many_uris_are_batched(ml):
    uris = [f"/some/dir/doc{i:04d}.xml" for i in range(2000)]
    with ml_doc_mocker.scoped():
        ml_doc_mocker.mock_document(*(test_data.xml_doc_body_part(uri) for uri in uris))

        docs = list(ml.documents.read_stream(uris))

    assert len(docs) == 2000
    assert ml_mocker.router.calls.call_count > 1


@ml_mocker.router
def test_read_stream_sends_transform_and_timestamp_with_every_batch(ml):
    uris = [f"/some/dir/doc{i:04d}.xml" for i in range(2000)]
    with ml_doc_mocker.scoped():
        ml_doc_mocker.mock_document(*(test_data.xml_doc_body_part(uri) for uri in uris))

        docs = list(
            ml.documents.read_stream(
                uris,
                transform="tag",
                transform_params={"tag": "x"},
                timestamp="17945705371973500",
            ),
        )

    assert len(docs) == 2000
    assert ml_mocker.router.calls.call_count > 1
    for call in ml_mocker.router.calls:
        params = call.request.url.params
        assert params["timestamp"] == "17945705371973500"
        assert params["transform"] == "tag"
        assert params["trans:tag"] == "x"


@ml_mocker.router
def test_delete_single_uri_is_not_batched(ml):
    uri = "/some/dir/doc1.xml"

    ml.documents.delete(uri)

    assert ml_mocker.router.calls.call_count == 1


@ml_mocker.router
def test_delete_many_uris_are_batched(ml):
    uris = [f"/some/dir/doc{i:04d}.xml" for i in range(2000)]

    ml.documents.delete(uris)

    assert ml_mocker.router.calls.call_count > 1


@respx.mock
def test_exists_returns_true_for_existing_document(ml):
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", "/some/dir/doc2.json")
    mocker.with_response_code(200)
    mocker.with_response_content_type("application/json; charset=utf-8")
    mocker.with_response_header("vnd.marklogic.document-format", "json")
    mocker.with_response_header("ML-Effective-Timestamp", "17955379202442950")
    mocker.with_empty_response_body()
    mocker.mock_head()

    assert ml.documents.exists("/some/dir/doc2.json") is True


@respx.mock
def test_exists_returns_false_for_missing_document(ml):
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", "/some/dir/doc5.json")
    mocker.with_response_code(404)
    mocker.with_response_content_type("application/json; charset=UTF-8")
    mocker.with_empty_response_body()
    mocker.mock_head()

    assert ml.documents.exists("/some/dir/doc5.json") is False


@respx.mock
def test_exists_raises_http_status_error_for_an_error_status(ml):
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", "/some/dir/doc2.json")
    mocker.with_request_param("database", "NoSuchDatabase")
    mocker.with_response_code(400)
    mocker.with_response_content_type("application/json; charset=UTF-8")
    mocker.with_empty_response_body()
    route = mocker.mock_head()

    with pytest.raises(httpx.HTTPStatusError) as raised:
        ml.documents.exists("/some/dir/doc2.json", database="NoSuchDatabase")

    assert str(raised.value) == (
        "Client error '400 Bad Request' for url "
        "'http://localhost:8000/v1/documents"
        "?uri=%2Fsome%2Fdir%2Fdoc2.json&database=NoSuchDatabase'\n"
        "For more information check: "
        "https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/400"
    )
    assert raised.value.response.url == route.calls.last.request.url


@respx.mock
def test_exists_raises_marklogic_error_for_an_unexpected_success(ml):
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", "/some/dir/doc2.json")
    mocker.with_response_code(204)
    mocker.with_empty_response_body()
    mocker.mock_head()

    with pytest.raises(MarkLogicError) as raised:
        ml.documents.exists("/some/dir/doc2.json")

    assert str(raised.value) == (
        "Expected 200 OK or 404 Not Found when checking a document, got 204."
    )


@respx.mock
def test_exists_preserves_request_timeout(ml):
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", "/some/dir/doc2.json")
    mocker.with_response_code(200)
    mocker.with_response_content_type("application/json; charset=utf-8")
    mocker.with_response_header("vnd.marklogic.document-format", "json")
    mocker.with_response_header("ML-Effective-Timestamp", "17955379202442950")
    mocker.with_empty_response_body()
    route = mocker.mock_head()

    ml.documents.exists("/some/dir/doc2.json", timeout=2)

    assert route.calls.last.request.extensions["timeout"] == httpx.Timeout(2).as_dict()


@respx.mock
def test_read_without_scope():
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", "/some/dir/doc1.xml")
    mocker.with_request_param("format", "json")
    mocker.with_get_side_effect(ml_doc_mocker.get_documents_side_effect)

    with MLClient() as ml:
        documents = ml.documents
        result = documents.read("/some/dir/doc1.xml")

    assert result.uri == "/some/dir/doc1.xml"


@respx.mock
def test_read_with_scope_kwargs():
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", "/some/dir/doc1.xml")
    mocker.with_request_param("format", "json")
    mocker.with_request_param("database", "request-db")
    mocker.with_request_param("txid", "request-tx")
    mocker.with_get_side_effect(ml_doc_mocker.get_documents_side_effect)

    with MLClient() as ml:
        documents = ml.documents
        result = documents.read(
            "/some/dir/doc1.xml",
            database="request-db",
            txid="request-tx",
        )

    assert result.uri == "/some/dir/doc1.xml"


@respx.mock
def test_read_inherits_service_scope():
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", "/some/dir/doc1.xml")
    mocker.with_request_param("format", "json")
    mocker.with_request_param("database", "service-db")
    mocker.with_request_param("txid", "service-tx")
    mocker.with_get_side_effect(ml_doc_mocker.get_documents_side_effect)

    with MLClient() as ml:
        documents = ml.documents(database="service-db", txid="service-tx")
        result = documents.read("/some/dir/doc1.xml")

    assert result.uri == "/some/dir/doc1.xml"


@respx.mock
def test_read_scope_kwargs_override_service_scope():
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", "/some/dir/doc1.xml")
    mocker.with_request_param("format", "json")
    mocker.with_request_param("database", "request-db")
    mocker.with_request_param("txid", "request-tx")
    mocker.with_get_side_effect(ml_doc_mocker.get_documents_side_effect)

    with MLClient() as ml:
        documents = ml.documents(database="service-db", txid="service-tx")
        result = documents.read(
            "/some/dir/doc1.xml",
            database="request-db",
            txid="request-tx",
        )

    assert result.uri == "/some/dir/doc1.xml"


@respx.mock
def test_read_scope_kwargs_clear_service_database():
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", "/some/dir/doc1.xml")
    mocker.with_request_param("format", "json")
    mocker.with_request_param("txid", "service-tx")
    mocker.with_get_side_effect(ml_doc_mocker.get_documents_side_effect)

    with MLClient() as ml:
        documents = ml.documents(database="service-db", txid="service-tx")
        result = documents.read("/some/dir/doc1.xml", database=None)

    assert result.uri == "/some/dir/doc1.xml"


@respx.mock
def test_read_scope_kwargs_clear_service_transaction():
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", "/some/dir/doc1.xml")
    mocker.with_request_param("format", "json")
    mocker.with_request_param("database", "service-db")
    mocker.with_get_side_effect(ml_doc_mocker.get_documents_side_effect)

    with MLClient() as ml:
        documents = ml.documents(database="service-db", txid="service-tx")
        result = documents.read("/some/dir/doc1.xml", txid=None)

    assert result.uri == "/some/dir/doc1.xml"


@respx.mock
def test_read_stream_without_scope():
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", "/some/dir/doc1.xml")
    mocker.with_request_param("format", "json")
    mocker.with_get_side_effect(ml_doc_mocker.get_documents_side_effect)

    with MLClient() as ml:
        documents = ml.documents
        result = list(documents.read_stream("/some/dir/doc1.xml"))

    assert [doc.uri for doc in result] == ["/some/dir/doc1.xml"]


@respx.mock
def test_read_stream_with_scope_kwargs():
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", "/some/dir/doc1.xml")
    mocker.with_request_param("format", "json")
    mocker.with_request_param("database", "request-db")
    mocker.with_request_param("txid", "request-tx")
    mocker.with_get_side_effect(ml_doc_mocker.get_documents_side_effect)

    with MLClient() as ml:
        documents = ml.documents
        result = list(
            documents.read_stream(
                "/some/dir/doc1.xml",
                database="request-db",
                txid="request-tx",
            ),
        )

    assert [doc.uri for doc in result] == ["/some/dir/doc1.xml"]


@respx.mock
def test_read_stream_inherits_service_scope():
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", "/some/dir/doc1.xml")
    mocker.with_request_param("format", "json")
    mocker.with_request_param("database", "service-db")
    mocker.with_request_param("txid", "service-tx")
    mocker.with_get_side_effect(ml_doc_mocker.get_documents_side_effect)

    with MLClient() as ml:
        documents = ml.documents(database="service-db", txid="service-tx")
        result = list(documents.read_stream("/some/dir/doc1.xml"))

    assert [doc.uri for doc in result] == ["/some/dir/doc1.xml"]


@respx.mock
def test_read_stream_scope_kwargs_override_service_scope():
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", "/some/dir/doc1.xml")
    mocker.with_request_param("format", "json")
    mocker.with_request_param("database", "request-db")
    mocker.with_request_param("txid", "request-tx")
    mocker.with_get_side_effect(ml_doc_mocker.get_documents_side_effect)

    with MLClient() as ml:
        documents = ml.documents(database="service-db", txid="service-tx")
        result = list(
            documents.read_stream(
                "/some/dir/doc1.xml",
                database="request-db",
                txid="request-tx",
            ),
        )

    assert [doc.uri for doc in result] == ["/some/dir/doc1.xml"]


@respx.mock
def test_read_stream_scope_kwargs_clear_service_database():
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", "/some/dir/doc1.xml")
    mocker.with_request_param("format", "json")
    mocker.with_request_param("txid", "service-tx")
    mocker.with_get_side_effect(ml_doc_mocker.get_documents_side_effect)

    with MLClient() as ml:
        documents = ml.documents(database="service-db", txid="service-tx")
        result = list(documents.read_stream("/some/dir/doc1.xml", database=None))

    assert [doc.uri for doc in result] == ["/some/dir/doc1.xml"]


@respx.mock
def test_read_stream_scope_kwargs_clear_service_transaction():
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", "/some/dir/doc1.xml")
    mocker.with_request_param("format", "json")
    mocker.with_request_param("database", "service-db")
    mocker.with_get_side_effect(ml_doc_mocker.get_documents_side_effect)

    with MLClient() as ml:
        documents = ml.documents(database="service-db", txid="service-tx")
        result = list(documents.read_stream("/some/dir/doc1.xml", txid=None))

    assert [doc.uri for doc in result] == ["/some/dir/doc1.xml"]


@respx.mock
def test_write_without_scope():
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url("http://localhost:8000/v1/documents")
    ml_mocker.with_method("PUT")
    ml_mocker.with_request_param("uri", "/some/dir/doc1.xml")
    ml_mocker.with_response_code(201)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()

    with MLClient() as ml:
        documents = ml.documents
        result = documents.write(
            Document.create("/some/dir/doc1.xml", "<root/>"),
        )

    assert result is None


@respx.mock
def test_write_with_scope_kwargs():
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url("http://localhost:8000/v1/documents")
    ml_mocker.with_method("PUT")
    ml_mocker.with_request_param("uri", "/some/dir/doc1.xml")
    ml_mocker.with_request_param("database", "request-db")
    ml_mocker.with_request_param("txid", "request-tx")
    ml_mocker.with_response_code(201)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()

    with MLClient() as ml:
        documents = ml.documents
        result = documents.write(
            Document.create("/some/dir/doc1.xml", "<root/>"),
            database="request-db",
            txid="request-tx",
        )

    assert result is None


@respx.mock
def test_write_inherits_service_scope():
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url("http://localhost:8000/v1/documents")
    ml_mocker.with_method("PUT")
    ml_mocker.with_request_param("uri", "/some/dir/doc1.xml")
    ml_mocker.with_request_param("database", "service-db")
    ml_mocker.with_request_param("txid", "service-tx")
    ml_mocker.with_response_code(201)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()

    with MLClient() as ml:
        documents = ml.documents(database="service-db", txid="service-tx")
        result = documents.write(
            Document.create("/some/dir/doc1.xml", "<root/>"),
        )

    assert result is None


@respx.mock
def test_write_scope_kwargs_override_service_scope():
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url("http://localhost:8000/v1/documents")
    ml_mocker.with_method("PUT")
    ml_mocker.with_request_param("uri", "/some/dir/doc1.xml")
    ml_mocker.with_request_param("database", "request-db")
    ml_mocker.with_request_param("txid", "request-tx")
    ml_mocker.with_response_code(201)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()

    with MLClient() as ml:
        documents = ml.documents(database="service-db", txid="service-tx")
        result = documents.write(
            Document.create("/some/dir/doc1.xml", "<root/>"),
            database="request-db",
            txid="request-tx",
        )

    assert result is None


@respx.mock
def test_write_scope_kwargs_clear_service_database():
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url("http://localhost:8000/v1/documents")
    ml_mocker.with_method("PUT")
    ml_mocker.with_request_param("uri", "/some/dir/doc1.xml")
    ml_mocker.with_request_param("txid", "service-tx")
    ml_mocker.with_response_code(201)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()

    with MLClient() as ml:
        documents = ml.documents(database="service-db", txid="service-tx")
        result = documents.write(
            Document.create("/some/dir/doc1.xml", "<root/>"),
            database=None,
        )

    assert result is None


@respx.mock
def test_write_scope_kwargs_clear_service_transaction():
    ml_mocker = MLRespXMocker(use_router=False, strict_params=True)
    ml_mocker.with_url("http://localhost:8000/v1/documents")
    ml_mocker.with_method("PUT")
    ml_mocker.with_request_param("uri", "/some/dir/doc1.xml")
    ml_mocker.with_request_param("database", "service-db")
    ml_mocker.with_response_code(201)
    ml_mocker.with_empty_response_body()
    ml_mocker.mock_response()

    with MLClient() as ml:
        documents = ml.documents(database="service-db", txid="service-tx")
        result = documents.write(
            Document.create("/some/dir/doc1.xml", "<root/>"),
            txid=None,
        )

    assert result is None


@respx.mock
def test_delete_without_scope():
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_response_code(204)
    mocker.with_empty_response_body()
    mocker.with_request_param("uri", "/some/dir/doc1.xml")
    mocker.mock_delete()

    with MLClient() as ml:
        documents = ml.documents
        documents.delete("/some/dir/doc1.xml")


@respx.mock
def test_delete_with_scope_kwargs():
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_response_code(204)
    mocker.with_empty_response_body()
    mocker.with_request_param("uri", "/some/dir/doc1.xml")
    mocker.with_request_param("database", "request-db")
    mocker.with_request_param("txid", "request-tx")
    mocker.mock_delete()

    with MLClient() as ml:
        documents = ml.documents
        documents.delete("/some/dir/doc1.xml", database="request-db", txid="request-tx")


@respx.mock
def test_delete_inherits_service_scope():
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_response_code(204)
    mocker.with_empty_response_body()
    mocker.with_request_param("uri", "/some/dir/doc1.xml")
    mocker.with_request_param("database", "service-db")
    mocker.with_request_param("txid", "service-tx")
    mocker.mock_delete()

    with MLClient() as ml:
        documents = ml.documents(database="service-db", txid="service-tx")
        documents.delete("/some/dir/doc1.xml")


@respx.mock
def test_delete_scope_kwargs_override_service_scope():
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_response_code(204)
    mocker.with_empty_response_body()
    mocker.with_request_param("uri", "/some/dir/doc1.xml")
    mocker.with_request_param("database", "request-db")
    mocker.with_request_param("txid", "request-tx")
    mocker.mock_delete()

    with MLClient() as ml:
        documents = ml.documents(database="service-db", txid="service-tx")
        documents.delete("/some/dir/doc1.xml", database="request-db", txid="request-tx")


@respx.mock
def test_delete_scope_kwargs_clear_service_database():
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_response_code(204)
    mocker.with_empty_response_body()
    mocker.with_request_param("uri", "/some/dir/doc1.xml")
    mocker.with_request_param("txid", "service-tx")
    mocker.mock_delete()

    with MLClient() as ml:
        documents = ml.documents(database="service-db", txid="service-tx")
        documents.delete("/some/dir/doc1.xml", database=None)


@respx.mock
def test_delete_scope_kwargs_clear_service_transaction():
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_response_code(204)
    mocker.with_empty_response_body()
    mocker.with_request_param("uri", "/some/dir/doc1.xml")
    mocker.with_request_param("database", "service-db")
    mocker.mock_delete()

    with MLClient() as ml:
        documents = ml.documents(database="service-db", txid="service-tx")
        documents.delete("/some/dir/doc1.xml", txid=None)


@respx.mock
def test_exists_with_scope_kwargs():
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", "/some/dir/doc2.json")
    mocker.with_request_param("database", "request-db")
    mocker.with_request_param("txid", "request-tx")
    mocker.with_response_code(200)
    mocker.with_response_content_type("application/json; charset=utf-8")
    mocker.with_response_header("vnd.marklogic.document-format", "json")
    mocker.with_response_header("ML-Effective-Timestamp", "17955379202442950")
    mocker.with_empty_response_body()
    mocker.mock_head()

    with MLClient() as ml:
        documents = ml.documents
        exists = documents.exists(
            "/some/dir/doc2.json",
            database="request-db",
            txid="request-tx",
        )

    assert exists is True


@respx.mock
def test_exists_inherits_service_scope():
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", "/some/dir/doc2.json")
    mocker.with_request_param("database", "service-db")
    mocker.with_request_param("txid", "service-tx")
    mocker.with_response_code(200)
    mocker.with_response_content_type("application/json; charset=utf-8")
    mocker.with_response_header("vnd.marklogic.document-format", "json")
    mocker.with_response_header("ML-Effective-Timestamp", "17955379202442950")
    mocker.with_empty_response_body()
    mocker.mock_head()

    with MLClient() as ml:
        documents = ml.documents(database="service-db", txid="service-tx")
        assert documents.exists("/some/dir/doc2.json") is True


@respx.mock
def test_exists_scope_kwargs_override_service_scope():
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", "/some/dir/doc2.json")
    mocker.with_request_param("database", "request-db")
    mocker.with_request_param("txid", "request-tx")
    mocker.with_response_code(200)
    mocker.with_response_content_type("application/json; charset=utf-8")
    mocker.with_response_header("vnd.marklogic.document-format", "json")
    mocker.with_response_header("ML-Effective-Timestamp", "17955379202442950")
    mocker.with_empty_response_body()
    mocker.mock_head()

    with MLClient() as ml:
        documents = ml.documents(database="service-db", txid="service-tx")
        exists = documents.exists(
            "/some/dir/doc2.json",
            database="request-db",
            txid="request-tx",
        )

    assert exists is True


@respx.mock
def test_exists_scope_kwargs_clear_service_database():
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", "/some/dir/doc2.json")
    mocker.with_request_param("txid", "service-tx")
    mocker.with_response_code(200)
    mocker.with_response_content_type("application/json; charset=utf-8")
    mocker.with_response_header("vnd.marklogic.document-format", "json")
    mocker.with_response_header("ML-Effective-Timestamp", "17955379202442950")
    mocker.with_empty_response_body()
    mocker.mock_head()

    with MLClient() as ml:
        documents = ml.documents(database="service-db", txid="service-tx")
        assert documents.exists("/some/dir/doc2.json", database=None) is True


@respx.mock
def test_exists_scope_kwargs_clear_service_transaction():
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", "/some/dir/doc2.json")
    mocker.with_request_param("database", "service-db")
    mocker.with_response_code(200)
    mocker.with_response_content_type("application/json; charset=utf-8")
    mocker.with_response_header("vnd.marklogic.document-format", "json")
    mocker.with_response_header("ML-Effective-Timestamp", "17955379202442950")
    mocker.with_empty_response_body()
    mocker.mock_head()

    with MLClient() as ml:
        documents = ml.documents(database="service-db", txid="service-tx")
        assert documents.exists("/some/dir/doc2.json", txid=None) is True


@respx.mock
def test_overriding_scope_on_service_copy_preserves_original_scope():
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_response_code(204)
    mocker.with_empty_response_body()
    mocker.with_request_param("uri", "/some/dir/doc1.xml")
    mocker.with_request_param("database", "catalog")
    mocker.with_request_param("txid", "tx-1")
    mocker.mock_delete()
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_response_code(204)
    mocker.with_empty_response_body()
    mocker.with_request_param("uri", "/some/dir/doc1.xml")
    mocker.with_request_param("database", "catalog")
    mocker.with_request_param("txid", "tx-2")
    mocker.mock_delete()

    with MLClient() as ml:
        original_service = ml.documents(database="catalog", txid="tx-1")
        overridden_scope_service = original_service(txid="tx-2")
        overridden_scope_service.delete("/some/dir/doc1.xml")
        original_service.delete("/some/dir/doc1.xml")


@respx.mock
def test_clearing_scope_on_service_copy_preserves_original_scope():
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_response_code(204)
    mocker.with_empty_response_body()
    mocker.with_request_param("uri", "/some/dir/doc1.xml")
    mocker.with_request_param("database", "catalog")
    mocker.with_request_param("txid", "tx-1")
    mocker.mock_delete()
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_response_code(204)
    mocker.with_empty_response_body()
    mocker.with_request_param("uri", "/some/dir/doc1.xml")
    mocker.mock_delete()

    with MLClient() as ml:
        original_service = ml.documents(database="catalog", txid="tx-1")
        cleared_scope_service = original_service(database=None, txid=None)
        cleared_scope_service.delete("/some/dir/doc1.xml")
        original_service.delete("/some/dir/doc1.xml")


@pytest.mark.parametrize(
    ("uri", "document_type", "content_type", "content"),
    [
        ("/empty.txt", DocumentType.TEXT, "text/plain", ""),
        ("/empty.bin", DocumentType.BINARY, "application/octet-stream", b""),
    ],
)
@respx.mock
def test_read_preserves_an_empty_document(
    ml,
    uri,
    document_type,
    content_type,
    content,
):
    mocker = MLRespXMocker(use_router=False, strict_params=True)
    mocker.with_url("http://localhost:8000/v1/documents")
    mocker.with_request_param("uri", uri)
    mocker.with_request_param("format", "json")
    mocker.with_response_code(200)
    mocker.with_response_content_type(content_type)
    mocker.with_response_header("vnd.marklogic.document-format", document_type.value)
    mocker.with_empty_response_body()
    mocker.mock_get()

    document = ml.documents.read(uri)

    assert document.uri == uri
    assert document.doc_type == document_type
    assert document.content == content


def _last_post_response():
    request = ml_mocker.router.calls.last.request
    assert request.method == "POST"
    return ml_doc_mocker.post_documents_side_effect(request).json()
