"""Pure, I/O-free building blocks of document writes.

The write planner chooses the requests of a ``write`` call; the metadata patch
builder turns ``patch_metadata`` keywords into patches.
"""

from __future__ import annotations

import copy
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import ClassVar, Literal, cast

from mlclient import exceptions
from mlclient.models.documents import (
    Document,
    Metadata,
    MetadataDocument,
    ensure_mapping,
    normalize_metadata_values,
    normalize_names,
    normalize_permissions,
    normalize_properties,
)


class MetadataPatchBuilder:
    """Build the JSON patch of a ``patch_metadata`` call from its keywords."""

    _MODIFYING_KEYWORDS: ClassVar[dict[str, tuple[str, ...]]] = {
        "collections": ("add_collections", "delete_collections"),
        "permissions": ("add_permissions", "put_permissions", "delete_permissions"),
        "properties": ("put_properties", "delete_properties"),
        "metadata_values": ("put_metadata_values", "delete_metadata_values"),
    }

    @classmethod
    def build(
        cls,
        changes: Mapping[str, object],
        *,
        temporal: bool = False,
    ) -> list[dict]:
        """Return the JSON patches for ``PATCH /v1/documents?category=metadata``.

        One patch normally; one patch per category when a change may leave
        collections or properties empty next to a change of another category.

        Parameters
        ----------
        changes : Mapping[str, object]
            ``patch_metadata`` keywords and their values; None means not given.
        temporal : bool, default False
            Whether the documents are temporal.

        Returns
        -------
        list[dict]
            ``{"patch": [...]}`` bodies, to apply to a document in order.

        Raises
        ------
        WrongParametersError
            If nothing is changed, a category is both replaced and modified, a
            value is both added (or put) and deleted, or collections are emptied
            on a temporal document.
        ValueError
            If a name is blank or a capability is unknown.
        TypeError
            If a value has the wrong type.
        """
        given = {name: value for name, value in changes.items() if value is not None}
        if not given:
            msg = "patch_metadata requires at least one change"
            raise exceptions.WrongParametersError(msg)
        cls._reject_replacing_and_modifying(given)
        replaced = Metadata(
            collections=cast("list | None", given.get("collections")),
            permissions=cast("Mapping | None", given.get("permissions")),
            properties=cast("dict | None", given.get("properties")),
            quality=cast("int | None", given.get("quality")),
            metadata_values=cast("dict | None", given.get("metadata_values")),
        )
        for category in ("collections", "permissions", "properties"):
            if category in given:
                given[category] = getattr(replaced, category)
        if temporal and replaced.collections == []:
            cls._reject_emptying_temporal_collections()
        operations = {
            "collections": cls._collections_operations(replaced, given),
            "permissions": cls._permissions_operations(replaced, given),
            "properties": cls._properties_operations(replaced, given),
            "quality": cls._quality_operations(replaced),
            "metadata_values": cls._metadata_values_operations(replaced, given),
        }
        operations = {category: ops for category, ops in operations.items() if ops}
        if cls._may_hit_emptying_bug(given, set(operations)):
            return [{"patch": ops} for ops in operations.values()]
        return [{"patch": [op for ops in operations.values() for op in ops]}]

    @classmethod
    def _may_hit_emptying_bug(
        cls,
        given: dict,
        changed: set[str],
    ) -> bool:
        """Return whether one patch could hit MarkLogic's emptying bug.

        MarkLogic 12.1 rejects (REST-INVALIDPARAM "metadata provided but not
        specified") a metadata patch that leaves collections or properties
        empty when it also writes another category (quality and metadata values
        are always written, even when emptied): modifiable-json-metadata in
        rest-api/models/document-model-update.xqy keeps the emptied category in
        the metadata it writes. A patch that only empties categories works.
        Whether a delete empties a category is unknown without reading, so such
        calls patch one category at a time.
        Return False here once MarkLogic fixes the bug.
        """
        emptied = {
            category
            for category in ("collections", "permissions", "properties")
            if category in given and not given[category]
        }
        may_be_emptied = emptied - {"permissions"} | {
            category
            for category, keyword in (
                ("collections", "delete_collections"),
                ("properties", "delete_properties"),
            )
            if keyword in given
        }
        may_stay_non_empty = changed - emptied
        return bool(may_be_emptied) and len(changed) > 1 and bool(may_stay_non_empty)

    @staticmethod
    def _reject_emptying_temporal_collections() -> None:
        """Reject emptying collections a temporal document would silently keep.

        MarkLogic answers a patch deleting all collections of a temporal
        document with 204 and changes nothing.
        """
        msg = (
            "collections=[] cannot be patched on a temporal document: MarkLogic "
            "ignores it; name the collections with delete_collections, or write "
            "the document with collections=[]"
        )
        raise exceptions.WrongParametersError(msg)

    @classmethod
    def _reject_replacing_and_modifying(
        cls,
        given: dict,
    ) -> None:
        """Reject a category given both as a replacement and as a modification."""
        for category, modifying in cls._MODIFYING_KEYWORDS.items():
            used = [name for name in modifying if name in given]
            if category in given and used:
                msg = (
                    f"{category} replaces the category and cannot be combined with "
                    f"{', '.join(used)}"
                )
                raise exceptions.WrongParametersError(msg)

    @classmethod
    def _collections_operations(
        cls,
        replaced: Metadata,
        given: dict,
    ) -> list[dict]:
        """Return operations for collections."""
        array = "/array-node('collections')"
        if replaced.collections is not None:
            return [
                _delete(f"{array}/node()"),
                *(_insert(array, name) for name in replaced.collections),
            ]
        added = _names(given, "add_collections", "Collection")
        deleted = _names(given, "delete_collections", "Collection")
        _reject_overlap(added, deleted, "Collection", "added and deleted")
        return [
            *(_delete(f"/collections[. = {_xpath_string(name)}]") for name in deleted),
            *(_insert(array, name) for name in added),
        ]

    @classmethod
    def _permissions_operations(
        cls,
        replaced: Metadata,
        given: dict,
    ) -> list[dict]:
        """Return operations for permissions."""
        array = "/array-node('permissions')"
        if replaced.permissions is not None:
            return [
                _delete(f"{array}/node()"),
                *(
                    _insert(array, permission.to_json())
                    for permission in replaced.permissions
                ),
            ]
        added = _permissions(given, "add_permissions")
        put = _permissions(given, "put_permissions")
        deleted = _names(given, "delete_permissions", "Role")
        _reject_overlap(list(added), list(put), "Role", "added and put")
        _reject_overlap(list(added), deleted, "Role", "added and deleted")
        _reject_overlap(list(put), deleted, "Role", "put and deleted")
        return [
            *(_delete(_role_select(role)) for role in [*deleted, *put]),
            *(
                _insert(
                    array,
                    {"role-name": role, "capabilities": sorted(capabilities)},
                )
                for role, capabilities in [*added.items(), *put.items()]
                if capabilities
            ),
        ]

    @classmethod
    def _properties_operations(
        cls,
        replaced: Metadata,
        given: dict,
    ) -> list[dict]:
        """Return operations for properties."""
        return _map_operations(
            "/properties",
            replaced.properties,
            normalize_properties(
                ensure_mapping(given["put_properties"], kind="Properties")
                if "put_properties" in given
                else None,
            ),
            _names(given, "delete_properties", "Property"),
            "Property",
        )

    @classmethod
    def _quality_operations(
        cls,
        replaced: Metadata,
    ) -> list[dict]:
        """Return the operation replacing quality, if it is given."""
        if replaced.quality is None:
            return []
        return [{"replace": {"select": "/quality", "content": replaced.quality}}]

    @classmethod
    def _metadata_values_operations(
        cls,
        replaced: Metadata,
        given: dict,
    ) -> list[dict]:
        """Return operations for metadata values."""
        return _map_operations(
            "/metadataValues",
            replaced.metadata_values,
            normalize_metadata_values(
                ensure_mapping(given["put_metadata_values"], kind="Metadata values")
                if "put_metadata_values" in given
                else None,
            ),
            _names(given, "delete_metadata_values", "Metadata value"),
            "Metadata value",
        )


