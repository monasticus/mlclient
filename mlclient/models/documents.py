"""The ML Data module.

It exports the following classes:
    * DocumentType
        An enumeration class representing document types.
    * Document
        An abstract class representing a single MarkLogic document.
    * JSONDocument
        A Document implementation representing a single MarkLogic JSON document.
    * XMLDocument
        A Document implementation representing a single MarkLogic XML document.
    * TextDocument
        A Document implementation representing a single MarkLogic TEXT document.
    * BinaryDocument
        A Document implementation representing a single MarkLogic BINARY document.
    * MetadataDocument
        A Document implementation representing a single MarkLogic document's metadata.
    * Metadata
        A class representing MarkLogic's document metadata.
    * Permission:
        A class representing MarkLogic's document permission.
    * Mimetype
        A class representing mime type.
"""

from __future__ import annotations

import copy
import json
import logging
import re
from abc import ABCMeta, abstractmethod
from collections.abc import Iterable, Mapping
from pathlib import Path
from types import NotImplementedType
from typing import ClassVar, TextIO, cast

from lxml import etree
from lxml.etree import _Element as XmlNode
from lxml.etree import _ElementTree as XmlTree

from mlclient._options import UNSET, UnsetType
from mlclient._xml import parse_xml
from mlclient.exceptions import InvalidMetadataError
from mlclient.models.mimetypes import Mimetypes
from mlclient.models.results import XPathResult
from mlclient.models.types import DocumentType

logger = logging.getLogger(__name__)


class Document(metaclass=ABCMeta):
    """An abstract class representing a single MarkLogic document."""

    def __init__(
        self,
        uri: str | None = None,
        doc_type: DocumentType | None = DocumentType.XML,
        metadata: Metadata | bytes | str | None = None,
        temporal_collection: str | None = None,
    ) -> None:
        """Initialize Document instance.

        Parameters
        ----------
        uri : str
            A document URI
        doc_type : DocumentType | None
            A document type
        metadata : Metadata | bytes | str | None
            A document metadata: a Metadata (copied, so the document never
            shares it), a raw JSON or XML payload, or None for metadata with
            no category given
        temporal_collection : str | None
            The temporal collection the document belongs to
        """
        self._uri = self._get_non_blank_uri(uri)
        self._doc_type = doc_type
        if isinstance(metadata, (bytes, str)):
            metadata = Metadata(raw=metadata)
        self._metadata = copy.copy(metadata) if metadata is not None else Metadata()
        self._temporal_collection = temporal_collection

    @classmethod
    def __subclasshook__(
        cls,
        subclass: type,
    ) -> bool | NotImplementedType:
        """Recognize concrete document implementations and the Document base class.

        Parameters
        ----------
        subclass : type
            A Document subclass

        Returns
        -------
        bool | NotImplementedType
            Whether the class provides concrete Document content properties.
            The Document base class recognizes itself; concrete document types
            defer to normal subclass checks.
        """
        if cls is not Document:
            return NotImplemented
        if subclass is Document:
            return True
        return not getattr(subclass, "__abstractmethods__", ()) and all(
            hasattr(subclass, name) and not callable(getattr(subclass, name))
            for name in ("content", "content_bytes", "content_string")
        )

    @classmethod
    def create(
        cls,
        uri: str | None = None,
        content: XmlTree | XmlNode | dict | str | bytes | None = None,
        *,
        doc_type: DocumentType | str | None = None,
        metadata: Metadata | bytes | str | None = None,
        temporal_collection: str | None = None,
    ) -> Document:
        """Instantiate a typed Document, inferring type from content and URI.

        The factory methods (``create``, ``xml``, ``json``, ``text``,
        ``binary``, ``metadata_update``) take ``uri`` first - they read as
        "create a document at this URI with this content". The concrete
        constructors (``XMLDocument`` etc.) take ``content`` first, since
        content is their only required argument and a URI-less document is
        valid (e.g. one loaded from a file, with its URI assigned on write).

        Type inference order:
        1. Explicit ``doc_type`` parameter.
        2. ``etree.Element`` content -> XML.
        3. ``dict`` content -> JSON.
        4. ``str`` or ``bytes`` content + ``uri`` -> ``Mimetypes.get_doc_type(uri)``
           (fallback: BINARY when the extension is unrecognised).
        5. ``str`` content, no URI -> TEXT.
        6. ``bytes`` content, no URI -> BINARY.

        Parameters
        ----------
        uri : str | None, default None
            A document URI.
        content : etree.Element | dict | str | bytes | None, default None
            A document content.
        doc_type : DocumentType | str | None, default None
            A document type override.
        metadata : Metadata | bytes | str | None, default None
            A document metadata.
        temporal_collection : str | None, default None
            The temporal collection the document belongs to.

        Returns
        -------
        Document
            A typed Document subclass instance.

        Raises
        ------
        TypeError
            If both ``content`` and ``doc_type`` are None (use
            ``Document.metadata_update()`` for metadata-only updates).
        """
        if isinstance(doc_type, str):
            doc_type = DocumentType(doc_type)

        if content is None and doc_type is None:
            msg = (
                "Cannot infer document type: provide content, doc_type, "
                "or use Document.metadata_update() for metadata-only updates"
            )
            raise TypeError(msg)

        resolved_type = _resolve_doc_type(content, doc_type, uri)
        impl = _TYPED_IMPLS[resolved_type]
        return impl(
            content=content,
            uri=uri,
            metadata=metadata,
            temporal_collection=temporal_collection,
        )

    @classmethod
    def xml(
        cls,
        uri: str | None = None,
        content: XmlTree | XmlNode | str | bytes | None = None,
        *,
        metadata: Metadata | bytes | str | None = None,
        temporal_collection: str | None = None,
    ) -> XMLDocument:
        """Instantiate an XMLDocument.

        Accepts ``etree.Element``, ``str``, or ``bytes`` content.
        String and bytes are stored as-is; parsing to ElementTree is deferred
        to the first ``.content`` access.

        Parameters
        ----------
        uri : str | None, default None
            A document URI.
        content : etree.Element | str | bytes
            XML content. Required; ``None`` raises ``TypeError``.
        metadata : Metadata | bytes | str | None, default None
            A document metadata.
        temporal_collection : str | None, default None
            The temporal collection the document belongs to.

        Returns
        -------
        XMLDocument
        """
        return XMLDocument(
            content=content,
            uri=uri,
            metadata=metadata,
            temporal_collection=temporal_collection,
        )

    @classmethod
    def json(
        cls,
        uri: str | None = None,
        content: dict | str | bytes | None = None,
        *,
        metadata: Metadata | bytes | str | None = None,
        temporal_collection: str | None = None,
    ) -> JSONDocument:
        """Instantiate a JSONDocument.

        Accepts ``dict``, ``str``, or ``bytes`` content.
        String and bytes are stored as-is; parsing to dict is deferred to the
        first ``.content`` access.

        Parameters
        ----------
        uri : str | None, default None
            A document URI.
        content : dict | str | bytes
            JSON content. Required; ``None`` raises ``TypeError``.
        metadata : Metadata | bytes | str | None, default None
            A document metadata.
        temporal_collection : str | None, default None
            The temporal collection the document belongs to.

        Returns
        -------
        JSONDocument
        """
        return JSONDocument(
            content=content,
            uri=uri,
            metadata=metadata,
            temporal_collection=temporal_collection,
        )

    @classmethod
    def text(
        cls,
        uri: str | None = None,
        content: str | bytes | None = None,
        *,
        metadata: Metadata | bytes | str | None = None,
        temporal_collection: str | None = None,
    ) -> TextDocument:
        """Instantiate a TextDocument.

        Parameters
        ----------
        uri : str | None, default None
            A document URI.
        content : str | bytes
            Text content. Required; ``None`` raises ``TypeError``.
        metadata : Metadata | bytes | str | None, default None
            A document metadata.
        temporal_collection : str | None, default None
            The temporal collection the document belongs to.

        Returns
        -------
        TextDocument
        """
        return TextDocument(
            content=content,
            uri=uri,
            metadata=metadata,
            temporal_collection=temporal_collection,
        )

    @classmethod
    def binary(
        cls,
        uri: str | None = None,
        content: bytes | None = None,
        *,
        metadata: Metadata | bytes | str | None = None,
        temporal_collection: str | None = None,
    ) -> BinaryDocument:
        """Instantiate a BinaryDocument.

        Parameters
        ----------
        uri : str | None, default None
            A document URI.
        content : bytes
            Binary content. Required; ``None`` raises ``TypeError``.
        metadata : Metadata | bytes | str | None, default None
            A document metadata.
        temporal_collection : str | None, default None
            The temporal collection the document belongs to.

        Returns
        -------
        BinaryDocument
        """
        return BinaryDocument(
            content=content,
            uri=uri,
            metadata=metadata,
            temporal_collection=temporal_collection,
        )

    @classmethod
    def metadata_update(
        cls,
        uri: str,
        metadata: Metadata | bytes | str,
        *,
        temporal_collection: str | None = None,
    ) -> MetadataDocument:
        """Instantiate a MetadataDocument for a metadata-only update.

        Updates the metadata of an existing MarkLogic document without
        touching its content body.

        Parameters
        ----------
        uri : str
            A document URI.
        metadata : Metadata | bytes | str
            Document metadata to apply.
        temporal_collection : str | None, default None
            The temporal collection the document belongs to.

        Returns
        -------
        MetadataDocument

        Raises
        ------
        TypeError
            If uri is blank or metadata is None.
        """
        if not uri or (isinstance(uri, str) and not uri.strip()):
            msg = "uri is required for Document.metadata_update()"
            raise TypeError(msg)
        if metadata is None:
            msg = "metadata is required for Document.metadata_update()"
            raise TypeError(msg)
        return MetadataDocument(
            uri=uri,
            metadata=metadata,
            temporal_collection=temporal_collection,
        )

    @property
    @abstractmethod
    def content(
        self,
    ) -> XmlTree | dict | str | bytes | None:
        """A document content.

        Typed content-bearing implementations narrow this to a non-``None``
        return type (``etree.ElementTree``, ``dict``, ``str``, ``bytes``).
        ``MetadataDocument`` carries no content body and returns ``None``.

        Returns
        -------
        etree.ElementTree | dict | str | bytes | None
            A document's content, or ``None`` for metadata-only documents.
        """
        raise NotImplementedError

    @property
    @abstractmethod
    def content_bytes(
        self,
    ) -> bytes | None:
        """A document content bytes.

        Typed content-bearing documents (``XMLDocument``, ``JSONDocument``,
        ``TextDocument``, ``BinaryDocument``) always return ``bytes`` and
        narrow this return type accordingly. ``MetadataDocument`` carries no
        content body and returns ``None``; callers that operate on a generic
        ``Document`` must handle that case before writing to a bytes sink.

        Returns
        -------
        bytes | None
            A document's content bytes, or ``None`` for metadata-only
            documents.
        """
        raise NotImplementedError

    @property
    @abstractmethod
    def content_string(
        self,
    ) -> str | None:
        """A document content as a string.

        ``XMLDocument``, ``JSONDocument`` and ``TextDocument`` always return
        ``str`` and narrow this return type accordingly. ``BinaryDocument``
        and ``MetadataDocument`` return ``None`` - binary content has no
        meaningful string representation and metadata-only documents carry
        no content body.

        Returns
        -------
        str | None
            A document's content as a string, or ``None`` for binary or
            metadata-only documents.
        """
        raise NotImplementedError

    @property
    def uri(
        self,
    ) -> str | None:
        """A document URI."""
        return self._uri

    @property
    def doc_type(
        self,
    ) -> DocumentType | None:
        """A document type."""
        return self._doc_type

    @property
    def metadata(
        self,
    ) -> Metadata:
        """The document's own metadata; changes to it change the document."""
        return self._metadata

    @property
    def temporal_collection(
        self,
    ) -> str | None:
        """The temporal collection the document belongs to, if known.

        Set by the caller or by a read with ``temporal_collection=``. Writes do
        not use it: they check it against their own ``temporal_collection``.
        """
        return self._temporal_collection

    def copy(
        self,
        *,
        content: object = UNSET,
        uri: str | None | UnsetType = UNSET,
        metadata: Metadata | bytes | str | None | UnsetType = UNSET,
        temporal_collection: str | None | UnsetType = UNSET,
    ) -> Document:
        """Return an independent deep copy, replacing the parts passed.

        Parameters
        ----------
        content : object
            New content, of a type this document class accepts
        uri : str | None
            New URI
        metadata : Metadata | bytes | str | None
            New metadata; None gives metadata with no category given, so writing
            the copy keeps the metadata stored on the server
        temporal_collection : str | None
            New temporal collection

        Returns
        -------
        Document
            A document of the same class
        """
        return self._create_copy(
            content=self._content_for_copy() if content is UNSET else content,
            uri=self._uri if uri is UNSET else uri,
            metadata=self._metadata if metadata is UNSET else metadata,
            temporal_collection=(
                self._temporal_collection
                if temporal_collection is UNSET
                else temporal_collection
            ),
        )

    def _create_copy(
        self,
        *,
        content: object,
        uri: str | None,
        metadata: Metadata | bytes | str | None,
        temporal_collection: str | None,
    ) -> Document:
        """Construct a document of this type from copied parts."""
        return Document.create(
            uri,
            cast("XmlNode | dict | str | bytes", content),
            doc_type=self._doc_type,
            metadata=metadata,
            temporal_collection=temporal_collection,
        )

    def _content_for_copy(
        self,
    ) -> object:
        """Return the content in a form a copy can own."""
        return copy.deepcopy(self.content)

    @staticmethod
    def _get_non_blank_uri(
        uri: str | None,
    ) -> str | None:
        """Return URI or None when blank."""
        return uri if uri is not None and not re.search("^\\s*$", uri) else None


