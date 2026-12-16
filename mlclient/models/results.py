"""Parsed CTS results with scores, frequencies and source locations."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from typing import TypeAlias, cast

from lxml.etree import _Element as XmlNode
from lxml.etree import _ElementTree as XmlTree

ParsedValue: TypeAlias = (
    bytes
    | str
    | int
    | float
    | Decimal
    | bool
    | date
    | datetime
    | dict
    | list
    | XmlTree
    | XmlNode
    | None
)


XPathResult: TypeAlias = (
    list[XmlNode | str | tuple[str | None, str]] | str | float | bool
)
"""Local XPath 1.0 result: nodes, text, namespace bindings or an atomic value."""


@dataclass
class SearchHit:
    """A parsed search result with its original hit score and source location.

    Parameters
    ----------
    content : ParsedValue
        Parsed value, retained as-is: XML tree/element, JSON, scalar or bytes.
    score : int
        Native score captured before applying optional result XPath.
    source_uri : str | None
        Source URI when supplied by the server.
    source_path : str | None
        Source path supplied by the caller; retained as-is.
    """

    content: ParsedValue
    score: int = field(kw_only=True)
    source_uri: str | None = field(default=None, kw_only=True)
    source_path: str | None = field(kw_only=True)

    def xpath(self, expr: str, **namespaces: str) -> XPathResult:
        """Evaluate local XPath 1.0 on the already parsed XML tree or element.

        Parameters
        ----------
        expr : str
            XPath 1.0 expression evaluated on the returned XML content.
        **namespaces : str
            Prefix-to-URI bindings, as in XMLDocument.xpath.

        Returns
        -------
        XPathResult
            Matching nodes, ordinary strings or namespace bindings, or a scalar
            str, float or bool. No parsing or server request occurs here.

        Raises
        ------
        TypeError
            If content is not an XML tree or element.
        etree.XPathError
            If the expression is invalid or a namespace prefix is undefined.
        """
        if not isinstance(self.content, (XmlTree, XmlNode)):
            message = "xpath requires XML document or element content"
            raise TypeError(message)
        return cast(
            "XPathResult",
            self.content.xpath(expr, namespaces=namespaces, smart_strings=False),
        )


@dataclass
class ValueHit:
    """A parsed lexicon value and its native lookup frequency.

    Parameters
    ----------
    value : ParsedValue
        Parsed value supplied by MLResponseParser, without further conversion.
    frequency : int
        Native frequency; item/fragment-frequency options determine its meaning.
    """

    value: ParsedValue
    frequency: int = field(kw_only=True)


@dataclass
class TupleHit:
    """Co-occurring, individually typed range-index values and their frequency.

    Parameters
    ----------
    values : tuple[ParsedValue, ...]
        Components in the order of the tuples definition's indexes.
    frequency : int
        Native item or fragment frequency.
    """

    values: tuple[ParsedValue, ...]
    frequency: int = field(kw_only=True)


@dataclass
class SearchReport:
    """A REST search report, distinct from a multi-document read.

    Parameters
    ----------
    total : int
        Estimated matching fragments, not an exact document count.
    start : int
        One-based result start.
    page_length : int
        Requested maximum page length, not the number of returned results.
    results : list[dict]
        Native JSON results, including URI, score and snippets or extracts.
        Snippets are not whole Document objects.
    facets : dict
        Native facet names, values and counts.
    metrics : dict
        Native query timing metrics.
    effective_timestamp : str | None
        Server snapshot timestamp usable by subsequent service operations.
    response : dict
        Complete parsed JSON report, retaining additional server fields.
    """

    total: int
    start: int
    page_length: int
    results: list[dict]
    facets: dict
    metrics: dict
    effective_timestamp: str | None
    response: dict
