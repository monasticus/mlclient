from __future__ import annotations

import asyncio
import copy
from collections.abc import Iterator
from contextlib import contextmanager
from uuid import uuid4

import pytest

from mlclient import AsyncMLClient, MLClient
from mlclient.exceptions import MarkLogicError
from mlclient.models import Metadata, MetadataDocument, Permission, XMLDocument

TEMPORAL_INDEXES = ("systemStart", "systemEnd", "validStart", "validEnd")
TEMPORAL_CONTENT = (
    b"<root><systemStart/><systemEnd/>"
    b"<validStart>2026-01-01T00:00:00Z</validStart>"
    b"<validEnd>2027-01-01T00:00:00Z</validEnd>"
    b"<v>%d</v></root>"
)
READER = Permission("rest-reader", {Permission.READ})
WRITER = Permission("rest-writer", {Permission.UPDATE})
STORED = Metadata(
    collections=["c-stored"],
    permissions=[READER, WRITER],
    properties={"p-stored": "v"},
    quality=3,
    metadata_values={"k-stored": "v"},
)
CHANGES = {
    "nothing": {},
    "collections": {"collections": ["c-new"]},
    "collections-empty": {"collections": []},
    "quality": {"quality": 7},
    "values": {"metadata_values": {"k-new": "v"}},
    "values-empty": {"metadata_values": {}},
    "permissions": {
        "permissions": [
            Permission("rest-reader", {Permission.READ, Permission.UPDATE}),
        ],
    },
    "properties": {"properties": {"p-new": "v"}},
    "properties-empty": {"properties": {}},
    "mixed": {"collections": ["c-new"], "quality": 7, "properties": {}},
}
WRITTEN_AS = ("alone", "with-another-document", "metadata-only")


@pytest.fixture(scope="module")
def ml():
    with MLClient() as client:
        yield client


@pytest.fixture(scope="module")
def database(ml):
    """Return a database of its own with a temporal collection."""
    name = f"mlclient-write-test-{uuid4().hex}"
    temporal_collection = f"{name}-temporal"
    ml.manage.databases.create(
        {
            "database-name": name,
            "schema-database": "Schemas",
            "range-element-index": _temporal_indexes(),
        },
    ).raise_for_status()
    try:
        host = ml.eval.xquery("xdmp:host-name(xdmp:host())")
        ml.manage.forests.create(
            {"forest-name": name, "host": host, "database": name},
        ).raise_for_status()
        _create_temporal_collection(ml, name, temporal_collection)
        yield name, temporal_collection
    finally:
        ml.manage.databases.delete(name, forest_delete="data").raise_for_status()
        _remove_temporal_collection(ml, temporal_collection)


@pytest.mark.parametrize("change", CHANGES)
@pytest.mark.parametrize("written_as", WRITTEN_AS)
def test_write_keeps_what_a_document_does_not_give(ml, database, change, written_as):
    db, _ = database
    uri, other_uri = _uris(f"{change}-{written_as}")
    ml.documents.write(
        [XMLDocument(b"<v>1</v>", uri, STORED), XMLDocument(b"<v>1</v>", other_uri)],
        database=db,
        metadata_reset_ok=True,
    )
    if written_as == "metadata-only" and not CHANGES[change]:
        pytest.skip("a metadata-only document must give a category")

    ml.documents.write(
        _documents(uri, other_uri, CHANGES[change], written_as, b"<v>2</v>"),
        database=db,
    )

    stored = ml.documents(database=db).read(uri, category=["content", "metadata"])
    assert stored.metadata == _expected(CHANGES[change])
    expected_content = b"<v>1</v>" if written_as == "metadata-only" else b"<v>2</v>"
    assert expected_content in stored.content_bytes