class JSONDocument(Document):
    """A Document implementation representing a single MarkLogic JSON document.

    Accepts ``dict``, ``str``, or ``bytes`` content. String and bytes are stored
    as-is; parsing to ``dict`` is deferred to the first ``.content`` access.
    """

    def __init__(
        self,
        content: dict | str | bytes | None,
        uri: str | None = None,
        metadata: Metadata | bytes | str | None = None,
        temporal_collection: str | None = None,
    ) -> None:
        if content is None:
            msg = (
                "JSONDocument requires content; "
                "use Document.metadata_update() for metadata-only updates"
            )
            raise TypeError(msg)
        super().__init__(uri, DocumentType.JSON, metadata, temporal_collection)
        self._parsed: dict | None = content if isinstance(content, dict) else None
        self._content_bytes: bytes | None = (
            content if isinstance(content, bytes) else None
        )
        self._content_string: str | None = content if isinstance(content, str) else None

    @property
    def content(self) -> dict:
        """A parsed dict representation of JSON content.

        Parsing from the raw string/bytes form is deferred to the first access
        and cached for subsequent calls.

        Returns
        -------
        dict
            The parsed JSON content as a dictionary.
        """
        if self._parsed is None:
            raw = (
                self._content_bytes
                if self._content_bytes is not None
                else self._content_string
            )
            self._parsed = json.loads(cast("str | bytes", raw))
        return self._parsed

    @property
    def content_bytes(self) -> bytes:
        """A UTF-8 encoded representation of the JSON content.

        Computed once on first access and cached for subsequent calls.

        Returns
        -------
        bytes
            The content encoded as UTF-8 bytes.
        """
        if self._content_bytes is None:
            if self._content_string is not None:
                self._content_bytes = cast("str", self._content_string).encode("utf-8")
            else:
                self._content_bytes = json.dumps(self._parsed).encode("utf-8")
        return self._content_bytes

    @property
    def content_string(self) -> str:
        """A string representation of the JSON content.

        Computed once on first access and cached for subsequent calls.

        Returns
        -------
        str
            The content as a string.
        """
        if self._content_string is None:
            if self._content_bytes is not None:
                self._content_string = cast("bytes", self._content_bytes).decode(
                    "utf-8",
                )
            else:
                self._content_string = json.dumps(self._parsed)
        return self._content_string

    def invalidate(self) -> JSONDocument:
        """Drop cached bytes/string serializations of the parsed dict.

        Use this when the parsed ``.content`` has been mutated externally so
        that subsequent ``.content_bytes`` / ``.content_string`` calls
        re-serialize from the parsed form instead of returning stale cached
        output. Has no effect when the document has not been parsed yet.

        Returns
        -------
        JSONDocument
            ``self``, so the call can be chained directly into a write.

        Examples
        --------
        >>> doc.content["name"] = "Smith"
        >>> ml.documents.write(doc.invalidate())
        """
        if self._parsed is not None:
            self._content_bytes = None
            self._content_string = None
        return self

    def _content_for_copy(self) -> dict | str | bytes:
        """Deep-copy parsed JSON, or retain the raw payload."""
        if self._parsed is not None:
            return copy.deepcopy(self._parsed)
        return (
            self._content_bytes
            if self._content_bytes is not None
            else cast("str", self._content_string)
        )