def _map_operations(
    context: str,
    replacement: dict | None,
    put: dict,
    deleted: list[str],
    kind: str,
) -> list[dict]:
    """Return operations for a map category: a replacement, or puts and deletes.

    A put key is deleted first, then inserted: one patch handles a new and an
    existing key alike, which ``replace-insert`` with one content cannot.
    """
    if replacement is not None:
        operations = [_delete(f"{context}/node()")]
        if replacement:
            operations.append(_insert(context, replacement))
        return operations
    _reject_overlap(list(put), deleted, kind, "put and deleted")
    operations = [
        _delete(f"{context}/node({_xpath_string(name)})") for name in [*deleted, *put]
    ]
    if put:
        operations.append(_insert(context, put))
    return operations


def _names(
    given: dict,
    keyword: str,
    kind: str,
) -> list[str]:
    """Return the normalised names of a set-like keyword, or none."""
    if keyword not in given:
        return []
    return list(dict.fromkeys(normalize_names(given[keyword], kind=kind)))


def _permissions(
    given: dict,
    keyword: str,
) -> dict[str, set[str]]:
    """Return the normalised capabilities per role of a permission keyword."""
    if keyword not in given:
        return {}
    return normalize_permissions(given[keyword])


def _reject_overlap(
    first: Iterable[str],
    second: Iterable[str],
    kind: str,
    relation: str,
) -> None:
    """Reject a name used by two keywords that contradict each other."""
    both = sorted(set(first) & set(second))
    if both:
        names = ", ".join(both)
        msg = f"{kind} names cannot be both {relation}: {names}"
        raise exceptions.WrongParametersError(msg)


