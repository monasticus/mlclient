import pytest
from lxml import etree

from mlclient.models import SearchHit, ValueHit


def test_value_hit():
    hit = ValueHit("value", frequency=3)

    assert hit.value == "value"
    assert hit.frequency == 3


def test_search_hit():
    hit = SearchHit("content", score=7, source_uri="/a.xml", source_path="/root")

    assert hit.content == "content"
    assert hit.score == 7
    assert hit.source_uri == "/a.xml"
    assert hit.source_path == "/root"


def test_xpath_on_document():
    root = etree.fromstring('<root xmlns:p="urn:test"><p:child /></root>')
    hit = SearchHit(etree.ElementTree(root), score=7, source_path="/")

    assert hit.xpath("p:child", p="urn:test") == [root[0]]


def test_xpath_on_element():
    root = etree.fromstring("<root><child /></root>")
    hit = SearchHit(root, score=7, source_path="/")

    assert hit.xpath("child") == [root[0]]


def test_xpath_rejects_json():
    hit = SearchHit({"child": "value"}, score=7, source_path="/")

    with pytest.raises(TypeError, match="XML"):
        hit.xpath("child")


@pytest.mark.parametrize("document", [False, True])
@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("p:child/text()", ["blue"]),
        ("count(p:child)", 1.0),
        ("boolean(p:child)", True),
        ("string(p:child)", "blue"),
    ],
)
def test_xpath_supports_text_and_atomic_results(document, expression, expected):
    root = etree.fromstring('<root xmlns:p="urn:test"><p:child>blue</p:child></root>')
    hit = SearchHit(
        etree.ElementTree(root) if document else root,
        score=1,
        source_path="/",
    )

    result = hit.xpath(expression, p="urn:test")

    assert result == expected
    assert type(result) is type(expected)
    if isinstance(result, list):
        assert type(result[0]) is str