class XMLDocument(Document):
    """A Document implementation representing a single MarkLogic XML document.

    Accepts ``etree.Element``, ``str``, or ``bytes`` content.
    String and bytes are stored as-is; parsing to ``ElementTree`` is deferred
    to the first ``.content`` access.
    """

    _XML_DECL_RE: ClassVar = re.compile(r"^\s*<\?xml[^?]*\?>\s*")

    def __init__(
        self,
        content: XmlTree | XmlNode | str | bytes | None,
        uri: str | None = None,
        metadata: Metadata | bytes | str | None = None,
        temporal_collection: str | None = None,
    ) -> None:
        if content is None:
            msg = (
                "XMLDocument requires content; "
                "use Document.metadata_update() for metadata-only updates"
            )
            raise TypeError(msg)
        super().__init__(uri, DocumentType.XML, metadata, temporal_collection)
        if isinstance(content, XmlNode):
            self._parsed: XmlTree | None = etree.ElementTree(content)
        elif isinstance(content, XmlTree):
            self._parsed = content
        else:
            self._parsed = None
        self._content_bytes: bytes | None = (
            content if isinstance(content, bytes) else None
        )
        self._content_string: str | None = content if isinstance(content, str) else None

    @property
    def content(self) -> XmlTree:
        """A parsed ElementTree representation of the XML content.

        Parsing from the raw string/bytes form is deferred to the first access
        and cached for subsequent calls.

        Returns
        -------
        etree.ElementTree
            The parsed XML content as an ElementTree.
        """
        if self._parsed is None:
            if self._content_bytes is not None:
                self._parsed = etree.ElementTree(
                    parse_xml(self._content_bytes, keep_comments=True),
                )
            else:
                source = self._XML_DECL_RE.sub(
                    "",
                    cast("str", self._content_string),
                    count=1,
                )
                self._parsed = etree.ElementTree(parse_xml(source, keep_comments=True))
        return self._parsed

    @property
    def content_bytes(self) -> bytes:
        """A UTF-8 encoded representation of the XML content with declaration.

        Computed once on first access and cached for subsequent calls.

        Returns
        -------
        bytes
            The content encoded as UTF-8 bytes.
        """
        if self._content_bytes is None:
            if self._content_string is not None:
                self._content_bytes = cast("str", self._content_string).encode("utf-8")
            else:
                self._content_bytes = self._serialize_tree()
        return self._content_bytes

    @property
    def content_string(self) -> str:
        """A string representation of the XML content.

        Computed once on first access and cached for subsequent calls.

        Returns
        -------
        str
            The content as a string.
        """
        if self._content_string is None:
            if self._content_bytes is not None:
                try:
                    self._content_string = self._content_bytes.decode("utf-8")
                except UnicodeDecodeError:
                    self._content_string = self._content_bytes.decode(
                        self.content.docinfo.encoding,
                    )
            else:
                self._content_string = self._serialize_tree().decode("utf-8")
        return self._content_string

    def _serialize_tree(self) -> bytes:
        """Serialize the parsed ElementTree to UTF-8 bytes with XML declaration."""
        return _normalize_xml_declaration(
            etree.tostring(
                self.content,
                encoding="UTF-8",
                xml_declaration=True,
            ),
        )

    def xpath(self, expr: str, **namespaces: str) -> XPathResult:
        """Evaluate XPath 1.0 against the document content.

        Parameters
        ----------
        expr : str
            XPath 1.0 expression.
        **namespaces : str
            Namespace prefix-to-URI mappings used in ``expr``.

        Returns
        -------
        XPathResult
            Matching nodes, ordinary strings or namespace bindings, or a scalar
            str, float or bool.

        Raises
        ------
        etree.XPathError
            If the expression is invalid or a namespace prefix is undefined.
        """
        return cast(
            "XPathResult",
            self.content.xpath(expr, namespaces=namespaces, smart_strings=False),
        )

    def invalidate(self) -> XMLDocument:
        """Drop cached bytes/string serializations of the parsed ElementTree.

        Use this when the parsed ``.content`` has been mutated externally so
        that subsequent ``.content_bytes`` / ``.content_string`` calls
        re-serialize from the parsed form instead of returning stale cached
        output. Has no effect when the document has not been parsed yet.

        Returns
        -------
        XMLDocument
            ``self``, so the call can be chained directly into a write.

        Examples
        --------
        >>> doc.content.find("name").text = "Smith"
        >>> ml.documents.write(doc.invalidate())
        """
        if self._parsed is not None:
            self._content_bytes = None
            self._content_string = None
        return self

    def _content_for_copy(self) -> str | bytes:
        """Snapshot parsed XML including its prolog, or retain the raw payload."""
        if self._parsed is not None:
            return self._serialize_tree()
        return (
            self._content_bytes
            if self._content_bytes is not None
            else cast("str", self._content_string)
        )


class TextDocument(Document):
    """A Document implementation representing a single MarkLogic TEXT document.

    This implementation stores content in a string format.
    """

    def __init__(
        self,
        content: str | bytes | None,
        uri: str | None = None,
        metadata: Metadata | bytes | str | None = None,
        temporal_collection: str | None = None,
    ) -> None:
        if content is None:
            msg = (
                "TextDocument requires content; "
                "use Document.metadata_update() for metadata-only updates"
            )
            raise TypeError(msg)
        super().__init__(uri, DocumentType.TEXT, metadata, temporal_collection)
        self._content_string: str | None = content if isinstance(content, str) else None
        self._content_bytes: bytes | None = (
            content if isinstance(content, bytes) else None
        )

    @property
    def content(self) -> str:
        """A document content.

        Returns
        -------
        str
            The text content.
        """
        return self.content_string

    @property
    def content_bytes(self) -> bytes:
        """A document content as bytes.

        Returns
        -------
        bytes
            The text content encoded as UTF-8.
        """
        if self._content_bytes is None:
            self._content_bytes = cast("str", self._content_string).encode("utf-8")
        return self._content_bytes

    @property
    def content_string(self) -> str:
        """A document content as a string.

        Returns
        -------
        str
            The text content.
        """
        if self._content_string is None:
            self._content_string = cast("bytes", self._content_bytes).decode("utf-8")
        return self._content_string


class BinaryDocument(Document):
    """A Document implementation representing a single MarkLogic BINARY document.

    This implementation stores content in bytes format.
    """

    def __init__(
        self,
        content: bytes | None,
        uri: str | None = None,
        metadata: Metadata | bytes | str | None = None,
        temporal_collection: str | None = None,
    ) -> None:
        if content is None:
            msg = (
                "BinaryDocument requires content; "
                "use Document.metadata_update() for metadata-only updates"
            )
            raise TypeError(msg)
        super().__init__(uri, DocumentType.BINARY, metadata, temporal_collection)
        self._content_bytes = content

    @property
    def content(self) -> bytes:
        """A document content.

        Returns
        -------
        bytes
            The binary content.
        """
        return self._content_bytes

    @property
    def content_bytes(self) -> bytes:
        """A document content as bytes.

        Returns
        -------
        bytes
            The binary content.
        """
        return self._content_bytes

    @property
    def content_string(self) -> None:
        """A document content as a string.

        Returns
        -------
        None
            Always None; binary content has no meaningful string
            representation.
        """
        return None


class MetadataDocument(Document):
    """A Document implementation for metadata-only updates.

    Does not store document content. Use ``Document.metadata_update()`` to
    create instances rather than calling the constructor directly.
    """

    def __init__(
        self,
        uri: str,
        metadata: Metadata | bytes | str,
        temporal_collection: str | None = None,
    ) -> None:
        super().__init__(
            uri,
            doc_type=None,
            metadata=metadata,
            temporal_collection=temporal_collection,
        )

    @property
    def content(self) -> None:
        """A document content.

        Returns
        -------
        None
            Always None; metadata-only documents have no content.
        """
        return None

    @property
    def content_bytes(self) -> None:
        """A document content as bytes.

        Returns
        -------
        None
            Always None; metadata-only documents have no content.
        """
        return None

    @property
    def content_string(self) -> None:
        """A document content as a string.

        Returns
        -------
        None
            Always None; metadata-only documents have no content.
        """
        return None

    def _create_copy(
        self,
        *,
        content: object,
        uri: str | None,
        metadata: Metadata | bytes | str | None,
        temporal_collection: str | None,
    ) -> MetadataDocument:
        """Construct a metadata-only document; it cannot take content."""
        if content is not None:
            msg = "A metadata-only document has no content; use Document.create()"
            raise TypeError(msg)
        return MetadataDocument(
            uri=cast("str", uri),
            metadata=Metadata() if metadata is None else metadata,
            temporal_collection=temporal_collection,
        )


