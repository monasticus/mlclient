"""Formatting of structured CLI response payloads."""

from __future__ import annotations

import json

from lxml import etree
from lxml.etree import _Element as XmlNode

from mlclient._xml import parse_xml


def prettify(text: str, content_type: str | None = None) -> str:
    """Indent valid structured responses without hiding malformed response bodies.

    Parameters
    ----------
    text : str
        Decoded response body or evaluation result
    content_type : str | None, default None
        Response media type. When omitted, detect JSON objects/arrays and XML
        from the text; other evaluation values remain unchanged.

    Returns
    -------
    str
        JSON/XML indented by two spaces, or unchanged text when unsuitable
    """
    if not text:
        return text
    if content_type is None:
        stripped = text.lstrip()
        if stripped.startswith(("{", "[")):
            content_type = "application/json"
        elif stripped.startswith("<"):
            content_type = "application/xml"
        else:
            return text
    try:
        if "json" in content_type.lower():
            return json.dumps(json.loads(text), indent=2, ensure_ascii=False)
        if "xml" in content_type.lower():
            return _prettify_xml(text)
    except (ValueError, etree.XMLSyntaxError):
        return text
    return text


def _prettify_xml(text: str) -> str:
    """Re-indent XML while preserving its declaration and significant whitespace.

    Re-indent element-only content while leaving mixed content and subtrees with
    explicit whitespace preservation unindented. Documents declaring a DTD
    retain their input formatting.

    Parameters
    ----------
    text : str
        XML response text

    Returns
    -------
    str
        XML with indentation only outside whitespace-sensitive subtrees

    Raises
    ------
    etree.XMLSyntaxError
        If the input is not well-formed XML
    """
    if "<!DOCTYPE" in text:
        return text
    root = parse_xml(text, keep_comments=True)
    _indent_xml(root)
    prolog = list(root.itersiblings(preceding=True))
    epilog = list(root.itersiblings())
    body = "\n".join(
        etree.tostring(node, encoding="unicode", with_tail=False)
        for node in [*reversed(prolog), root, *epilog]
    )
    if text.startswith("<?xml") and text[5:6].isspace():
        declaration = text.partition("?>")[0] + "?>"
        return declaration + "\n" + body
    return body


def _indent_xml(node: XmlNode, level: int = 0) -> None:
    """Indent element-only content, retaining mixed and space-preserved subtrees.

    Parameters
    ----------
    node : XmlNode
        Owned tree to indent in place.
    level : int, default 0
        Depth below the root.
    """
    if not isinstance(node.tag, str):
        return
    children = list(node)
    text_parts = [node.text, *(child.tail for child in children)]
    if (
        not any(isinstance(child.tag, str) for child in children)
        or node.get("{http://www.w3.org/XML/1998/namespace}space") == "preserve"
        or any(text and (text.strip() or "\n" not in text) for text in text_parts)
    ):
        return
    node.text = "\n" + "  " * (level + 1)
    for index, child in enumerate(children):
        _indent_xml(child, level + 1)
        child.tail = "\n" + "  " * (level if index == len(children) - 1 else level + 1)
