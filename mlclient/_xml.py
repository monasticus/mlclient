"""Shared XML parsing and namespace handling."""

from __future__ import annotations

from collections.abc import Mapping
from copy import deepcopy

from lxml import etree
from lxml.etree import _Element as XmlNode


def parse_xml(content: str | bytes, *, keep_comments: bool = False) -> XmlNode:
    """Parse XML without loading external resources or recovering invalid input.

    Parameters
    ----------
    content : str | bytes
        XML bytes, or decoded XML text.
    keep_comments : bool, default False
        Retain comments and processing instructions when transporting XML nodes.

    Returns
    -------
    XmlNode
        The root element.

    Raises
    ------
    etree.XMLSyntaxError
        If the input is not well-formed XML.
    """
    parser = etree.XMLParser(
        encoding="utf-8" if isinstance(content, str) else None,
        resolve_entities="internal",
        load_dtd=False,
        no_network=True,
        remove_comments=not keep_comments,
        remove_pis=not keep_comments,
        strip_cdata=False,
    )
    if isinstance(content, str):
        content = content.encode("utf-8")
    return etree.fromstring(content, parser=parser)


def with_namespaces(
    element: XmlNode,
    namespaces: Mapping[str, str],
) -> XmlNode:
    """Copy an element with additional namespace bindings.

    Parameters
    ----------
    element : XmlNode
        Element whose attributes, content and descendants are copied.
    namespaces : Mapping[str, str]
        Prefix bindings to add or replace on the copied root.

    Returns
    -------
    XmlNode
        An independent element retaining its original namespace bindings.
    """
    nsmap: dict[str | None, str] = dict(element.nsmap)
    nsmap.update(namespaces)
    node = etree.Element(element.tag, dict(element.attrib), nsmap=nsmap)
    node.text, node.tail = element.text, element.tail
    node.extend(deepcopy(child) for child in element)
    return node
