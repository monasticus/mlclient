import xml.etree.ElementTree as ElemTree

from mlclient.models import (
    Document,
    DocumentType,
    JSONDocument,
    Metadata,
    MetadataDocument,
    Permission,
    XMLDocument,
)


class DocumentTestImpl(Document):
    @property
    def content(self):
        return ""

    @property
    def content_bytes(self):
        return b""

    @property
    def content_string(self):
        return self.content


class DocumentTestInvalidImpl1(Document):
    """A Document invalid implementation for testing purposes"""


class DocumentTestInvalidImpl2(Document):
    """A Document invalid implementation for testing purposes"""

    @property
    def content(self):
        return ""


class DocumentTestInvalidImpl3(Document):
    """A Document invalid implementation for testing purposes"""

    @property
    def content_bytes(self):
        return b""


class DocumentTestInvalidImpl4(Document):
    """A Document invalid implementation for testing purposes"""

    @property
    def content_string(self):
        return ""


class DocumentTestInvalidImpl5(Document):
    """A Document invalid implementation for testing purposes"""

    @property
    def content(self):
        return ""

    @property
    def content_bytes(self):
        return b""


class DocumentTestInvalidImpl6(Document):
    """A Document invalid implementation for testing purposes"""

    @property
    def content(self):
        return ""

    @property
    def content_string(self):
        return ""


class DocumentTestInvalidImpl7(Document):
    """A Document invalid implementation for testing purposes"""

    @property
    def content_bytes(self):
        return b""

    @property
    def content_string(self):
        return ""


class DocumentTestInvalidImpl8(Document):
    """A Document invalid implementation for testing purposes"""

    def content(self):
        return ""

    @property
    def content_bytes(self):
        return b""

    @property
    def content_string(self):
        return ""


class DocumentTestInvalidImpl9(Document):
    """A Document invalid implementation for testing purposes"""

    @property
    def content(self):
        return ""

    def content_bytes(self):
        return b""

    @property
    def content_string(self):
        return ""


class DocumentTestInvalidImpl10(Document):
    """A Document invalid implementation for testing purposes"""

    @property
    def content(self):
        return ""

    @property
    def content_bytes(self):
        return b""

    def content_string(self):
        return ""


def test_issubclass_true():
    assert issubclass(DocumentTestImpl, Document)


def test_issubclass_false():
    assert not issubclass(DocumentTestInvalidImpl1, Document)
    assert not issubclass(DocumentTestInvalidImpl2, Document)
    assert not issubclass(DocumentTestInvalidImpl3, Document)
    assert not issubclass(DocumentTestInvalidImpl4, Document)
    assert not issubclass(DocumentTestInvalidImpl5, Document)
    assert not issubclass(DocumentTestInvalidImpl6, Document)
    assert not issubclass(DocumentTestInvalidImpl7, Document)
    assert not issubclass(DocumentTestInvalidImpl8, Document)
    assert not issubclass(DocumentTestInvalidImpl9, Document)
    assert not issubclass(DocumentTestInvalidImpl10, Document)


def test_document_uri():
    uri = "/some/path/to/document.xml"
    document = DocumentTestImpl(uri=uri)
    assert document.uri == uri


def test_document_uri_when_none():
    assert DocumentTestImpl().uri is None


def test_document_uri_when_blank():
    document = DocumentTestImpl(uri=" \n")
    assert document.uri is None


def test_doc_type():
    doc_type = DocumentType.JSON
    document = DocumentTestImpl(doc_type=doc_type)
    assert document.doc_type == doc_type


def test_doc_type_when_none():
    assert DocumentTestImpl().doc_type == DocumentType.XML


def test_metadata():
    metadata = Metadata(
        collections=["custom-collection"],
        permissions=[Permission("custom-role", {Permission.READ})],
    )
    document = DocumentTestImpl(metadata=metadata)
    assert document.metadata == metadata
    assert document.metadata is not metadata


def test_metadata_when_none():
    assert DocumentTestImpl().metadata.given == set()


def test_temporal_collection():
    document = DocumentTestImpl(temporal_collection="some-collection")
    assert document.temporal_collection == "some-collection"


def test_temporal_collection_when_none():
    assert DocumentTestImpl().temporal_collection is None


