from __future__ import annotations

import pytest

from mlclient import MLClient
from mlclient.exceptions import PartialPatchError, WrongParametersError
from mlclient.models import Permission, XMLDocument
from tests.integration.mlclient.services.conftest import (
    READER,
    STORED,
    TEMPORAL_CONTENT,
    WRITER,
    expected_metadata,
    unique_uris,
    without_system_metadata,
)

READ_UPDATE = {Permission.READ, Permission.UPDATE}
CHANGES = {
    "collections": (
        {"collections": ["c-new"]},
        {"collections": ["c-new"]},
    ),
    "add_collections": (
        {"add_collections": "c-new"},
        {"collections": ["c-stored", "c-new"]},
    ),
    "delete_collections": (
        {"delete_collections": "c-stored"},
        {"collections": []},
    ),
    "permissions": (
        {"permissions": [Permission("rest-reader", READ_UPDATE)]},
        {"permissions": [Permission("rest-reader", READ_UPDATE)]},
    ),
    "add_permissions": (
        {"add_permissions": {"rest-reader": "update"}},
        {"permissions": [Permission("rest-reader", READ_UPDATE), WRITER]},
    ),
    "put_permissions-weakening": (
        {"put_permissions": {"rest-writer": ["read"]}},
        {"permissions": [READER, Permission("rest-writer", {Permission.READ})]},
    ),
    "delete_permissions": (
        {"delete_permissions": "rest-writer"},
        {"permissions": [READER]},
    ),
    "properties": (
        {"properties": {"p-new": "v"}},
        {"properties": {"p-new": "v"}},
    ),
    "put_properties": (
        {"put_properties": {"p-new": "v"}},
        {"properties": {"p-stored": "v", "p-new": "v"}},
    ),
    "delete_properties": (
        {"delete_properties": "p-stored"},
        {"properties": {}},
    ),
    "quality": ({"quality": 7}, {"quality": 7}),
    "metadata_values": (
        {"metadata_values": {"k-new": "v"}},
        {"metadata_values": {"k-new": "v"}},
    ),
    "put_metadata_values": (
        {"put_metadata_values": {"k-new": "v"}},
        {"metadata_values": {"k-stored": "v", "k-new": "v"}},
    ),
    "delete_metadata_values": (
        {"delete_metadata_values": "k-stored"},
        {"metadata_values": {}},
    ),
    "emptying-normalized-properties": (
        {"properties": {"removed": None}, "quality": 7},
        {"properties": {}, "quality": 7},
    ),
    "emptying-split": (
        {"delete_collections": "c-stored", "quality": 7},
        {"collections": [], "quality": 7},
    ),
}
TEMPORAL_CHANGES = {
    name: CHANGES[name]
    for name in ("delete_collections", "collections", "quality", "put_properties")
}


@pytest.fixture(scope="module")
def ml():
    with MLClient() as client:
        yield client


@pytest.mark.parametrize("change", CHANGES)
def test_patch_metadata_changes_only_what_it_names(ml, documents_database, change):
    db, _ = documents_database
    uri, _ = unique_uris(f"patch-{change}")
    ml.documents.write(XMLDocument(b"<v/>", uri, STORED), database=db)
    keywords, expected = CHANGES[change]

    ml.documents.patch_metadata(uri, database=db, **keywords)

    stored = ml.documents(database=db).read(uri, category="metadata").metadata
    assert stored == expected_metadata(expected)


@pytest.mark.parametrize("change", TEMPORAL_CHANGES)
def test_patch_metadata_changes_a_temporal_document(ml, documents_database, change):
    db, temporal_collection = documents_database
    uri, _ = unique_uris(f"temporal-patch-{change}")
    ml.documents.write(
        XMLDocument(TEMPORAL_CONTENT % 1, uri, STORED),
        database=db,
        temporal_collection=temporal_collection,
    )
    keywords, expected = TEMPORAL_CHANGES[change]

    ml.documents.patch_metadata(
        uri,
        database=db,
        temporal_collection=temporal_collection,
        **keywords,
    )

    stored = ml.documents(database=db).read(uri, category="metadata").metadata
    system_collections = {temporal_collection, uri, "latest"}
    assert system_collections <= set(stored.collections)
    assert without_system_metadata(stored, system_collections) == expected_metadata(
        expected,
    )


def test_patch_metadata_rejects_emptying_temporal_collections(ml, documents_database):
    db, temporal_collection = documents_database

    with pytest.raises(WrongParametersError, match=r"collections=\[\] cannot be"):
        ml.documents.patch_metadata(
            "/any.xml",
            collections=[],
            database=db,
            temporal_collection=temporal_collection,
        )


def test_patch_metadata_of_a_temporal_document_needs_its_collection(
    ml,
    documents_database,
):
    db, temporal_collection = documents_database
    uri, _ = unique_uris("temporal-patch-without-collection")
    ml.documents.write(
        XMLDocument(TEMPORAL_CONTENT % 1, uri, STORED),
        database=db,
        temporal_collection=temporal_collection,
    )

    with pytest.raises(PartialPatchError) as err:
        ml.documents.patch_metadata(uri, quality=7, database=db)

    assert list(err.value.failed) == [uri]
    stored = ml.documents(database=db).read(uri, category="metadata").metadata
    assert stored.quality == STORED.quality