_TYPED_IMPLS: dict[DocumentType, type] = {
    DocumentType.XML: XMLDocument,
    DocumentType.JSON: JSONDocument,
    DocumentType.TEXT: TextDocument,
    DocumentType.BINARY: BinaryDocument,
}


def _resolve_doc_type(
    content: XmlTree | XmlNode | dict | str | bytes | None,
    doc_type: DocumentType | None,
    uri: str | None,
) -> DocumentType:
    """Resolve the document type from an explicit type, content Python type, and URI.

    Resolution order:
    1. Explicit ``doc_type``.
    2. ``etree.Element`` -> XML.
    3. ``dict`` -> JSON.
    4. ``str``/``bytes`` + ``uri`` -> ``Mimetypes.get_doc_type(uri)``.
    5. ``str`` + no URI -> TEXT.
    6. ``bytes`` + no URI -> BINARY.
    """
    if doc_type is not None:
        return doc_type
    if isinstance(content, (XmlTree, XmlNode)):
        return DocumentType.XML
    if isinstance(content, dict):
        return DocumentType.JSON
    if isinstance(content, (str, bytes)):
        if uri:
            return Mimetypes.get_doc_type(uri)
        return DocumentType.TEXT if isinstance(content, str) else DocumentType.BINARY
    msg = "Unsupported document type! Document types are: XML, JSON, TEXT, BINARY!"
    raise NotImplementedError(msg)


_XML_DECL_RE = re.compile(
    rb"^\s*<\?xml\s+version=['\"][^'\"]*['\"]\s+encoding=['\"][^'\"]*['\"]\s*\?>",
)
_XML_DECL_CANONICAL = b'<?xml version="1.0" encoding="UTF-8"?>'


def _normalize_xml_declaration(serialized: bytes) -> bytes:
    """Rewrite the leading XML declaration to a canonical form.

    Produces ``<?xml version="1.0" encoding="UTF-8"?>`` regardless of the
    quote style and encoding case emitted by ElementTree (single quotes,
    lowercase ``utf-8``) or minidom (double quotes, lowercase ``utf-8``).
    """
    return _XML_DECL_RE.sub(_XML_DECL_CANONICAL, serialized, count=1)


