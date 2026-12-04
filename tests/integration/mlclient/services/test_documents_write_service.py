from __future__ import annotations

import asyncio
import time
from collections.abc import Iterator
from contextlib import contextmanager
from uuid import uuid4

import pytest
from lxml import etree

from mlclient import AsyncMLClient, MLClient
from mlclient.exceptions import MarkLogicError
from mlclient.models import (
    BinaryDocument,
    JSONDocument,
    Metadata,
    MetadataDocument,
    Permission,
    TextDocument,
    XMLDocument,
)
from tests.integration.mlclient.services.conftest import (
    READER,
    STORED,
    TEMPORAL_CONTENT,
    WRITER,
    expected_metadata,
    unique_uris,
    without_system_metadata,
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
_EVAL_IN_PRIVILEGE = {
    "privilege-name": "xdmp:eval-in",
    "action": "http://marklogic.com/xdmp/privileges/xdmp-eval-in",
    "kind": "execute",
}


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("metadata_reset_ok", [False, True])
@pytest.mark.parametrize(
    "document",
    [
        XMLDocument(b"<root/>", "/no-extension"),
        JSONDocument({"answer": 42}, "/no-extension"),
        BinaryDocument(b"<root/>", "/no-extension"),
        TextDocument("hello", "/no-extension"),
    ],
)
def test_write_preserves_the_document_type_without_a_uri_extension(
    ml,
    documents_database,
    asynchronous,
    document,
    metadata_reset_ok,
):
    db, _ = documents_database
    document = document.copy(
        uri=f"/typed/{uuid4().hex}{document.uri}",
        metadata=Metadata(collections=["c-new"]),
    )
    if asynchronous:

        async def write():
            async with AsyncMLClient() as client:
                await client.documents.write(
                    document,
                    database=db,
                    metadata_reset_ok=metadata_reset_ok,
                )

        asyncio.run(write())
    else:
        ml.documents.write(document, database=db, metadata_reset_ok=metadata_reset_ok)

    stored = ml.documents.read(document.uri, database=db)
    assert stored.doc_type == document.doc_type
    if isinstance(document, XMLDocument):
        assert stored.content.getroot().tag == document.content.getroot().tag
    else:
        assert stored.content == document.content


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("body", [b"", b"   "])
@pytest.mark.parametrize(
    "document_class",
    [TextDocument, BinaryDocument],
)
def test_write_and_read_preserve_empty_or_whitespace_content(
    ml,
    documents_database,
    asynchronous,
    body,
    document_class,
):
    db, _ = documents_database
    suffix = ".txt" if document_class is TextDocument else ".bin"
    document = document_class(body, f"/empty/{uuid4().hex}{suffix}")
    if asynchronous:

        async def write():
            async with AsyncMLClient() as client:
                await client.documents.write(document, database=db)
                stored = await client.documents.read(document.uri, database=db)
                assert stored.doc_type == document.doc_type
                assert stored.content == document.content

        asyncio.run(write())
    else:
        ml.documents.write(document, database=db)
        stored = ml.documents.read(document.uri, database=db)
        assert stored.doc_type == document.doc_type
        assert stored.content == document.content


@pytest.fixture(scope="module")
def ml():
    with MLClient() as client:
        yield client


@pytest.mark.parametrize("change", CHANGES)
@pytest.mark.parametrize("written_as", WRITTEN_AS)
def test_write_keeps_what_a_document_does_not_give(
    ml,
    documents_database,
    change,
    written_as,
):
    db, _ = documents_database
    uri, other_uri = unique_uris(f"{change}-{written_as}")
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
    assert stored.metadata == expected_metadata(CHANGES[change])
    expected_content = b"<v>1</v>" if written_as == "metadata-only" else b"<v>2</v>"
    assert expected_content in stored.content_bytes


@pytest.mark.parametrize("change", CHANGES)
@pytest.mark.parametrize("written_as", WRITTEN_AS)
def test_write_keeps_what_a_temporal_document_does_not_give(
    ml,
    documents_database,
    change,
    written_as,
):
    db, temporal_collection = documents_database
    uri, other_uri = unique_uris(f"temporal-{change}-{written_as}")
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
    assert without_system_metadata(stored, system_collections) == expected_metadata(
        CHANGES[change],
    )


def test_write_of_a_temporal_document_needs_its_temporal_collection(
    ml,
    documents_database,
):
    db, temporal_collection = documents_database
    uri, _ = unique_uris("temporal-without-collection")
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


def test_write_in_an_expired_transaction_writes_nothing(ml, documents_database):
    db, _ = documents_database
    uri, _ = unique_uris("expired-transaction")
    transaction = ml.transaction(database=db, time_limit=1)
    time.sleep(2)

    with pytest.raises(MarkLogicError, match="XDMP-NOTXN"):
        ml.documents.write(
            XMLDocument(b"<v/>", uri, STORED),
            database=db,
            txid=transaction.id,
        )

    assert not ml.documents.exists(uri, database=db)


def test_write_resets_a_document_the_user_cannot_read(ml, documents_database):
    db, _ = documents_database
    uri, _ = unique_uris("unreadable")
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


EMPTYING_COLLECTIONS = {
    "write": lambda docs, uri: docs.write(
        XMLDocument(b"<v>2</v>", uri, Metadata(collections=[])),
    ),
    "write-metadata-only": lambda docs, uri: docs.write(
        MetadataDocument(uri, Metadata(collections=[])),
    ),
    "patch": lambda docs, uri: docs.patch_metadata(uri, collections=[]),
    "patch-by-name": lambda docs, uri: docs.patch_metadata(
        uri,
        delete_collections="c-stored",
    ),
}


@pytest.mark.parametrize("emptying", EMPTYING_COLLECTIONS)
def test_emptied_collections_get_the_user_defaults_on_every_path(
    ml,
    documents_database,
    emptying,
):
    db, _ = documents_database
    uri, _ = unique_uris(f"defaults-{emptying}")
    user = f"mlclient-write-test-{uuid4().hex}"
    with _user_with_default_collection(ml, user, "c-default"):
        ml.documents.write(XMLDocument(b"<v>1</v>", uri, STORED), database=db)

        with MLClient(username=user, password=user) as as_user:
            EMPTYING_COLLECTIONS[emptying](as_user.documents(database=db), uri)

        stored = ml.documents(database=db).read(uri, category="metadata").metadata
        assert stored.collections == ["c-default"]


def test_put_permission_parameter_changes_only_the_named_role(ml, documents_database):
    db, _ = documents_database
    uri, _ = unique_uris("perm-parameter")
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


def test_concurrent_writes_of_one_document_both_succeed(documents_database):
    db, _ = documents_database
    uri, _ = unique_uris("deadlock")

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


def test_document_metadata_wins_over_a_preceding_default(ml, documents_database):
    db, _ = documents_database
    uri_default, uri_own = unique_uris("default-metadata")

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


@pytest.mark.asyncio
async def test_lxml_document_roundtrip_and_copy(documents_database):
    db, _ = documents_database
    uri = f"/lxml/{uuid4().hex}.xml"
    root = etree.fromstring(
        b'<catalog xmlns="urn:catalog"><!--note--><?status ready?>'
        b"<name>Tea</name><stock>3</stock></catalog>",
    )
    async with AsyncMLClient() as client:
        try:
            await client.documents.write(XMLDocument(root, uri), database=db)
            document = await client.documents.read(uri, database=db)
            assert isinstance(document.content, etree._ElementTree)
            assert document.xpath("p:name/text()", p="urn:catalog") == ["Tea"]
            assert document.xpath("count(p:stock)", p="urn:catalog") == 1.0
            assert document.xpath("boolean(p:stock > 0)", p="urn:catalog") is True
            assert document.xpath("count(/p:catalog/comment())", p="urn:catalog") == 1.0
            assert (
                document.xpath(
                    "count(/p:catalog/processing-instruction())",
                    p="urn:catalog",
                )
                == 1.0
            )

            cloned = document.copy()
            cloned.xpath("p:stock", p="urn:catalog")[0].text = "4"
            await client.documents.write(cloned.invalidate(), database=db)

            stored = await client.documents.read(uri, database=db)
            assert stored.xpath("p:stock/text()", p="urn:catalog") == ["4"]
            assert document.xpath("p:stock/text()", p="urn:catalog") == ["3"]
        finally:
            await client.documents.delete(uri, database=db)


def test_lxml_metadata_xml_roundtrip(ml, documents_database):
    db, _ = documents_database
    uri = f"/lxml/{uuid4().hex}.xml"
    metadata = Metadata(
        collections=["lxml"],
        permissions=[READER, WRITER],
        properties={"text": "café", "count": 2, "nested": {"items": [True, None]}},
        quality=2,
        metadata_values={"tag": "żółć"},
    )
    try:
        response = ml.rest.documents.put(
            uri,
            "<root/>",
            content_type="application/xml",
            metadata=metadata.to_xml_string(indent=2),
            database=db,
        )
        response.raise_for_status()

        document = ml.documents.read(uri, category="metadata", database=db)

        assert document.metadata == metadata
    finally:
        ml.documents.delete(uri, database=db)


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
            "privilege": [_EVAL_IN_PRIVILEGE],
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


@contextmanager
def _user_with_default_collection(
    ml: MLClient,
    name: str,
    collection: str,
) -> Iterator[None]:
    """Create a role and a user of the same name with a default collection."""
    ml.manage.roles.create(
        {
            "role-name": name,
            "role": ["rest-reader", "rest-writer"],
            "privilege": [_EVAL_IN_PRIVILEGE],
            "collection": [collection],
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
