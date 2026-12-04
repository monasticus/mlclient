from __future__ import annotations

import os
import copy
from uuid import uuid4

import pytest

from mlclient import MLClient
from mlclient.http import HTTPConfig
from mlclient.models import JSONDocument, Metadata, Permission, XMLDocument
from tests.utils import resources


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


@pytest.fixture(scope="session")
def indexed_database():
    port = int(os.environ.get("MLCLIENT_CTS_PORT", "8000"))
    manage_port = int(os.environ.get("MLCLIENT_CTS_MANAGE_PORT", "8002"))
    name = f"mlclient-cts-test-{uuid4().hex}"
    with MLClient(port=port, manage_config=HTTPConfig.resolve(port=manage_port)) as ml:
        _create_database(ml, name)
        try:
            _create_forest(ml, name)
            _write_documents(ml, name)
            yield ml, name, port
        finally:
            ml.manage.databases.delete(name, forest_delete="data").raise_for_status()


def _create_database(ml: MLClient, name: str) -> None:
    spec = resources.get_test_resource_json(__file__, "database.json")
    ml.manage.databases.create({"database-name": name, **spec}).raise_for_status()


def _create_forest(ml: MLClient, name: str) -> None:
    host = ml.eval.xquery("xdmp:host-name(xdmp:host())")
    ml.manage.forests.create(
        {"forest-name": name, "host": host, "database": name},
    ).raise_for_status()


def _write_documents(ml: MLClient, database: str) -> None:
    metadata = Metadata(collections=["cts-test"])
    ml.documents.write(
        [
            XMLDocument(
                resources.read_test_resource_bytes(__file__, "documents/a.xml"),
                "/cts-test/a.xml",
                metadata,
            ),
            XMLDocument(
                resources.read_test_resource_bytes(__file__, "documents/b.xml"),
                "/cts-test/b.xml",
                metadata,
            ),
            JSONDocument(
                resources.get_test_resource_json(__file__, "documents/c.json"),
                "/cts-test/c.json",
                metadata,
            ),
        ],
        database=database,
    )
    ml.eval.xquery(
        'import module namespace entity="http://marklogic.com/entity" '
        'at "/MarkLogic/entity.xqy"; '
        'entity:dictionary-insert("/cts-test/dictionary", '
        'cts:entity-dictionary(cts:entity("alpha", "alpha", "alpha", "label")))',
        database=database,
    )
    ml.eval.xquery(
        'import module namespace sem="http://marklogic.com/semantics" '
        'at "/MarkLogic/semantics.xqy"; '
        "sem:rdf-insert(sem:triple("
        'sem:iri("https://monasticus.com/mlclient/examples/cts-test/item"), '
        'sem:iri("https://monasticus.com/mlclient/examples/cts-test/label"), '
        '"alpha"))',
        database=database,
    )


@pytest.fixture(scope="session")
def documents_database():
    """Return a database of its own with a temporal collection."""
    name = f"mlclient-documents-test-{uuid4().hex}"
    temporal_collection = f"{name}-temporal"
    with MLClient() as ml:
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


def expected_metadata(change: dict) -> Metadata:
    expected = copy.copy(STORED)
    for name, value in change.items():
        setattr(expected, name, value)
    return expected


def without_system_metadata(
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


def unique_uris(name: str) -> tuple[str, str]:
    prefix = f"/mlclient-documents-test/{uuid4().hex}/{name}"
    return f"{prefix}.xml", f"{prefix}-other.xml"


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