class Metadata:
    """A class representing MarkLogic's document metadata."""

    _COLLECTIONS_KEY: str = "collections"
    _PERMISSIONS_KEY: str = "permissions"
    _PROPERTIES_KEY: str = "properties"
    _QUALITY_KEY: str = "quality"
    _METADATA_VALUES_KEY: str = "metadataValues"

    _METADATA_TAG: str = "{http://marklogic.com/rest-api}metadata"
    _COLLECTIONS_TAG: str = "{http://marklogic.com/rest-api}collections"
    _COLLECTION_TAG: str = "{http://marklogic.com/rest-api}collection"
    _PERMISSIONS_TAG: str = "{http://marklogic.com/rest-api}permissions"
    _PERMISSION_TAG: str = "{http://marklogic.com/rest-api}permission"
    _ROLE_NAME_TAG: str = "{http://marklogic.com/rest-api}role-name"
    _CAPABILITY_TAG: str = "{http://marklogic.com/rest-api}capability"
    _PROPERTIES_TAG: str = "{http://marklogic.com/xdmp/property}properties"
    _QUALITY_TAG: str = "{http://marklogic.com/rest-api}quality"
    _METADATA_VALUES_TAG: str = "{http://marklogic.com/rest-api}metadata-values"
    _METADATA_VALUE_TAG: str = "{http://marklogic.com/rest-api}metadata-value"
    _KEY_ATTR: str = "key"

    _RAPI_NS_URI: str = "http://marklogic.com/rest-api"
    _PROP_NS_URI: str = "http://marklogic.com/xdmp/property"
    _JSON_BASIC_NS_URI: str = "http://marklogic.com/xdmp/json/basic"
    _XSI_TYPE_ATTR: str = "{http://www.w3.org/2001/XMLSchema-instance}type"
    _XSI_INTEGER_TYPES: ClassVar[set] = {
        "byte",
        "int",
        "integer",
        "long",
        "negativeInteger",
        "nonNegativeInteger",
        "nonPositiveInteger",
        "positiveInteger",
        "short",
        "unsignedByte",
        "unsignedInt",
        "unsignedLong",
        "unsignedShort",
    }
    _XSI_DECIMAL_TYPES: ClassVar[set] = {"decimal", "double", "float"}

    _CATEGORIES: ClassVar[tuple[str, ...]] = (
        "collections",
        "permissions",
        "properties",
        "quality",
        "metadata_values",
    )

    _VALID_XML_CHILDREN: ClassVar[set] = {
        "collections",
        "permissions",
        "properties",
        "quality",
        "metadata-values",
    }

    @classmethod
    def from_file(
        cls,
        file_path: str,
    ) -> Metadata:
        """Initialize a Metadata instance from a file.

        Parameters
        ----------
        file_path : str
            A metadata file path

        Returns
        -------
        Metadata
            A Metadata instance
        """
        path = Path(file_path)
        with path.open() as file:
            if path.suffix == ".json":
                return cls._from_json_file(file)
            return cls._from_xml_file(file)

    @classmethod
    def _from_json_file(
        cls,
        file: TextIO,
    ) -> Metadata:
        """Initialize a Metadata instance from a JSON file."""
        return Metadata(**cls._parse_json(file.read()))

    @classmethod
    def _from_xml_file(
        cls,
        file: TextIO,
    ) -> Metadata:
        """Initialize a Metadata instance from an XML file."""
        return Metadata(**cls._parse_xml(file.read()))

    @classmethod
    def _parse_json(
        cls,
        content: str,
    ) -> dict:
        """Parse a JSON metadata payload to Metadata constructor kwargs."""
        raw_metadata = json.loads(content)
        if "permissions" in raw_metadata:
            permissions: list[Permission] = []
            for permission in raw_metadata["permissions"]:
                role_name = permission["role-name"]
                capabilities = permission["capabilities"]
                permissions.append(Permission(role_name, set(capabilities)))
            raw_metadata["permissions"] = permissions
        if "metadataValues" in raw_metadata:
            raw_metadata["metadata_values"] = raw_metadata["metadataValues"]
            del raw_metadata["metadataValues"]
        return raw_metadata

    @classmethod
    def _parse_xml(
        cls,
        content: str,
    ) -> dict:
        """Parse an XML metadata payload to Metadata constructor kwargs.

        Empty XML elements (``<rapi:collections/>``, ``<rapi:permissions/>``
        etc.) are normal in MarkLogic responses for documents that have no
        values for a category; they parse to an empty, given category.
        """
        root = parse_xml(content)
        cls._validate_xml_metadata(root)
        raw_metadata: dict[str, object] = {}
        for child in root:
            name = etree.QName(child).localname
            if name == "collections":
                raw_metadata[name] = [item.text or "" for item in child]
            elif name == "permissions":
                raw_metadata[name] = cls._parse_xml_permissions(
                    [
                        {
                            "role-name": item.findtext(
                                f"{{{cls._RAPI_NS_URI}}}role-name",
                            ),
                            "capability": item.findtext(
                                f"{{{cls._RAPI_NS_URI}}}capability",
                            ),
                        }
                        for item in child
                    ],
                )
            elif name == "metadata-values":
                raw_metadata["metadata_values"] = {
                    item.attrib["key"]: item.text or "" for item in child
                }
            elif name == "quality":
                raw_metadata[name] = int(child.text or "")
        properties = cls._parse_xml_properties(root)
        if properties is not None:
            raw_metadata["properties"] = properties
        return raw_metadata

    @staticmethod
    def _parse_xml_permissions(
        permission_items: list[dict],
    ) -> list[Permission]:
        """Group XML permission items (one capability each) into Permissions."""
        capabilities_by_role: dict[str, set[str]] = {}
        for item in permission_items:
            capabilities_by_role.setdefault(item["role-name"], set()).add(
                item["capability"],
            )
        return [
            Permission(role_name, capabilities)
            for role_name, capabilities in capabilities_by_role.items()
        ]

    @classmethod
    def _parse_xml_properties(
        cls,
        root: XmlNode,
    ) -> dict | None:
        """Parse properties of an XML metadata payload to Python values.

        Parameters
        ----------
        root : XmlNode
            Validated metadata root.

        Returns
        -------
        dict | None
            Parsed property values, or None when the category is absent.

        Notes
        -----
        Elements typed the way MarkLogic serializes JSON properties
        (``json/basic`` namespace with a ``type`` attribute) and elements typed
        with ``xsi:type`` (as the Java Client API writes them) become JSON
        values. Untyped elements stay strings; an untyped element with child
        elements becomes the serialized XML of its children.
        """
        properties_element = root.find(f"{{{cls._PROP_NS_URI}}}properties")
        if properties_element is None:
            return None
        return {
            cls._get_xml_property_name(element): cls._parse_xml_property(element)
            for element in properties_element
        }

    @classmethod
    def _get_xml_property_name(
        cls,
        element: XmlNode,
    ) -> str:
        """Return a property's local name, or ``uri:local`` in a foreign namespace."""
        name = etree.QName(element)
        namespace, local_name = name.namespace or "", name.localname
        if namespace in {"", cls._PROP_NS_URI, cls._JSON_BASIC_NS_URI}:
            return local_name
        return f"{namespace}:{local_name}"

    @classmethod
    def _parse_xml_property(
        cls,
        element: XmlNode,
    ) -> object:
        """Return a Python value of a single XML property element."""
        if etree.QName(element).namespace == cls._JSON_BASIC_NS_URI:
            return cls._parse_json_basic_value(element)
        xsi_type = element.get(cls._XSI_TYPE_ATTR)
        if xsi_type is not None:
            return cls._parse_xsi_typed_value(xsi_type, element.text or "")
        if len(element) > 0:
            return "".join(
                etree.tostring(child, encoding="unicode") for child in element
            )
        return element.text

    @classmethod
    def _parse_json_basic_value(
        cls,
        element: XmlNode,
    ) -> object:
        """Return a JSON value of an element in MarkLogic's ``json/basic`` form."""
        value_type = element.get("type")
        text = element.text or ""
        if value_type == "object":
            return {
                etree.QName(child).localname: cls._parse_json_basic_value(child)
                for child in element
            }
        if value_type == "array":
            return [cls._parse_json_basic_value(child) for child in element]
        if value_type == "number":
            return cls._parse_number(text)
        if value_type == "boolean":
            return text == "true"
        if value_type == "null":
            return None
        return text

    @classmethod
    def _parse_xsi_typed_value(
        cls,
        xsi_type: str,
        text: str,
    ) -> object:
        """Return a Python value of an ``xsi:type`` typed element's text.

        Numeric and boolean XML Schema types are converted; any other type,
        e.g. ``xs:dateTime``, stays a string.
        """
        local_type = xsi_type.rpartition(":")[2]
        if local_type in cls._XSI_INTEGER_TYPES:
            return int(text)
        if local_type in cls._XSI_DECIMAL_TYPES:
            return float(text)
        if local_type == "boolean":
            return text in {"true", "1"}
        return text

    @staticmethod
    def _parse_number(
        text: str,
    ) -> int | float:
        """Return an int for an integer literal, otherwise a float."""
        return int(text) if re.fullmatch(r"-?\d+", text) else float(text)

    @classmethod
    def _validate_xml_metadata(
        cls,
        root: XmlNode,
    ) -> None:
        """Validate the metadata root and its category elements.

        Parameters
        ----------
        root : XmlNode
            Parsed metadata root.

        Raises
        ------
        InvalidMetadataError
            If the root or a category uses an unexpected name or namespace.
        """
        expected_root = f"{{{cls._RAPI_NS_URI}}}metadata"
        if root.tag != expected_root:
            msg = (
                f"Unexpected root element [{etree.QName(root).text}]; "
                f"expected [{expected_root}]"
            )
            raise InvalidMetadataError(msg)
        valid_namespaces = {cls._RAPI_NS_URI, cls._PROP_NS_URI}
        for child in root:
            name = etree.QName(child)
            ns = name.namespace
            if ns not in valid_namespaces:
                msg = f"Unexpected element [{name.text}] in metadata"
                raise InvalidMetadataError(msg)
            local_name = name.localname
            if ns == cls._RAPI_NS_URI and local_name not in cls._VALID_XML_CHILDREN:
                msg = f"Unexpected element [{name.text}] in metadata"
                raise InvalidMetadataError(msg)

    def __init__(
        self,
        collections: list | None = None,
        permissions: Mapping[str, str | Iterable[str]]
        | Iterable[Permission | dict]
        | None = None,
        properties: dict | None = None,
        quality: int | None = None,
        metadata_values: dict | None = None,
        *,
        raw: bytes | str | None = None,
    ) -> None:
        """Initialize Metadata instance.

        A category is given when its argument is not None (an empty value is
        given and means "empty"), or, for a raw payload, when the payload has it.
        Only given categories are serialized.

        Parameters
        ----------
        collections : list | None
            Document collections' list
        permissions : Mapping | Iterable[Permission | dict] | None
            Document permissions: capabilities per role name
            (``{'auditor': ['read']}``), Permission instances or permission
            objects in MarkLogic's JSON shape
        properties : dict | None
            Document's properties
        quality : int | None
            Document's quality
        metadata_values : dict | None
            Document's metadata values
        raw : bytes | str | None
            Raw metadata payload. When set, parsing is deferred until a field
            accessor is called. Format is auto-detected: a leading ``<`` (after
            whitespace) is treated as XML, anything else as JSON. Once parsed
            the raw form is discarded and ``to_json_string`` / ``to_xml_string``
            re-serialize from the parsed state.
        """
        self._raw: bytes | str | None = raw
        self._given: set[str] = set()
        if raw is not None:
            self._collections: list = []
            self._permissions: list = []
            self._properties: dict = {}
            self._quality: int = 0
            self._metadata_values: dict = {}
        else:
            self._collections = []
            self._permissions = []
            self._properties = {}
            self._quality = 0
            self._metadata_values = {}
            self.collections = collections
            self.permissions = permissions
            self.properties = properties
            self.quality = quality
            self.metadata_values = metadata_values

    def _ensure_parsed(self) -> None:
        """Materialize parsed fields from the raw payload, then discard raw."""
        if self._raw is None:
            return
        source = (
            self._raw.decode("utf-8") if isinstance(self._raw, bytes) else self._raw
        )
        kwargs = (
            self._parse_xml(source)
            if source.lstrip().startswith("<")
            else self._parse_json(source)
        )
        self._collections = list(dict.fromkeys(kwargs.get("collections") or []))
        self._permissions = self._get_clean_permissions(kwargs.get("permissions"))
        self._properties = normalize_properties(kwargs.get("properties"))
        self._quality = kwargs.get("quality", 0)
        self._metadata_values = normalize_metadata_values(kwargs.get("metadata_values"))
        self._given = {category for category in self._CATEGORIES if category in kwargs}
        self._raw = None

    def __eq__(
        self,
        other: object,
    ) -> bool:
        """Verify if Metadata instances are equal.

        Parameters
        ----------
        other : Metadata
            A Metadata instance to compare

        Returns
        -------
        bool
            True if there's no difference between internal Metadata fields.
            Otherwise, False.
        """
        if not isinstance(other, Metadata):
            return False
        return self.given == other.given and all(
            self._comparable(self, category) == self._comparable(other, category)
            for category in self.given
        )

    def __hash__(
        self,
    ) -> int:
        """Reject hashing: Metadata is mutable.

        Raises
        ------
        TypeError
            Always
        """
        msg = (
            "Metadata is mutable and cannot be hashed (used in a set, as a dict key "
            "or as a cached argument); compare with ==, or use to_json_string() "
            "as a key"
        )
        raise TypeError(msg)

    @staticmethod
    def _comparable(
        metadata: Metadata,
        category: str,
    ) -> object:
        """Return a category's value in a form where order does not matter."""
        value = getattr(metadata, category)
        if category in {"collections", "permissions"}:
            return set(value)
        return value

    def __copy__(
        self,
    ) -> Metadata:
        """Copy Metadata instance, preserving the unparsed raw payload if any."""
        if self._raw is not None:
            return Metadata(raw=self._raw)
        duplicate = Metadata()
        duplicate._collections = self._collections.copy()
        duplicate._permissions = self._permissions.copy()
        duplicate._properties = copy.deepcopy(self._properties)
        duplicate._quality = self._quality
        duplicate._metadata_values = self._metadata_values.copy()
        duplicate._given = self._given.copy()
        return duplicate

    @property
    def given(
        self,
    ) -> frozenset[str]:
        """Return the categories this instance knows.

        Category names are ``collections``, ``permissions``, ``properties``,
        ``quality`` and ``metadata_values``.
        """
        self._ensure_parsed()
        return frozenset(self._given)

    @property
    def collections(
        self,
    ) -> list[str] | None:
        """Return document's collections, or None if not given."""
        self._ensure_parsed()
        return self._collections.copy() if "collections" in self._given else None

    @collections.setter
    def collections(
        self,
        collections: Iterable[str] | None,
    ) -> None:
        """Replace document's collections; None makes the category not given."""
        self._ensure_parsed()
        names = (
            normalize_names(collections, kind="Collection")
            if collections is not None
            else []
        )
        self._collections = list(dict.fromkeys(names))
        self._set_given("collections", given=collections is not None)

    @property
    def permissions(
        self,
    ) -> list[Permission] | None:
        """Return document's permissions, or None if not given."""
        self._ensure_parsed()
        if "permissions" not in self._given:
            return None
        return self._permissions.copy()

    @permissions.setter
    def permissions(
        self,
        permissions: Mapping[str, str | Iterable[str]]
        | Iterable[Permission | dict]
        | None,
    ) -> None:
        """Replace document's permissions; None makes the category not given.

        Permissions are capabilities per role name (``{'auditor': ['read']}``),
        Permission instances, or permission objects in MarkLogic's JSON shape.

        Raises
        ------
        ValueError
            If a role name is blank or a capability is unknown
        TypeError
            If an item is neither a Permission nor a JSON permission object
        """
        self._ensure_parsed()
        self._permissions = self._get_clean_permissions(permissions)
        self._set_given("permissions", given=permissions is not None)

    @property
    def properties(
        self,
    ) -> dict | None:
        """Return document's properties, or None if not given."""
        self._ensure_parsed()
        if "properties" not in self._given:
            return None
        return copy.deepcopy(self._properties)

    @properties.setter
    def properties(
        self,
        properties: dict | None,
    ) -> None:
        """Replace document's properties; None makes the category not given.

        Raises
        ------
        TypeError
            If a property value is not JSON-serializable
        """
        self._ensure_parsed()
        self._properties = copy.deepcopy(normalize_properties(properties))
        self._set_given("properties", given=properties is not None)

    @property
    def quality(
        self,
    ) -> int | None:
        """Return document's quality, or None if not given."""
        self._ensure_parsed()
        return self._quality if "quality" in self._given else None

    @quality.setter
    def quality(
        self,
        quality: int | None,
    ) -> None:
        """Replace document's quality; None makes the category not given.

        Raises
        ------
        TypeError
            If the quality is not an int
        """
        if quality is not None and (
            isinstance(quality, bool) or not isinstance(quality, int)
        ):
            msg = f"Quality must be an int, not {type(quality).__name__}"
            raise TypeError(msg)
        self._ensure_parsed()
        self._quality = quality if quality is not None else 0
        self._set_given("quality", given=quality is not None)

    @property
    def metadata_values(
        self,
    ) -> dict[str, str] | None:
        """Return document's metadata values, or None if not given."""
        self._ensure_parsed()
        if "metadata_values" not in self._given:
            return None
        return self._metadata_values.copy()

    @metadata_values.setter
    def metadata_values(
        self,
        metadata_values: dict | None,
    ) -> None:
        """Replace document's metadata values; None makes the category not given.

        Raises
        ------
        TypeError
            If a value is not a str, int, float or bool
        """
        self._ensure_parsed()
        self._metadata_values = normalize_metadata_values(metadata_values)
        self._set_given("metadata_values", given=metadata_values is not None)

    def _set_given(
        self,
        category: str,
        *,
        given: bool,
    ) -> None:
        """Mark a category as given or not given."""
        if given:
            self._given.add(category)
        else:
            self._given.discard(category)

    def raw(
        self,
    ) -> bytes | str | None:
        """Return the raw metadata payload, or None if not available.

        Available when the instance was created via ``Metadata(raw=...)`` and
        no field has been read or modified yet. Returns the payload in the
        original type (``bytes`` or ``str``) so consumers can route it to
        bytes-oriented sinks (file writes, multipart bodies) without an
        unnecessary decode/encode round-trip.

        Once a field accessor is called, the raw payload is discarded and
        ``raw()`` returns None; use ``to_json_string()`` / ``to_xml_string()``
        instead.

        Returns
        -------
        bytes | str | None
            The raw payload in its original type, or None if the metadata was
            built from fields or has already been parsed.
        """
        return self._raw

    def add_collections(
        self,
        collections: str | Iterable[str],
    ) -> None:
        """Add collections, keeping the existing ones.

        Parameters
        ----------
        collections : str | Iterable[str]
            A collection name or names

        Raises
        ------
        ValueError
            If collections were not given, or a name is blank
        TypeError
            If a name is not a str
        """
        names = normalize_names(collections, kind="Collection")
        self._ensure_given("collections")
        self._collections = list(dict.fromkeys([*self._collections, *names]))

    def delete_collections(
        self,
        collections: str | Iterable[str],
    ) -> None:
        """Delete collections; names not assigned are ignored.

        Parameters
        ----------
        collections : str | Iterable[str]
            A collection name or names

        Raises
        ------
        ValueError
            If collections were not given, or a name is blank
        TypeError
            If a name is not a str
        """
        names = set(normalize_names(collections, kind="Collection"))
        self._ensure_given("collections")
        self._collections = [name for name in self._collections if name not in names]

    def add_permissions(
        self,
        permissions: Mapping[str, str | Iterable[str]],
    ) -> None:
        """Add capabilities to roles, keeping those they have; new roles are created.

        Parameters
        ----------
        permissions : Mapping[str, str | Iterable[str]]
            Capabilities per role name, e.g. ``{'auditor': ['read']}``

        Raises
        ------
        ValueError
            If permissions were not given, a role name is blank or a capability
            is unknown
        TypeError
            If the argument is not a mapping or a name is not a str
        """
        additions = normalize_permissions(permissions)
        self._ensure_given("permissions")
        capabilities_by_role = self._get_capabilities_by_role()
        for role_name, role_capabilities in additions.items():
            capabilities_by_role.setdefault(role_name, set()).update(role_capabilities)
        self._set_capabilities_by_role(capabilities_by_role)

    def put_permissions(
        self,
        permissions: Mapping[str, str | Iterable[str]],
    ) -> None:
        """Give roles exactly the capabilities passed, keeping the other roles.

        A role passed with no capabilities is removed.

        Parameters
        ----------
        permissions : Mapping[str, str | Iterable[str]]
            Capabilities per role name, e.g. ``{'app-writer': ['read']}``

        Raises
        ------
        ValueError
            If permissions were not given, a role name is blank or a capability
            is unknown
        TypeError
            If the argument is not a mapping or a name is not a str
        """
        replacements = normalize_permissions(permissions)
        self._ensure_given("permissions")
        capabilities_by_role = self._get_capabilities_by_role()
        capabilities_by_role.update(replacements)
        self._set_capabilities_by_role(capabilities_by_role)

    def delete_permissions(
        self,
        role_names: str | Iterable[str],
    ) -> None:
        """Delete the permissions of roles; roles without permissions are ignored.

        Parameters
        ----------
        role_names : str | Iterable[str]
            A role name or names

        Raises
        ------
        ValueError
            If permissions were not given, or a role name is blank
        TypeError
            If a role name is not a str
        """
        names = set(normalize_names(role_names, kind="Role"))
        self._ensure_given("permissions")
        self._permissions = [
            permission
            for permission in self._permissions
            if permission.role_name not in names
        ]

    def _get_capabilities_by_role(
        self,
    ) -> dict[str, set[str]]:
        """Return a mutable copy of the capabilities per role name."""
        return {
            permission.role_name: set(permission.capabilities)
            for permission in self._permissions
        }

    def _set_capabilities_by_role(
        self,
        capabilities_by_role: dict[str, set[str]],
    ) -> None:
        """Replace permissions, dropping roles without capabilities."""
        self._permissions = [
            Permission(role_name, capabilities)
            for role_name, capabilities in capabilities_by_role.items()
            if capabilities
        ]

    def put_properties(
        self,
        properties: Mapping[str, object],
    ) -> None:
        """Set properties, keeping the other ones; None values are ignored.

        Parameters
        ----------
        properties : Mapping[str, object]
            Property values (any JSON value) per name

        Raises
        ------
        ValueError
            If properties were not given
        TypeError
            If the argument is not a mapping or a value is not JSON-serializable
        """
        values = normalize_properties(
            ensure_mapping(properties, kind="Properties"),
        )
        self._ensure_given("properties")
        self._properties.update(copy.deepcopy(values))

    def delete_properties(
        self,
        names: str | Iterable[str],
    ) -> None:
        """Delete properties; names not set are ignored.

        Parameters
        ----------
        names : str | Iterable[str]
            A property name or names

        Raises
        ------
        ValueError
            If properties were not given, or a name is blank
        TypeError
            If a name is not a str
        """
        names_to_delete = normalize_names(names, kind="Property")
        self._ensure_given("properties")
        for name in names_to_delete:
            self._properties.pop(name, None)

    def put_metadata_values(
        self,
        metadata_values: Mapping[str, str | int | float | bool | None],
    ) -> None:
        """Set metadata values, keeping the other ones; None values are ignored.

        Parameters
        ----------
        metadata_values : Mapping[str, str | int | float | bool | None]
            Metadata values per name, stored as the strings MarkLogic stores

        Raises
        ------
        ValueError
            If metadata values were not given
        TypeError
            If the argument is not a mapping or a value is not a str, int,
            float or bool
        """
        values = normalize_metadata_values(
            ensure_mapping(metadata_values, kind="Metadata values"),
        )
        self._ensure_given("metadata_values")
        self._metadata_values.update(values)

    def delete_metadata_values(
        self,
        names: str | Iterable[str],
    ) -> None:
        """Delete metadata values; names not set are ignored.

        Parameters
        ----------
        names : str | Iterable[str]
            A metadata value name or names

        Raises
        ------
        ValueError
            If metadata values were not given, or a name is blank
        TypeError
            If a name is not a str
        """
        names_to_delete = normalize_names(names, kind="Metadata value")
        self._ensure_given("metadata_values")
        for name in names_to_delete:
            self._metadata_values.pop(name, None)

    def _ensure_given(
        self,
        category: str,
    ) -> None:
        """Raise ValueError if a category is not given."""
        self._ensure_parsed()
        if category not in self._given:
            msg = (
                f"Metadata category '{category}' is unknown: read the document with "
                f"its metadata first, or use patch_metadata to change it without "
                f"reading"
            )
            raise ValueError(msg)

    def to_json_string(
        self,
        indent: int | None = None,
    ) -> str:
        """Return a stringified JSON representation of the Metadata instance.

        When the instance was created from a raw JSON payload and no field has
        been read or modified yet, the original payload is returned without
        re-serialization.

        Parameters
        ----------
        indent : int | None
            A number of spaces per indent level

        Returns
        -------
        str
            Metadata in a stringified JSON representation
        """
        if indent is None and self._raw is not None:
            source = (
                self._raw.decode("utf-8") if isinstance(self._raw, bytes) else self._raw
            )
            stripped = source.lstrip()
            if stripped.startswith(("{", "[")):
                return source
        return json.dumps(self.to_json(), indent=indent)

    def to_json(
        self,
    ) -> dict:
        """Return a JSON representation of the Metadata instance."""
        self._ensure_parsed()
        json_categories = {
            "collections": (self._COLLECTIONS_KEY, self._collections.copy()),
            "permissions": (
                self._PERMISSIONS_KEY,
                [p.to_json() for p in self._permissions],
            ),
            "properties": (self._PROPERTIES_KEY, copy.deepcopy(self._properties)),
            "quality": (self._QUALITY_KEY, self._quality),
            "metadata_values": (
                self._METADATA_VALUES_KEY,
                self._metadata_values.copy(),
            ),
        }
        return dict(
            json_categories[category]
            for category in self._CATEGORIES
            if category in self._given
        )

    def to_xml_string(
        self,
        indent: int | None = None,
    ) -> str:
        """Return a stringified XML representation of the Metadata instance.

        When the instance was created from a raw XML payload and no field has
        been read or modified yet, the original payload is returned without
        re-serialization.

        Parameters
        ----------
        indent : int | None
            A number of spaces per indent level

        Returns
        -------
        str
            Metadata in a stringified XML representation
        """
        if indent is None and self._raw is not None:
            source = (
                self._raw.decode("utf-8") if isinstance(self._raw, bytes) else self._raw
            )
            if source.lstrip().startswith("<"):
                return source
        metadata_xml = cast("XmlNode", self.to_xml().getroot())
        if indent is not None:
            etree.indent(metadata_xml, space=" " * indent)
        metadata_str = etree.tostring(
            metadata_xml,
            encoding="UTF-8",
            xml_declaration=True,
        )
        return _normalize_xml_declaration(metadata_str).decode("utf-8")

    def to_xml(
        self,
    ) -> XmlTree:
        """Return an XML representation of the Metadata instance."""
        self._ensure_parsed()
        root = etree.Element(self._METADATA_TAG, nsmap={"rapi": self._RAPI_NS_URI})

        xml_categories = {
            "collections": self._to_xml_collections,
            "permissions": self._to_xml_permissions,
            "properties": self._to_xml_properties,
            "quality": self._to_xml_quality,
            "metadata_values": self._to_xml_metadata_values,
        }
        for category in self._CATEGORIES:
            if category in self._given:
                xml_categories[category](root)
        return etree.ElementTree(root)

    def _to_xml_collections(
        self,
        root: XmlNode,
    ) -> None:
        """Add collections node to Metadata root."""
        parent = etree.SubElement(root, self._COLLECTIONS_TAG)
        for collection in self._collections:
            child = etree.SubElement(parent, self._COLLECTION_TAG)
            child.text = collection

    def _to_xml_permissions(
        self,
        root: XmlNode,
    ) -> None:
        """Add permissions node to Metadata root."""
        permissions = etree.SubElement(root, self._PERMISSIONS_TAG)
        for perm in self._permissions:
            for cap in sorted(perm.capabilities):
                permission = etree.SubElement(permissions, self._PERMISSION_TAG)
                role_name = etree.SubElement(permission, self._ROLE_NAME_TAG)
                capability = etree.SubElement(permission, self._CAPABILITY_TAG)
                role_name.text = perm.role_name
                capability.text = cap

    def _to_xml_properties(
        self,
        root: XmlNode,
    ) -> None:
        """Add properties node to Metadata root."""
        properties = etree.SubElement(
            root,
            self._PROPERTIES_TAG,
            nsmap={"prop": self._PROP_NS_URI},
        )
        # MarkLogic's JSON view of properties drops untyped elements standing next
        # to json/basic ones, so typed properties make every property typed.
        typed = any(not isinstance(value, str) for value in self._properties.values())
        for prop_name, prop_value in self._properties.items():
            if not typed:
                property_ = etree.SubElement(properties, prop_name)
                property_.text = prop_value
            else:
                attrs = {
                    "type": self._get_json_basic_type(prop_value),
                }
                property_ = etree.SubElement(
                    properties,
                    f"{{{self._JSON_BASIC_NS_URI}}}{prop_name}",
                    attrib=attrs,
                    nsmap={None: self._JSON_BASIC_NS_URI},
                )
                self._to_xml_json_basic_value(property_, prop_value)

    @classmethod
    def _to_xml_json_basic_value(
        cls,
        element: XmlNode,
        value: object,
    ) -> None:
        """Write a JSON value into an element in MarkLogic's ``json/basic`` form."""
        children: list[tuple[str, object]]
        if isinstance(value, dict):
            children = list(value.items())
        elif isinstance(value, (list, tuple)):
            children = [("item", item) for item in value]
        else:
            if value is not None:
                element.text = value if isinstance(value, str) else json.dumps(value)
            return
        for name, child_value in children:
            attrs = {"type": cls._get_json_basic_type(child_value)}
            child = etree.SubElement(
                element,
                f"{{{cls._JSON_BASIC_NS_URI}}}{name}",
                attrib=attrs,
            )
            cls._to_xml_json_basic_value(child, child_value)

    @staticmethod
    def _get_json_basic_type(
        value: object,
    ) -> str:
        """Return the ``json/basic`` type name of a JSON value."""
        if value is None:
            return "null"
        if isinstance(value, bool):
            return "boolean"
        if isinstance(value, (int, float)):
            return "number"
        if isinstance(value, dict):
            return "object"
        if isinstance(value, (list, tuple)):
            return "array"
        return "string"

    def _to_xml_quality(
        self,
        root: XmlNode,
    ) -> None:
        """Add quality node to Metadata root."""
        quality = etree.SubElement(root, self._QUALITY_TAG)
        quality.text = str(self._quality)

    def _to_xml_metadata_values(
        self,
        root: XmlNode,
    ) -> None:
        """Add metadata values node to Metadata root."""
        values = etree.SubElement(root, self._METADATA_VALUES_TAG)
        for metadata_name, metadata_value in self._metadata_values.items():
            attrs = {self._KEY_ATTR: metadata_name}
            child = etree.SubElement(values, self._METADATA_VALUE_TAG, attrib=attrs)
            child.text = metadata_value

    @classmethod
    def _get_clean_permissions(
        cls,
        source_permissions: Mapping[str, str | Iterable[str]]
        | Iterable[Permission | dict]
        | None,
    ) -> list[Permission]:
        """Return permissions as a list with one Permission per role.

        Parameters
        ----------
        source_permissions : Mapping | Iterable[Permission | dict] | None
            Capabilities per role name, Permission instances, or permission
            objects in MarkLogic's JSON shape (``role-name``, ``capabilities``).
            For a role given more than once, the first Permission is kept.

        Returns
        -------
        list[Permission]
            A clean permissions list

        Raises
        ------
        ValueError
            If a role name is blank or a capability is unknown
        TypeError
            If an item is neither a Permission nor a JSON permission object
        """
        if source_permissions is None:
            return []
        if isinstance(source_permissions, Mapping):
            return [
                Permission(role_name, capabilities)
                for role_name, capabilities in normalize_permissions(
                    source_permissions,
                ).items()
            ]
        permissions: dict[str, Permission] = {}
        for item in source_permissions:
            permission = cls._to_permission(item)
            existing = permissions.setdefault(permission.role_name, permission)
            if existing is not permission:
                logger.warning(
                    "Ignoring permission [%s]: role [%s] is already used in [%s]",
                    permission,
                    permission.role_name,
                    existing,
                )
        return list(permissions.values())

    @staticmethod
    def _to_permission(
        item: Permission | dict,
    ) -> Permission:
        """Return a Permission from a Permission or a JSON permission object."""
        if isinstance(item, Permission):
            return item
        if isinstance(item, Mapping) and "role-name" in item:
            return Permission(item["role-name"], item.get("capabilities", []))
        msg = (
            f"Permissions must be Permission instances or JSON permission "
            f"objects, not {type(item).__name__}"
        )
        raise TypeError(msg)