@pytest.mark.parametrize("change", CHANGES)
@pytest.mark.parametrize("written_as", WRITTEN_AS)
def test_write_keeps_what_a_temporal_document_does_not_give(
    ml,
    database,
    change,
    written_as,
):
    db, temporal_collection = database
    uri, other_uri = _uris(f"temporal-{change}-{written_as}")
    ml.documents.write(
        [
            XMLDocument(TEMPORAL_CONTENT % 1, uri, STORED),
            XMLDocument(TEMPORAL_CONTENT % 1, other_uri, STORED),
        ],
        database=db,
        temporal_collection=temporal_collection,
        metadata_reset_ok=True,
    )
    if written_as == "metadata-only" and not CHANGES[change]:
        pytest.skip("a metadata-only document must give a category")

    ml.documents.write(
        _documents(uri, other_uri, CHANGES[change], written_as, TEMPORAL_CONTENT % 2),
        database=db,
        temporal_collection=temporal_collection,
    )

    stored = ml.documents(database=db).read(uri, category="metadata").metadata
    system_collections = {temporal_collection, uri, "latest"}
    assert system_collections <= set(stored.collections)
    assert stored.metadata_values["temporalDocURI"] == uri
    assert _without_system_metadata(stored, system_collections) == _expected(
        CHANGES[change],
    )


def test_write_of_a_temporal_document_needs_its_temporal_collection(ml, database):
    db, temporal_collection = database
    uri, _ = _uris("temporal-without-collection")
    ml.documents.write(
        XMLDocument(TEMPORAL_CONTENT % 1, uri, STORED),
        database=db,
        temporal_collection=temporal_collection,
        metadata_reset_ok=True,
    )

    with pytest.raises(MarkLogicError, match="TEMPORAL-COLLECTIONTEMPORAL"):
        ml.documents.write(XMLDocument(TEMPORAL_CONTENT % 2, uri), database=db)

    stored = ml.documents(database=db).read(uri, category="content")
    assert b"<v>1</v>" in stored.content_bytes


def test_write_resets_a_document_the_user_cannot_read(ml, database):
    db, _ = database
    uri, _ = _uris("unreadable")
    writer = f"mlclient-write-test-{uuid4().hex}"
    with _user_with_update_only(ml, writer):
        ml.documents.write(
            XMLDocument(b"<v>1</v>", uri, _unreadable_by(writer)),
            database=db,
            metadata_reset_ok=True,
        )

        with MLClient(username=writer, password=writer) as as_writer:
            as_writer.documents.write(
                XMLDocument(b"<v>2</v>", uri, Metadata(properties={"p-new": "v"})),
                database=db,
            )

        stored = ml.documents(database=db).read(uri, category="metadata").metadata
        assert stored.collections == []
        assert stored.quality == 0
        assert stored.metadata_values == {}
        assert stored.properties == {"p-new": "v"}


def test_put_permission_parameter_changes_only_the_named_role(ml, database):
    db, _ = database
    uri, _ = _uris("perm-parameter")
    ml.documents.write(XMLDocument(b"<v>1</v>", uri, STORED), database=db)

    ml.rest.documents.put(
        uri,
        b"<v>2</v>",
        content_type="application/xml",
        database=db,
        permissions={"rest-reader": ["read", "update"]},
    ).raise_for_status()

    stored = ml.documents(database=db).read(uri, category="metadata").metadata
    assert sorted(stored.permissions, key=lambda p: p.role_name) == [
        Permission("rest-reader", {Permission.READ, Permission.UPDATE}),
        WRITER,
    ]


def test_concurrent_writes_of_one_document_both_succeed(database):
    db, _ = database
    uri, _ = _uris("deadlock")

    async def write_concurrently():
        async with AsyncMLClient() as first, AsyncMLClient() as second:
            await first.documents.write(
                XMLDocument(b"<v>1</v>", uri, STORED),
                database=db,
            )
            await asyncio.gather(
                *(
                    client.documents.write(
                        XMLDocument(b"<v/>", uri, Metadata(properties={"by": name})),
                        database=db,
                    )
                    for client, name in ((first, "first"), (second, "second"))
                ),
            )
            return await first.documents.read(uri, category="metadata", database=db)

    stored = asyncio.run(write_concurrently()).metadata
    assert stored.properties in ({"by": "first"}, {"by": "second"})
    assert stored.collections == ["c-stored"]
    assert stored.quality == 3


def test_document_metadata_wins_over_a_preceding_default(ml, database):
    db, _ = database
    uri_default, uri_own = _uris("default-metadata")

    ml.documents.write(
        [
            Metadata(collections=["c-default"], quality=5),
            XMLDocument(b"<v/>", uri_default),
            XMLDocument(b"<v/>", uri_own, Metadata(collections=["c-own"])),
        ],
        database=db,
        metadata_reset_ok=True,
    )

    stored = ml.documents(database=db).read(
        [uri_default, uri_own],
        category="metadata",
    )
    assert stored[uri_default].metadata.collections == ["c-default"]
    assert stored[uri_default].metadata.quality == 5
    assert stored[uri_own].metadata.collections == ["c-own"]
    assert stored[uri_own].metadata.quality == 0