def test_content():
    document = DocumentTestImpl()
    assert document.content == ""


def test_content_bytes():
    document = DocumentTestImpl()
    assert document.content_bytes == b""


def test_content_string():
    document = DocumentTestImpl()
    assert document.content_string == ""


def test_concrete_document_types_keep_their_own_identity():
    document = JSONDocument({"id": 1})

    assert isinstance(document, Document)
    assert isinstance(document, JSONDocument)
    assert not isinstance(document, XMLDocument)
    assert not isinstance(document, MetadataDocument)


def test_document_recognizes_its_base_class():
    assert issubclass(Document, Document)


def test_document_recognizes_inherited_structural_content_properties():
    class Content:
        @property
        def content(self):
            return "text"

        @property
        def content_bytes(self):
            return b"text"

        @property
        def content_string(self):
            return "text"

    class InheritedContent(Content):
        pass

    assert issubclass(Content, Document)
    assert isinstance(InheritedContent(), Document)


def test_metadata_is_the_documents_own():
    document = Document.json("/a.json", {"a": 1}, metadata=Metadata(collections=[]))
    document.metadata.add_collections("c-1")
    assert document.metadata.collections == ["c-1"]
    assert document.metadata is document.metadata


def test_constructor_copies_passed_metadata():
    metadata = Metadata(collections=["c-1"])
    document = Document.json("/a.json", {"a": 1}, metadata=metadata)
    metadata.add_collections("c-2")
    assert document.metadata.collections == ["c-1"]


def test_two_documents_never_share_metadata():
    metadata = Metadata(collections=["c-1"])
    first = Document.json("/a.json", {"a": 1}, metadata=metadata)
    second = Document.json("/b.json", {"b": 1}, metadata=metadata)
    first.metadata.add_collections("c-2")
    assert second.metadata.collections == ["c-1"]


def test_copy_is_independent():
    document = Document.json(
        "/a.json",
        {"a": [1]},
        metadata=Metadata(collections=["c-1"], quality=0),
    )
    duplicate = document.copy()
    duplicate.content["a"].append(2)
    duplicate.metadata.add_collections("c-2")
    assert isinstance(duplicate, JSONDocument)
    assert duplicate.uri == "/a.json"
    assert document.content == {"a": [1]}
    assert document.metadata.collections == ["c-1"]
    assert duplicate.metadata.given == {"collections", "quality"}


def test_copy_of_unparsed_content():
    document = Document.json("/a.json", b'{"a": 1}')
    assert document.copy().content_bytes == b'{"a": 1}'


def test_copy_of_xml_is_independent():
    document = Document.xml("/a.xml", ElemTree.fromstring("<root><a/></root>"))

    duplicate = document.copy()
    ElemTree.SubElement(duplicate.content.getroot(), "b")
    assert document.content_string.count("<b") == 0
    assert isinstance(duplicate, XMLDocument)


def test_copy_of_text_and_binary():
    text = Document.text("/a.txt", "hello").copy(uri="/b.txt")
    binary = Document.binary("/a.bin", b"\x00\x01").copy()
    assert (text.uri, text.content) == ("/b.txt", "hello")
    assert binary.content == b"\x00\x01"


def test_copy_replaces_parts():
    document = Document.json(
        "/a.json",
        {"a": 1},
        metadata=Metadata(collections=["c-1"]),
    )
    duplicate = document.copy(content={"b": 2}, uri="/b.json", metadata=None)
    assert duplicate.content == {"b": 2}
    assert duplicate.uri == "/b.json"
    assert duplicate.metadata.given == set()


def test_copy_with_new_metadata_copies_it():
    metadata = Metadata(quality=3)
    duplicate = Document.json("/a.json", {"a": 1}).copy(metadata=metadata)
    metadata.quality = 4
    assert duplicate.metadata.quality == 3


def test_copy_of_unparsed_xml():
    document = Document.xml("/a.xml", "<root/>")
    assert document.copy().content_string == "<root/>"


def test_temporal_collection_is_kept_by_copy():
    document = Document.json("/a.json", {"a": 1}, temporal_collection="tc")
    assert document.temporal_collection == "tc"
    assert document.copy().temporal_collection == "tc"
    assert document.copy(temporal_collection=None).temporal_collection is None