class Permission:
    """An immutable MarkLogic document permission: a role and its capabilities."""

    READ: str = "read"
    INSERT: str = "insert"
    UPDATE: str = "update"
    NODE_UPDATE: str = "node-update"
    EXECUTE: str = "execute"

    _CAPABILITIES: ClassVar[frozenset[str]] = frozenset(
        {READ, INSERT, UPDATE, NODE_UPDATE, EXECUTE},
    )

    __slots__ = ("_capabilities", "_role_name")

    def __init__(
        self,
        role_name: str,
        capabilities: str | Iterable[str],
    ) -> None:
        """Initialize a Permission instance.

        Parameters
        ----------
        role_name : str
            A role name
        capabilities : str | Iterable[str]
            A capability or capabilities

        Raises
        ------
        ValueError
            If the role name is blank or a capability is not a MarkLogic
            capability
        TypeError
            If a name is not a str
        """
        normalize_names(role_name, kind="Role")
        capability_names = frozenset(normalize_names(capabilities, kind="Capability"))
        self._ensure_known_capabilities(capability_names)
        self._role_name = role_name
        self._capabilities = capability_names

    def __eq__(
        self,
        other: object,
    ) -> bool:
        """Verify if Permission instances are equal.

        Parameters
        ----------
        other : object
            An object to compare

        Returns
        -------
        bool
            True if the other is a Permission with the same role and
            capabilities. Otherwise, False.
        """
        return (
            isinstance(other, Permission)
            and self._role_name == other.role_name
            and self._capabilities == other.capabilities
        )

    def __hash__(
        self,
    ) -> int:
        """Generate a hash value from the role name and capabilities."""
        return hash((self._role_name, self._capabilities))

    def __repr__(
        self,
    ) -> str:
        """Return a string representation of the Permission instance."""
        capabilities = ", ".join(repr(cap) for cap in sorted(self._capabilities))
        return (
            f"Permission("
            f"role_name='{self._role_name}', "
            f"capabilities={{{capabilities}}})"
        )

    @property
    def role_name(
        self,
    ) -> str:
        """Return permission's role name."""
        return self._role_name

    @property
    def capabilities(
        self,
    ) -> frozenset[str]:
        """Return permission's capabilities."""
        return self._capabilities

    def to_json(
        self,
    ) -> dict:
        """Return a JSON representation of the Permission instance."""
        return {
            "role-name": self._role_name,
            "capabilities": sorted(self._capabilities),
        }

    @classmethod
    def _ensure_known_capabilities(
        cls,
        capabilities: frozenset[str],
    ) -> None:
        """Raise ValueError naming capabilities MarkLogic does not know."""
        unknown = capabilities - cls._CAPABILITIES
        if unknown:
            msg = (
                f"Unknown capability: {', '.join(sorted(unknown))}; "
                f"allowed: {', '.join(sorted(cls._CAPABILITIES))}"
            )
            raise ValueError(msg)


