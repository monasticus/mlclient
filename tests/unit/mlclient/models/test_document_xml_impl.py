import pytest
from lxml.etree import Element, ElementTree, XMLSyntaxError, XPathEvalError, fromstring

from mlclient.models import Document, DocumentType, XMLDocument


def test_is_document_subclass():
    assert issubclass(XMLDocument, Document)


def test_content_from_element_tree():
    tree = ElementTree(fromstring("<root><parent>data</parent></root>"))

    document = XMLDocument(tree)
    assert document.content is tree


def test_content_from_element():
    element = fromstring("<root><parent>data</parent></root>")

    document = XMLDocument(element)
    assert isinstance(document.content, ElementTree)
    assert document.content.getroot() is element


def test_content_from_str_lazy_parse():
    xml_str = "<root><parent>data</parent></root>"

    document = XMLDocument(xml_str)
    tree = document.content
    assert isinstance(tree, ElementTree)
    assert tree.getroot().tag == "root"
    assert document.content is tree  # cached


def test_content_from_bytes_lazy_parse():
    xml_bytes = b"<root><parent>data</parent></root>"

    document = XMLDocument(xml_bytes)
    tree = document.content
    assert isinstance(tree, ElementTree)
    assert tree.getroot().tag == "root"
    assert document.content is tree  # cached


def test_content_bytes_from_element_tree():
    tree = ElementTree(fromstring("<root><parent>data</parent></root>"))

    document = XMLDocument(tree)
    assert document.content_bytes == (
        b'<?xml version="1.0" encoding="UTF-8"?>\n<root><parent>data</parent></root>'
    )


def test_content_bytes_from_str_no_parse():
    invalid_xml = "this is not xml"

    document = XMLDocument(invalid_xml)
    assert document.content_bytes == invalid_xml.encode("utf-8")


def test_content_bytes_from_bytes_zero_copy():
    invalid_xml = b"this is not xml"

    document = XMLDocument(invalid_xml)
    assert document.content_bytes is invalid_xml


def test_content_string_from_element_tree():
    tree = ElementTree(fromstring("<root><parent>data</parent></root>"))

    document = XMLDocument(tree)
    assert document.content_string == (
        '<?xml version="1.0" encoding="UTF-8"?>\n<root><parent>data</parent></root>'
    )


def test_content_string_from_str_zero_copy():
    invalid_xml = "this is not xml"

    document = XMLDocument(invalid_xml)
    assert document.content_string is invalid_xml


def test_content_string_from_bytes_no_parse():
    invalid_xml = b"this is not xml"

    document = XMLDocument(invalid_xml)
    assert document.content_string == "this is not xml"


def test_content_string_from_element_tree_via_bytes():
    tree = ElementTree(fromstring("<root/>"))

    document = XMLDocument(tree)
    assert document.content_string == (
        '<?xml version="1.0" encoding="UTF-8"?>\n<root/>'
    )


def test_none_content_raises():
    with pytest.raises(TypeError, match="XMLDocument requires content"):
        XMLDocument(None)


def test_xpath_without_namespaces():
    document = XMLDocument("<patient><name>Smith</name></patient>")

    names = document.xpath("name")
    assert len(names) == 1
    assert names[0].text == "Smith"


def test_xpath_with_namespaces():
    xml = '<med:patient xmlns:med="http://example.com/medical"><med:name>Smith</med:name></med:patient>'
    document = XMLDocument(xml)

    names = document.xpath("med:name", med="http://example.com/medical")
    assert len(names) == 1
    assert names[0].text == "Smith"


def test_invalidate_after_tree_mutation_reserializes():
    document = XMLDocument(b"<root><child>old</child></root>")
    initial = document.content_bytes
    assert b"old" in initial

    document.content.find("child").text = "new"
    chained = document.invalidate()
    assert chained is document
    assert b"new" in document.content_bytes
    assert b"old" not in document.content_bytes


def test_invalidate_without_parsed_keeps_raw():
    raw = b"<root/>"
    document = XMLDocument(raw)
    assert document.invalidate() is document
    assert document.content_bytes is raw