def _role_select(
    role: str,
) -> str:
    """Return the path selecting a role's permission object."""
    return f"/permissions[role-name = {_xpath_string(role)}]"


def _delete(
    select: str,
) -> dict:
    """Return a delete operation."""
    return {"delete": {"select": select}}


def _insert(
    context: str,
    content: object,
) -> dict:
    """Return an insert operation appending content as the last child."""
    return {
        "insert": {"context": context, "position": "last-child", "content": content},
    }


def _xpath_string(
    value: str,
) -> str:
    """Return value as an XPath string literal, quoting it the way it allows.

    Raises
    ------
    WrongParametersError
        If the value holds both quote characters: patch paths have no
        functions, so no literal (``concat``) can express it.
    """
    if '"' not in value:
        return f'"{value}"'
    if "'" not in value:
        return f"'{value}'"
    msg = f"A name with both ' and \" cannot be selected in a patch: {value}"
    raise exceptions.WrongParametersError(msg)


_ALL_CATEGORIES = frozenset(
    {"collections", "permissions", "properties", "quality", "metadata_values"},
)
_PUT_PARAMETER_CATEGORIES = frozenset({"collections", "quality", "metadata_values"})
SERVER_CATEGORY_NAMES: dict[str, str] = {
    "collections": "collections",
    "permissions": "permissions",
    "properties": "properties",
    "quality": "quality",
    "metadata_values": "metadata-values",
}


WritePath = Literal[
    "RMW-B",
    "POST-B",
    "PUT-C",
    "PUT-CP",
    "PUT-M",
    "PATCH-M",
    "empty properties",
    "empty collections",
]
"""The request patterns of ``write``, as the debug log names them."""


@dataclass(frozen=True)
class SingleWrite:
    """The one request writing a document whose metadata is kept.

    Attributes
    ----------
    path : WritePath
        ``PUT-C`` (content only), ``PUT-CP`` (content with collections,
        quality and metadata values as request parameters), ``PUT-M`` (given
        metadata categories, no content) or ``PATCH-M`` (metadata patch).
    document : Document
        The document to write.
    """

    path: WritePath
    document: Document