def normalize_names(
    names: str | Iterable[str],
    *,
    kind: str,
) -> list[str]:
    """Return names as a list: a str is one name, an iterable gives many.

    Parameters
    ----------
    names : str | Iterable[str]
        A name or names
    kind : str
        What the names are, for error messages (e.g. ``Collection``)

    Returns
    -------
    list[str]
        The names in their order

    Raises
    ------
    ValueError
        If a name is blank
    TypeError
        If the argument or a name is not a str
    """
    if isinstance(names, str):
        names = [names]
    elif not isinstance(names, Iterable):
        type_name = type(names).__name__
        msg = f"{kind} names must be str or an iterable of str, not {type_name}"
        raise TypeError(msg)
    normalized = list(names)
    for name in normalized:
        if not isinstance(name, str):
            msg = f"{kind} names must be str, not {type(name).__name__}"
            raise TypeError(msg)
        if not name.strip():
            msg = f"{kind} name must not be blank"
            raise ValueError(msg)
    return normalized


def normalize_permissions(
    permissions: Mapping[str, str | Iterable[str]],
) -> dict[str, set[str]]:
    """Return validated capabilities per role name.

    Parameters
    ----------
    permissions : Mapping[str, str | Iterable[str]]
        Capabilities per role name, e.g. ``{'auditor': ['read']}``

    Returns
    -------
    dict[str, set[str]]
        Capability names per role name

    Raises
    ------
    ValueError
        If a role name is blank or a capability is unknown
    TypeError
        If the argument is not a mapping or a name is not a str
    """
    normalized: dict[str, set[str]] = {}
    for role_name, capabilities in ensure_mapping(
        permissions,
        kind="Permissions",
    ).items():
        normalize_names(role_name, kind="Role")
        permission = Permission(
            role_name,
            set(normalize_names(capabilities, kind="Capability")),
        )
        normalized[role_name] = set(permission.capabilities)
    return normalized