def _documents(
    uri: str,
    other_uri: str,
    change: dict,
    written_as: str,
    content: bytes,
) -> list[XMLDocument | MetadataDocument]:
    if written_as == "metadata-only":
        return [MetadataDocument(uri, Metadata(**change))]
    document = XMLDocument(content, uri, Metadata(**change))
    if written_as == "alone":
        return [document]
    other = XMLDocument(content, other_uri, Metadata(permissions=[READER, WRITER]))
    return [document, other]


def _expected(change: dict) -> Metadata:
    expected = copy.copy(STORED)
    for name, value in change.items():
        setattr(expected, name, value)
    return expected


def _without_system_metadata(
    metadata: Metadata,
    system_collections: set[str],
) -> Metadata:
    user_metadata = copy.copy(metadata)
    user_metadata.collections = [
        name for name in metadata.collections if name not in system_collections
    ]
    user_metadata.metadata_values = {
        key: value
        for key, value in metadata.metadata_values.items()
        if key != "temporalDocURI"
    }
    return user_metadata


def _uris(name: str) -> tuple[str, str]:
    prefix = f"/mlclient-write-test/{uuid4().hex}/{name}"
    return f"{prefix}.xml", f"{prefix}-other.xml"


def _unreadable_by(user: str) -> Metadata:
    return Metadata(
        collections=["c-stored"],
        permissions=[
            Permission(user, {Permission.UPDATE}),
            Permission("rest-admin", {Permission.READ}),
        ],
        quality=3,
        metadata_values={"k-stored": "v"},
    )


@contextmanager
def _user_with_update_only(ml: MLClient, name: str) -> Iterator[None]:
    """Create a role and a user of the same name for the duration of a block."""
    ml.manage.roles.create(
        {
            "role-name": name,
            "role": ["rest-reader", "rest-writer"],
            "privilege": [
                {
                    "privilege-name": "xdmp:eval-in",
                    "action": "http://marklogic.com/xdmp/privileges/xdmp-eval-in",
                    "kind": "execute",
                },
            ],
        },
    ).raise_for_status()
    ml.manage.users.create(
        {"user-name": name, "password": name, "role": [name]},
    ).raise_for_status()
    try:
        yield
    finally:
        ml.manage.users.delete(name).raise_for_status()
        ml.manage.roles.delete(name).raise_for_status()


def _temporal_indexes() -> list[dict]:
    return [
        {
            "scalar-type": "dateTime",
            "namespace-uri": "",
            "localname": localname,
            "collation": "",
            "range-value-positions": False,
            "invalid-values": "reject",
        }
        for localname in TEMPORAL_INDEXES
    ]


def _create_temporal_collection(ml: MLClient, database: str, name: str) -> None:
    ml.eval.xquery(
        'import module namespace temporal = "http://marklogic.com/xdmp/temporal" '
        'at "/MarkLogic/temporal.xqy"; '
        f'temporal:axis-create("{name}-system", '
        'cts:element-reference(xs:QName("systemStart")), '
        'cts:element-reference(xs:QName("systemEnd"))), '
        f'temporal:axis-create("{name}-valid", '
        'cts:element-reference(xs:QName("validStart")), '
        'cts:element-reference(xs:QName("validEnd")))',
        database=database,
    )
    ml.eval.xquery(
        'import module namespace temporal = "http://marklogic.com/xdmp/temporal" '
        'at "/MarkLogic/temporal.xqy"; '
        f'temporal:collection-create("{name}", "{name}-system", "{name}-valid")',
        database=database,
    )


def _remove_temporal_collection(ml: MLClient, name: str) -> None:
    ml.eval.xquery(
        'import module namespace temporal = "http://marklogic.com/xdmp/temporal" '
        'at "/MarkLogic/temporal.xqy"; '
        f'temporal:collection-remove("{name}")',
        database="Documents",
    )
    ml.eval.xquery(
        'import module namespace temporal = "http://marklogic.com/xdmp/temporal" '
        'at "/MarkLogic/temporal.xqy"; '
        f'temporal:axis-remove("{name}-system"), '
        f'temporal:axis-remove("{name}-valid")',
        database="Documents",
    )