@dataclass(frozen=True)
class WritePlan:
    """The requests of a ``write`` call, before any is sent.

    Attributes
    ----------
    as_given : tuple[Document | Metadata, ...]
        Parts sent in the bulk ``POST`` as they are.
    merged : tuple[Document, ...]
        Documents whose stored metadata is read and merged with what they give,
        then sent in the same bulk ``POST``.
    single : SingleWrite | None
        The one document written by a single request instead.
    emptied_properties : tuple[str, ...]
        URIs whose properties are emptied after the ``POST``, which keeps
        properties given as empty.
    emptied_collections : tuple[str, ...]
        URIs of metadata-only documents whose collections are emptied after the
        ``POST``, which ignores empty collections of a metadata-only part.
    """

    as_given: tuple[Document | Metadata, ...] = ()
    merged: tuple[Document, ...] = ()
    single: SingleWrite | None = None
    emptied_properties: tuple[str, ...] = ()
    emptied_collections: tuple[str, ...] = ()


class WritePlanner:
    """Choose the requests of a ``write`` call from its documents alone."""

    @classmethod
    def plan(
        cls,
        data: Document | Metadata | Sequence[Document | Metadata],
        *,
        metadata_reset_ok: bool,
        temporal: bool,
        transform: str | None,
    ) -> WritePlan:
        """Return the plan of a ``write`` call.

        Parameters
        ----------
        data : Document | Metadata | Sequence[Document | Metadata]
            The documents, and with metadata_reset_ok bare Metadata parts.
        metadata_reset_ok : bool
            Whether metadata a document omits may go back to server defaults.
        temporal : bool
            Whether the call writes to a temporal collection.
        transform : str | None
            The content transform of the call.

        Returns
        -------
        WritePlan
            The requests to send.

        Raises
        ------
        WrongParametersError
            If a URI appears twice, a bare Metadata part is given without
            metadata_reset_ok, a metadata-only document gives nothing or is
            combined with a transform or with metadata_reset_ok.
        """
        items = list(data) if isinstance(data, Sequence) else [data]
        cls._reject_duplicate_uris(items)
        if transform is not None:
            cls._reject_transformed_metadata_documents(items)
        if metadata_reset_ok:
            return cls._reset_plan(items)
        return cls._keeping_plan(items, temporal=temporal)

    @classmethod
    def _keeping_plan(
        cls,
        items: list[Document | Metadata],
        *,
        temporal: bool,
    ) -> WritePlan:
        """Plan a write that keeps the metadata a document does not give."""
        documents = cls._documents_only(items)
        complete = [doc for doc in documents if cls._is_sent_as_given(doc)]
        keeping = [doc for doc in documents if not cls._is_sent_as_given(doc)]
        single_path = (
            cls._single_path(keeping[0], temporal=temporal)
            if len(keeping) == 1
            else None
        )
        single = SingleWrite(single_path, keeping[0]) if single_path else None
        merged = [] if single else keeping
        posted = [*complete, *merged]
        emptied_properties = [
            cast("str", doc.uri) for doc in posted if doc.metadata.properties == {}
        ]
        emptied_collections = [
            cast("str", doc.uri)
            for doc in posted
            if isinstance(doc, MetadataDocument) and doc.metadata.collections == []
        ]
        return WritePlan(
            tuple(complete),
            tuple(merged),
            single,
            tuple(emptied_properties),
            tuple(emptied_collections),
        )

    @staticmethod
    def _is_sent_as_given(
        document: Document,
    ) -> bool:
        """Tell whether a document's metadata is posted with nothing read.

        A metadata-only document emptying its collections is read first: its
        collections are emptied after the POST, on a temporal document by name.
        """
        metadata = document.metadata
        emptying_collections = (
            isinstance(document, MetadataDocument) and metadata.collections == []
        )
        return metadata.given == _ALL_CATEGORIES and not emptying_collections

    @classmethod
    def _single_path(
        cls,
        document: Document,
        *,
        temporal: bool,
    ) -> WritePath | None:
        """Return the single-request path of a document, or None for read-merge."""
        metadata = document.metadata
        given = metadata.given
        if any(getattr(metadata, name) in ([], {}) for name in given):
            return None
        if isinstance(document, MetadataDocument):
            return "PATCH-M" if temporal else "PUT-M"
        if temporal:
            return None
        if not given:
            return "PUT-C"
        if given <= _PUT_PARAMETER_CATEGORIES:
            return "PUT-CP"
        return None

    @classmethod
    def _reset_plan(
        cls,
        items: list[Document | Metadata],
    ) -> WritePlan:
        """Plan one bulk POST; empty categories count as omitted."""
        for item in items:
            if isinstance(item, MetadataDocument):
                msg = (
                    f"Metadata-only document [{item.uri}] cannot be written with "
                    f"metadata_reset_ok=True: the server keeps its omitted categories "
                    f"instead of resetting them; write it with the default, or use "
                    f"patch_metadata"
                )
                raise exceptions.WrongParametersError(msg)
        return WritePlan(
            as_given=tuple(cls._without_empty_categories(item) for item in items),
        )

    @staticmethod
    def _without_empty_categories(
        item: Document | Metadata,
    ) -> Document | Metadata:
        """Return the item with empty given categories made omitted."""
        metadata = item if isinstance(item, Metadata) else item.metadata
        empty = [name for name in metadata.given if getattr(metadata, name) in ([], {})]
        if not empty:
            return item
        trimmed = copy.copy(metadata)
        for name in empty:
            setattr(trimmed, name, None)
        return trimmed if isinstance(item, Metadata) else item.copy(metadata=trimmed)

    @staticmethod
    def _documents_only(
        items: list[Document | Metadata],
    ) -> list[Document]:
        """Return the documents, rejecting bare Metadata parts and empty updates."""
        documents: list[Document] = []
        for item in items:
            if isinstance(item, Metadata):
                msg = (
                    "A bare Metadata part (default metadata for the documents after "
                    "it) is valid only with metadata_reset_ok=True"
                )
                raise exceptions.WrongParametersError(msg)
            if isinstance(item, MetadataDocument) and not item.metadata.given:
                msg = f"Metadata-only document [{item.uri}] gives no metadata category"
                raise exceptions.WrongParametersError(msg)
            documents.append(item)
        return documents

    @staticmethod
    def _reject_duplicate_uris(
        items: list[Document | Metadata],
    ) -> None:
        """Reject a URI written twice in one call."""
        seen: set[str] = set()
        for item in items:
            uri = getattr(item, "uri", None)
            if uri is not None and uri in seen:
                msg = f"URI [{uri}] is written twice in one write"
                raise exceptions.WrongParametersError(msg)
            if uri is not None:
                seen.add(uri)

    @staticmethod
    def _reject_transformed_metadata_documents(
        items: list[Document | Metadata],
    ) -> None:
        """Reject a transform on a call writing a metadata-only document."""
        for item in items:
            if isinstance(item, MetadataDocument):
                msg = (
                    f"transform applies to content and cannot be combined with the "
                    f"metadata-only document [{item.uri}]"
                )
                raise exceptions.WrongParametersError(msg)


def merge_metadata(
    stored: Metadata | None,
    given: Metadata,
) -> Metadata:
    """Return the stored metadata with every category the document gives replaced.

    Parameters
    ----------
    stored : Metadata | None
        The metadata read from the server; None for a document that does not
        exist yet.
    given : Metadata
        The metadata the document gives.

    Returns
    -------
    Metadata
        All five categories when stored is known, the given ones otherwise.
    """
    merged = copy.copy(stored if stored is not None else given)
    for name in given.given:
        setattr(merged, name, getattr(given, name))
    return merged