def test_doc_type():
    assert XMLDocument(ElementTree(Element("root"))).doc_type == DocumentType.XML


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("p:item/text()", ["Tea", "Coffee"]),
        ("count(p:item)", 2.0),
        ("boolean(p:item[@stock > 0])", True),
        ("string(p:item[1])", "Tea"),
        ("p:item[@stock > 0]/@stock", ["3"]),
    ],
)
def test_xpath_supports_xpath_functions_and_plain_scalar_values(expression, expected):
    document = XMLDocument(
        '<catalog xmlns="urn:catalog"><item stock="3">Tea</item>'
        '<item stock="0">Coffee</item></catalog>',
    )

    result = document.xpath(expression, p="urn:catalog")

    assert result == expected
    assert type(result) is type(expected)
    if isinstance(result, list):
        assert all(type(item) is str for item in result)


def test_xpath_preserves_namespace_bindings_in_namespace_axis():
    document = XMLDocument('<catalog xmlns:p="urn:catalog"/>')

    result = document.xpath("/*/namespace::*")

    assert ("p", "urn:catalog") in result
    assert ("xml", "http://www.w3.org/XML/1998/namespace") in result


def test_xml_document_preserves_comments_processing_instructions_and_cdata():
    document = XMLDocument(
        "<root><!--note--><?status ready?><text><![CDATA[a < b]]></text></root>",
    )

    assert document.content.xpath("count(/root/comment())") == 1.0
    assert document.content.xpath("count(/root/processing-instruction())") == 1.0
    document.invalidate()
    assert b"<!--note-->" in document.content_bytes
    assert b"<?status ready?>" in document.content_bytes
    assert b"<![CDATA[a < b]]>" in document.content_bytes


def test_xml_document_does_not_resolve_external_entities(tmp_path):
    secret = tmp_path / "private.txt"
    secret.write_text("private payload")
    payload = (
        f'<!DOCTYPE root [<!ENTITY external SYSTEM "{secret.as_uri()}">]>'
        "<root>&external;</root>"
    )
    document = XMLDocument(payload)

    with pytest.raises(XMLSyntaxError) as error:
        _ = document.content

    column = payload.index("&external;") + len("&external;") + 1
    assert str(error.value) == (
        f"Entity 'external' not defined, line 1, column {column} (<string>, line 1)"
    )


def test_xml_document_preserves_prolog_and_epilog_on_copy_and_invalidation():
    document = XMLDocument(
        "<?before ready?><!--before--><root/><!--after--><?after done?>",
    )
    _ = document.content

    cloned = document.copy().invalidate()

    assert cloned.content_bytes == (
        b'<?xml version="1.0" encoding="UTF-8"?>\n'
        b"<?before ready?><!--before--><root/><!--after--><?after done?>"
    )


@pytest.mark.parametrize(
    ("expression", "message"),
    [("missing:node", "Undefined namespace prefix"), ("//*[", "Invalid expression")],
)
def test_xpath_reports_invalid_expressions(expression, message):
    document = XMLDocument("<root/>")

    with pytest.raises(XPathEvalError) as error:
        document.xpath(expression)

    assert str(error.value) == message


def test_xml_copy_is_independent_after_parsing():
    document = XMLDocument(
        "<?before ready?><root><child>one</child></root><!--after-->",
    )
    _ = document.content

    clone = document.copy()
    clone.content.find("child").text = "two"

    assert document.content.find("child").text == "one"
    assert clone.invalidate().content_bytes == (
        b'<?xml version="1.0" encoding="UTF-8"?>\n'
        b"<?before ready?><root><child>two</child></root><!--after-->"
    )


def test_xml_document_respects_encoded_byte_payloads():
    payload = b'<?xml version="1.0" encoding="ISO-8859-1"?><root>caf\xe9</root>'
    document = XMLDocument(payload)

    assert document.content.getroot().text == "café"
    assert document.content_string.endswith("<root>café</root>")
    assert document.content_bytes == payload
    assert document.invalidate().content_bytes == (
        b'<?xml version="1.0" encoding="UTF-8"?>\n<root>caf\xc3\xa9</root>'
    )