def ensure_mapping(
    value: object,
    *,
    kind: str,
) -> dict:
    """Return a mapping argument as a dict.

    Parameters
    ----------
    value : object
        An argument expected to be a mapping
    kind : str
        What the argument is, for error messages (e.g. ``Properties``)

    Returns
    -------
    dict
        The mapping's items

    Raises
    ------
    TypeError
        If the argument is not a mapping
    """
    if not isinstance(value, Mapping):
        msg = f"{kind} must be a mapping, not {type(value).__name__}"
        raise TypeError(msg)
    return dict(value)


def normalize_properties(
    properties: Mapping[str, object] | None,
) -> dict:
    """Return properties without None values, keeping their JSON types.

    Parameters
    ----------
    properties : Mapping[str, object] | None
        Property values per name

    Returns
    -------
    dict
        Properties whose values are JSON values

    Raises
    ------
    TypeError
        If a property value is not JSON-serializable
    """
    if not properties:
        return {}
    for name, value in properties.items():
        _ensure_json_property(name, value)
    return {name: value for name, value in properties.items() if value is not None}


def _ensure_json_property(
    name: str,
    value: object,
) -> None:
    """Raise TypeError if a property value is not JSON-serializable."""
    try:
        json.dumps(value)
    except TypeError:
        msg = f"Property '{name}' must be a JSON value, not {type(value).__name__}"
        raise TypeError(msg) from None


def normalize_metadata_values(
    metadata_values: Mapping[str, object] | None,
) -> dict[str, str]:
    """Return metadata values without None values, as the strings MarkLogic stores.

    Parameters
    ----------
    metadata_values : Mapping[str, object] | None
        Metadata values per name

    Returns
    -------
    dict[str, str]
        Metadata values with string values (``True`` as ``"true"``)

    Raises
    ------
    TypeError
        If a value is not a str, int, float or bool
    """
    if not metadata_values:
        return {}
    return {
        name: _to_metadata_value_string(name, value)
        for name, value in metadata_values.items()
        if value is not None
    }


def _to_metadata_value_string(
    name: str,
    value: object,
) -> str:
    """Return a metadata value as the string MarkLogic stores for it."""
    if isinstance(value, str):
        return value
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        # ponytail: exponent floats do not round trip (1e+20 here, 1.0E20 on
        # the server); format like xs:double if that matters
        return str(value)
    msg = (
        f"Metadata value '{name}' must be a str, int, float or bool, "
        f"not {type(value).__name__}"
    )
    raise TypeError(msg)
