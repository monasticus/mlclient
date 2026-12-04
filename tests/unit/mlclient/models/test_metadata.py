from __future__ import annotations

import copy

import pytest
from deepdiff import DeepDiff

from mlclient.models import Metadata, Permission


def __assert_permissions_are_equal(
    these_permissions: list[Permission],
    those_permissions: list[Permission],
):
    assert len(these_permissions) == len(those_permissions)
    for this_permission in these_permissions:
        this_role = this_permission.role_name
        that_permission = next(
            (
                permission
                for permission in those_permissions
                if permission.role_name == this_role
            ),
            None,
        )
        assert that_permission is not None

        this_capabilities = this_permission.capabilities
        that_capabilities = that_permission.capabilities
        assert this_capabilities.difference(that_capabilities) == set()


@pytest.fixture
def metadata():
    collections = ["collection-1", "collection-2"]
    permissions = [
        Permission("role-1", {Permission.READ}),
        Permission("role-2", {Permission.READ, Permission.UPDATE}),
    ]
    properties = {"prop-name-1": "prop-value-1", "prop-name-2": "prop-value-2"}
    quality = 1
    metadata_values = {"meta-name-1": "meta-1", "meta-name-2": "meta-2"}

    return Metadata(
        collections=collections,
        permissions=permissions,
        properties=properties,
        quality=quality,
        metadata_values=metadata_values,
    )


def test_equal():
    collections = ["collection-1", "collection-2"]
    permissions = [Permission("role-1", {Permission.READ})]
    properties = {"prop-name-1": "prop-value-1", "prop-name-2": "prop-value-2"}
    metadata_values = {"meta-name-1": "meta-1", "meta-name-2": "meta-2"}
    metadata_1 = Metadata(
        collections=collections,
        permissions=permissions,
        properties=properties,
        quality=1,
        metadata_values=metadata_values,
    )
    metadata_2 = Metadata(
        collections=collections,
        permissions=permissions,
        properties=properties,
        quality=1,
        metadata_values=metadata_values,
    )
    assert metadata_1 == metadata_2


def test_not_equal_when_collections_differ():
    collections_1 = ["collection-1", "collection-2"]
    collections_2 = ["collection-1", "collection-3"]
    permissions = [Permission("role-1", {Permission.READ})]
    properties = {"prop-name-1": "prop-value-1", "prop-name-2": "prop-value-2"}
    metadata_values = {"meta-name-1": "meta-1", "meta-name-2": "meta-2"}
    metadata_1 = Metadata(
        collections=collections_1,
        permissions=permissions,
        properties=properties,
        quality=1,
        metadata_values=metadata_values,
    )
    metadata_2 = Metadata(
        collections=collections_2,
        permissions=permissions,
        properties=properties,
        quality=1,
        metadata_values=metadata_values,
    )
    assert metadata_1 != metadata_2


def test_not_equal_when_permissions_differ():
    collections = ["collection-1", "collection-2"]
    permissions_1 = [Permission("role-1", {Permission.READ})]
    permissions_2 = [Permission("role-1", {Permission.UPDATE})]
    properties = {"prop-name-1": "prop-value-1", "prop-name-2": "prop-value-2"}
    metadata_values = {"meta-name-1": "meta-1", "meta-name-2": "meta-2"}
    metadata_1 = Metadata(
        collections=collections,
        permissions=permissions_1,
        properties=properties,
        quality=1,
        metadata_values=metadata_values,
    )
    metadata_2 = Metadata(
        collections=collections,
        permissions=permissions_2,
        properties=properties,
        quality=1,
        metadata_values=metadata_values,
    )
    assert metadata_1 != metadata_2


def test_not_equal_when_properties_differ():
    collections = ["collection-1", "collection-2"]
    permissions = [Permission("role-1", {Permission.READ})]
    properties_1 = {"prop-name-1": "prop-value-1", "prop-name-2": "prop-value-2"}
    properties_2 = {"prop-name-1": "prop-value-1", "prop-name-2": "prop-value-3"}
    metadata_values = {"meta-name-1": "meta-1", "meta-name-2": "meta-2"}
    metadata_1 = Metadata(
        collections=collections,
        permissions=permissions,
        properties=properties_1,
        quality=1,
        metadata_values=metadata_values,
    )
    metadata_2 = Metadata(
        collections=collections,
        permissions=permissions,
        properties=properties_2,
        quality=1,
        metadata_values=metadata_values,
    )
    assert metadata_1 != metadata_2


def test_not_equal_when_qualities_differ():
    collections = ["collection-1", "collection-2"]
    permissions = [Permission("role-1", {Permission.READ})]
    properties = {"prop-name-1": "prop-value-1", "prop-name-2": "prop-value-2"}
    metadata_values = {"meta-name-1": "meta-1", "meta-name-2": "meta-2"}
    metadata_1 = Metadata(
        collections=collections,
        permissions=permissions,
        properties=properties,
        quality=1,
        metadata_values=metadata_values,
    )
    metadata_2 = Metadata(
        collections=collections,
        permissions=permissions,
        properties=properties,
        quality=2,
        metadata_values=metadata_values,
    )
    assert metadata_1 != metadata_2


def test_not_equal_when_metadata_values_differ():
    collections = ["collection-1", "collection-2"]
    permissions = [Permission("role-1", {Permission.READ})]
    properties = {"prop-name-1": "prop-value-1", "prop-name-2": "prop-value-2"}
    metadata_values_1 = {"meta-name-1": "meta-1", "meta-name-2": "meta-2"}
    metadata_values_2 = {"meta-name-1": "meta-1", "meta-name-2": "meta-3"}
    metadata_1 = Metadata(
        collections=collections,
        permissions=permissions,
        properties=properties,
        quality=1,
        metadata_values=metadata_values_1,
    )
    metadata_2 = Metadata(
        collections=collections,
        permissions=permissions,
        properties=properties,
        quality=1,
        metadata_values=metadata_values_2,
    )
    assert metadata_1 != metadata_2


def test_not_equal_when_other_is_not_metadata():
    metadata = Metadata(collections=["collection-1"])
    assert metadata != "not a metadata"
    assert metadata != 42


def test_copy(metadata):
    cp = copy.copy(metadata)
    assert cp is not metadata
    assert cp == metadata


def test_get_collections_when_exists():
    collections = ["collection-2", "collection-1", "collection-3"]
    metadata = Metadata(collections=collections)
    assert metadata.collections == collections


def test_get_permissions_when_exists():
    permission_1 = Permission("role-1", {Permission.READ})
    permission_2 = Permission("role-2", {Permission.READ, Permission.UPDATE})
    metadata = Metadata(permissions=[permission_1, permission_2])
    __assert_permissions_are_equal(metadata.permissions, [permission_1, permission_2])


def test_get_properties_when_exists():
    properties = {"prop-name-1": "prop-value-1", "prop-name-2": "prop-value-2"}
    metadata = Metadata(properties=properties)
    assert metadata.properties == properties


def test_get_quality_when_exists():
    quality = 1
    metadata = Metadata(quality=quality)
    assert metadata.quality == quality


def test_get_metadata_values_when_exists():
    metadata_values = {"meta-name-1": "meta-1", "meta-name-2": "meta-2"}
    metadata = Metadata(metadata_values=metadata_values)
    assert metadata.metadata_values == metadata_values


def test_set_quality():
    metadata = Metadata()
    metadata.quality = 1
    assert metadata.quality == 1

    metadata.quality = 2
    assert metadata.quality == 2


@pytest.mark.parametrize(("value", "type_name"), [("1", "str"), (True, "bool")])
def test_set_quality_when_not_int(value, type_name):
    metadata = Metadata(quality=1)
    with pytest.raises(TypeError, match="Quality must be an int") as err:
        metadata.quality = value
    assert str(err.value) == f"Quality must be an int, not {type_name}"
    assert metadata.quality == 1


@pytest.mark.parametrize(
    "category",
    ["collections", "permissions", "properties", "quality", "metadata_values"],
)
def test_category_not_given_reads_none(category):
    assert getattr(Metadata(), category) is None


@pytest.mark.parametrize(
    ("category", "value"),
    [
        ("collections", ["c-1"]),
        ("permissions", [Permission("role-1", {Permission.READ})]),
        ("properties", {"p-1": 1}),
        ("quality", 3),
        ("metadata_values", {"m-1": "v"}),
    ],
)
def test_assignment_replaces_and_none_unsets(category, value):
    metadata = Metadata()
    setattr(metadata, category, value)
    assert metadata.given == {category}
    assert getattr(metadata, category) == value

    setattr(metadata, category, None)
    assert metadata.given == set()
    assert getattr(metadata, category) is None


def test_assign_collections_replaces_them():
    metadata = Metadata(collections=["c-1", "c-2"])
    metadata.collections = ["c-3", "c-3", "c-1"]
    assert metadata.collections == ["c-3", "c-1"]


def test_assign_single_collection_as_str():
    metadata = Metadata()
    metadata.collections = "c-1"
    assert metadata.collections == ["c-1"]


def test_getters_return_independent_values():
    metadata = Metadata(collections=["c-1"], properties={"p-1": {"nested": [1]}})
    metadata.collections.append("c-2")
    metadata.properties["p-1"]["nested"].append(2)
    assert metadata.collections == ["c-1"]
    assert metadata.properties == {"p-1": {"nested": [1]}}


def test_not_equal_when_given_differs():
    assert Metadata(collections=[]) != Metadata()
    assert Metadata(quality=0) != Metadata()


def test_equal_ignores_collection_order():
    assert Metadata(collections=["c-1", "c-2"]) == Metadata(collections=["c-2", "c-1"])


def test_metadata_is_not_hashable():
    with pytest.raises(TypeError, match="cannot be hashed") as err:
        hash(Metadata())
    assert str(err.value) == (
        "Metadata is mutable and cannot be hashed (used in a set, as a dict key "
        "or as a cached argument); compare with ==, or use to_json_string() "
        "as a key"
    )


def test_copy_keeps_given_and_is_independent():
    metadata = Metadata(collections=["c-1"], properties={"p-1": {"nested": [1]}})
    duplicate = copy.copy(metadata)
    duplicate.put_properties({"p-2": 2})
    assert duplicate.given == {"collections", "properties"}
    assert metadata.properties == {"p-1": {"nested": [1]}}
    assert copy.copy(Metadata(quality=0)).given == {"quality"}


def test_permissions_from_server_json_keep_node_update():
    raw = '{"permissions":[{"role-name":"rest-reader","capabilities":["node-update"]}]}'
    metadata = Metadata(raw=raw)
    assert metadata.permissions[0].capabilities == {"node-update"}


def test_duplicated_collections():
    collections = ["collection-1", "collection-1"]
    metadata = Metadata(collections=collections)
    assert metadata.collections == ["collection-1"]


def test_duplicated_collections_keep_first_seen_order():
    collections = ["c-3", "c-1", "c-3", "c-2", "c-1"]
    metadata = Metadata(collections=collections)
    assert metadata.collections == ["c-3", "c-1", "c-2"]


def test_collections_from_raw_json_keep_order():
    metadata = Metadata(raw='{"collections": ["c-3", "c-1", "c-2", "c-1"]}')
    assert metadata.collections == ["c-3", "c-1", "c-2"]


def test_collections_from_raw_xml_keep_order():
    raw = (
        '<rapi:metadata xmlns:rapi="http://marklogic.com/rest-api">'
        "<rapi:collections>"
        "<rapi:collection>c-3</rapi:collection>"
        "<rapi:collection>c-1</rapi:collection>"
        "<rapi:collection>c-2</rapi:collection>"
        "</rapi:collections>"
        "</rapi:metadata>"
    )
    assert Metadata(raw=raw).collections == ["c-3", "c-1", "c-2"]


def test_duplicated_permissions():
    permission_1 = Permission("role-1", {Permission.READ})
    permission_2 = Permission("role-1", {Permission.READ})
    permission_3 = Permission("role-1", {Permission.READ, Permission.UPDATE})
    permission_4 = Permission("role-2", {Permission.READ, Permission.UPDATE})
    permissions = [permission_1, permission_2, permission_3, permission_4]
    metadata = Metadata(permissions=permissions)
    __assert_permissions_are_equal(metadata.permissions, [permission_1, permission_4])


def test_properties_with_none_values():
    properties = {
        "prop-name-1": "prop-value-1",
        "prop-name-2": None,
        "prop-name-3": "prop-value-1",
        "prop-name-4": None,
    }
    metadata = Metadata(properties=properties)
    assert metadata.properties == {
        "prop-name-1": "prop-value-1",
        "prop-name-3": "prop-value-1",
    }


def test_properties_keep_json_types():
    properties = {
        "prop-name-1": [1, 2, 3],
        "prop-name-2": {"nested-key": 0.5},
        "prop-name-3": 0,
        "prop-name-4": True,
    }
    metadata = Metadata(properties=properties)
    assert metadata.properties == properties
    assert metadata.to_json()["properties"] == properties


def test_properties_with_non_json_value():
    properties = {
        "prop-name-1": "prop-value-1",
        "prop-name-2": Permission("custom-role", {Permission.READ}),
    }
    with pytest.raises(TypeError) as err:
        Metadata(properties=properties)
    expected = "Property 'prop-name-2' must be a JSON value, not Permission"
    assert str(err.value) == expected


def test_properties_from_raw_keep_json_types():
    raw = '{"properties": {"prop-name-1": 1, "prop-name-2": {"nested-key": 0.5}}}'
    metadata = Metadata(raw=raw)
    assert metadata.properties == {
        "prop-name-1": 1,
        "prop-name-2": {"nested-key": 0.5},
    }


def test_properties_to_xml_with_json_basic_types():
    properties = {
        "prop-name-1": 1,
        "prop-name-2": True,
        "prop-name-3": {"nested-key": 0.5},
        "prop-name-4": [1, "a", None],
        "prop-name-5": "text",
    }
    metadata_xml = Metadata(properties=properties).to_xml_string()
    basic = 'xmlns="http://marklogic.com/xdmp/json/basic"'
    assert f'<prop-name-1 {basic} type="number">1</prop-name-1>' in metadata_xml
    assert f'<prop-name-2 {basic} type="boolean">true</prop-name-2>' in metadata_xml
    assert (
        f'<prop-name-3 {basic} type="object">'
        '<nested-key type="number">0.5</nested-key>'
        "</prop-name-3>"
    ) in metadata_xml
    assert (
        f'<prop-name-4 {basic} type="array">'
        '<item type="number">1</item>'
        '<item type="string">a</item>'
        '<item type="null"/>'
        "</prop-name-4>"
    ) in metadata_xml
    assert f'<prop-name-5 {basic} type="string">text</prop-name-5>' in metadata_xml


def test_properties_to_xml_with_strings_only():
    properties = {"prop-name-1": "1", "prop-name-2": "text"}
    metadata_xml = Metadata(properties=properties).to_xml_string()
    assert "<prop-name-1>1</prop-name-1><prop-name-2>text</prop-name-2>" in metadata_xml


def test_properties_from_server_xml_with_json_basic_types():
    raw = (
        '<rapi:metadata uri="/doc.json" xmlns:rapi="http://marklogic.com/rest-api">'
        '<prop:properties xmlns:prop="http://marklogic.com/xdmp/property">'
        '<q type="number" xmlns="http://marklogic.com/xdmp/json/basic">1</q>'
        '<b type="boolean" xmlns="http://marklogic.com/xdmp/json/basic">true</b>'
        '<n type="object" xmlns="http://marklogic.com/xdmp/json/basic">'
        '<x type="number">2</x></n>'
        '<l type="array" xmlns="http://marklogic.com/xdmp/json/basic">'
        '<item type="number">1</item><item type="number">2</item></l>'
        "</prop:properties>"
        "</rapi:metadata>"
    )
    metadata = Metadata(raw=raw)
    assert metadata.properties == {"q": 1, "b": True, "n": {"x": 2}, "l": [1, 2]}


def test_properties_from_xml_with_xsi_types():
    raw = (
        '<rapi:metadata xmlns:rapi="http://marklogic.com/rest-api" '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
        'xmlns:xs="http://www.w3.org/2001/XMLSchema">'
        '<prop:properties xmlns:prop="http://marklogic.com/xdmp/property">'
        '<i xsi:type="xs:int">1</i>'
        '<b xsi:type="xs:boolean">false</b>'
        '<d xsi:type="xs:double">0.5</d>'
        '<s xsi:type="xs:string">text</s>'
        '<t xsi:type="xs:dateTime">2026-12-03T10:00:00Z</t>'
        "</prop:properties>"
        "</rapi:metadata>"
    )
    metadata = Metadata(raw=raw)
    assert metadata.properties == {
        "i": 1,
        "b": False,
        "d": 0.5,
        "s": "text",
        "t": "2026-12-03T10:00:00Z",
    }


def test_properties_from_xml_without_types():
    raw = (
        '<rapi:metadata xmlns:rapi="http://marklogic.com/rest-api">'
        '<prop:properties xmlns:prop="http://marklogic.com/xdmp/property">'
        "<plain>1</plain>"
        '<my:color xmlns:my="urn:example">red</my:color>'
        "<nested><a>1</a><b/></nested>"
        "</prop:properties>"
        "</rapi:metadata>"
    )
    metadata = Metadata(raw=raw)
    assert metadata.properties == {
        "plain": "1",
        "urn:example:color": "red",
        "nested": (
            '<a xmlns:prop="http://marklogic.com/xdmp/property" xmlns:rap'
            'i="http://marklogic.com/rest-api">1</a><b xmlns:prop="http:/'
            '/marklogic.com/xdmp/property" xmlns:rapi="http://marklogic.c'
            'om/rest-api"/>'
        ),
    }


def test_properties_round_trip_through_xml():
    properties = {
        "prop-name-1": 1,
        "prop-name-2": 0.5,
        "prop-name-3": False,
        "prop-name-4": {"nested-key": [1, "a", None, {"deep": True}]},
        "prop-name-5": [],
        "prop-name-6": {},
        "prop-name-7": "text",
    }
    metadata_xml = Metadata(properties=properties).to_xml_string()
    assert Metadata(raw=metadata_xml).properties == properties


def test_metadata_values_with_none_values():
    metadata_values = {
        "meta-name-1": "meta-1",
        "meta-name-2": None,
        "meta-name-3": "meta-3",
        "meta-name-4": None,
    }
    metadata = Metadata(metadata_values=metadata_values)
    assert metadata.metadata_values == {
        "meta-name-1": "meta-1",
        "meta-name-3": "meta-3",
    }


def test_metadata_values_stringified_like_the_server():
    metadata_values = {
        "meta-name-1": 1,
        "meta-name-2": 0.5,
        "meta-name-3": True,
        "meta-name-4": False,
        "meta-name-5": 0,
        "meta-name-6": "",
    }
    metadata = Metadata(metadata_values=metadata_values)
    assert metadata.metadata_values == {
        "meta-name-1": "1",
        "meta-name-2": "0.5",
        "meta-name-3": "true",
        "meta-name-4": "false",
        "meta-name-5": "0",
        "meta-name-6": "",
    }


@pytest.mark.parametrize(
    ("value", "type_name"),
    [([1, 2], "list"), ({"nested-key": 0.5}, "dict"), (b"bytes", "bytes")],
)
def test_metadata_values_with_non_scalar_value(value, type_name):
    with pytest.raises(TypeError) as err:
        Metadata(metadata_values={"meta-name-1": "meta-1", "meta-name-2": value})
    expected = (
        f"Metadata value 'meta-name-2' must be a str, int, float or bool, "
        f"not {type_name}"
    )
    assert str(err.value) == expected


def test_to_json(metadata):
    actual_metadata_json = metadata.to_json()
    expected_metadata_json = {
        "collections": ["collection-2", "collection-1"],
        "permissions": [
            {"role-name": "role-1", "capabilities": ["read"]},
            {"role-name": "role-2", "capabilities": ["update", "read"]},
        ],
        "properties": {"prop-name-1": "prop-value-1", "prop-name-2": "prop-value-2"},
        "quality": 1,
        "metadataValues": {
            "meta-name-1": "meta-1",
            "meta-name-2": "meta-2",
        },
    }

    diff = DeepDiff(actual_metadata_json, expected_metadata_json, ignore_order=True)
    assert not diff


def test_to_json_string(metadata):
    metadata_json_string = metadata.to_json_string()

    expected_alternative_lines = [
        [
            '"collections": ["collection-1", "collection-2"]',
            '"collections": ["collection-2", "collection-1"]',
        ],
        [
            '"permissions": ['
            '{"role-name": "role-2", "capabilities": ["read", "update"]}, '
            '{"role-name": "role-1", "capabilities": ["read"]}]',
            '"permissions": ['
            '{"role-name": "role-1", "capabilities": ["read"]}, '
            '{"role-name": "role-2", "capabilities": ["read", "update"]}]',
            '"permissions": ['
            '{"role-name": "role-2", "capabilities": ["update", "read"]}, '
            '{"role-name": "role-1", "capabilities": ["read"]}]',
            '"permissions": ['
            '{"role-name": "role-1", "capabilities": ["read"]}, '
            '{"role-name": "role-2", "capabilities": ["update", "read"]}]',
        ],
        [
            '"properties": '
            '{"prop-name-1": "prop-value-1", "prop-name-2": "prop-value-2"}',
            '"properties": '
            '{"prop-name-2": "prop-value-2", "prop-name-1": "prop-value-1"}',
        ],
        [
            '"quality": 1',
        ],
        [
            '"metadataValues": {"meta-name-1": "meta-1", "meta-name-2": "meta-2"}',
            '"metadataValues": {"meta-name-2": "meta-2", "meta-name-1": "meta-1"}',
        ],
    ]
    assert isinstance(metadata_json_string, str)
    assert "\n" not in metadata_json_string
    assert metadata_json_string.startswith("{")
    _assert_expected_alternative_lines_in_string(
        metadata_json_string,
        expected_alternative_lines,
    )
    assert metadata_json_string.endswith("}")


def test_to_json_string_with_indent(metadata):
    metadata_json_string = metadata.to_json_string(indent=4)
    expected_alternative_lines = [
        [
            '    "collections": [\n'
            '        "collection-1",\n'
            '        "collection-2"\n'
            "    ]",
            '    "collections": [\n'
            '        "collection-2",\n'
            '        "collection-1"\n'
            "    ]",
        ],
        [
            '    "permissions": [\n'
            "        {\n"
            '            "role-name": "role-2",\n'
            '            "capabilities": [\n'
            '                "read",\n'
            '                "update"\n'
            "            ]\n"
            "        },\n"
            "        {\n"
            '            "role-name": "role-1",\n'
            '            "capabilities": [\n'
            '                "read"\n'
            "            ]\n"
            "        }\n"
            "    ]",
            '    "permissions": [\n'
            "        {\n"
            '            "role-name": "role-1",\n'
            '            "capabilities": [\n'
            '                "read"\n'
            "            ]\n"
            "        },\n"
            "        {\n"
            '            "role-name": "role-2",\n'
            '            "capabilities": [\n'
            '                "read",\n'
            '                "update"\n'
            "            ]\n"
            "        }\n"
            "    ]",
            '    "permissions": [\n'
            "        {\n"
            '            "role-name": "role-2",\n'
            '            "capabilities": [\n'
            '                "update",\n'
            '                "read"\n'
            "            ]\n"
            "        },\n"
            "        {\n"
            '            "role-name": "role-1",\n'
            '            "capabilities": [\n'
            '                "read"\n'
            "            ]\n"
            "        }\n"
            "    ]",
            '    "permissions": [\n'
            "        {\n"
            '            "role-name": "role-1",\n'
            '            "capabilities": [\n'
            '                "read"\n'
            "            ]\n"
            "        },\n"
            "        {\n"
            '            "role-name": "role-2",\n'
            '            "capabilities": [\n'
            '                "update",\n'
            '                "read"\n'
            "            ]\n"
            "        }\n"
            "    ]",
        ],
        [
            '    "properties": {\n'
            '        "prop-name-1": "prop-value-1",\n'
            '        "prop-name-2": "prop-value-2"\n'
            "    }",
            '    "properties": {\n'
            '        "prop-name-2": "prop-value-2",\n'
            '        "prop-name-1": "prop-value-1"\n'
            "    }",
        ],
        [
            '    "quality": 1',
        ],
        [
            '    "metadataValues": {\n'
            '        "meta-name-1": "meta-1",\n'
            '        "meta-name-2": "meta-2"\n'
            "    }",
            '    "metadataValues": {\n'
            '        "meta-name-2": "meta-2",\n'
            '        "meta-name-1": "meta-1"\n'
            "    }",
        ],
    ]
    assert isinstance(metadata_json_string, str)
    assert metadata_json_string.startswith("{\n")
    _assert_expected_alternative_lines_in_string(
        metadata_json_string,
        expected_alternative_lines,
    )
    assert metadata_json_string.endswith("}")


def test_to_xml(metadata):
    metadata_xml = metadata.to_xml()
    root = metadata_xml.getroot()
    assert root.tag == "{http://marklogic.com/rest-api}metadata"
    assert root.attrib == {}
    assert root.nsmap == {"rapi": "http://marklogic.com/rest-api"}

    collections_element = root.find("{http://marklogic.com/rest-api}collections")
    collection_elements = list(collections_element)
    assert collections_element is not None
    assert collections_element.attrib == {}
    assert len(collection_elements) == 2
    for collection_element in collection_elements:
        assert collection_element.tag == "{http://marklogic.com/rest-api}collection"
        assert collection_element.attrib == {}
        assert len(list(collection_element)) == 0
        assert collection_element.text in ["collection-1", "collection-2"]

    permissions_element = root.find("{http://marklogic.com/rest-api}permissions")
    permission_elements = list(permissions_element)
    assert permissions_element is not None
    assert permissions_element.attrib == {}
    assert len(permission_elements) == 3
    for permission_element in permission_elements:
        assert permission_element.tag == "{http://marklogic.com/rest-api}permission"
        assert permission_element.attrib == {}
        assert len(list(permission_element)) == 2

        permission_role_name = permission_element.find(
            "{http://marklogic.com/rest-api}role-name",
        )
        assert permission_role_name is not None
        assert permission_role_name.attrib == {}
        assert len(list(permission_role_name)) == 0
        assert permission_role_name.text in ["role-1", "role-2"]

        permission_capability = permission_element.find(
            "{http://marklogic.com/rest-api}capability",
        )
        assert permission_capability is not None
        assert permission_capability.attrib == {}
        assert len(list(permission_capability)) == 0
        if permission_role_name.tag == "role-1":
            assert permission_capability.text == "read"
        else:
            assert permission_capability.text in ["read", "update"]

    properties_element = root.find("{http://marklogic.com/xdmp/property}properties")
    property_elements = list(properties_element)
    assert properties_element is not None
    assert properties_element.attrib == {}
    assert properties_element.nsmap == {
        "rapi": "http://marklogic.com/rest-api",
        "prop": "http://marklogic.com/xdmp/property",
    }
    assert len(property_elements) == 2
    for property_element in property_elements:
        assert property_element.tag in ["prop-name-1", "prop-name-2"]
        assert property_element.attrib == {}
        assert len(list(property_element)) == 0
        assert property_element.text in ["prop-value-1", "prop-value-2"]

    quality_element = root.find("{http://marklogic.com/rest-api}quality")
    assert quality_element is not None
    assert quality_element.attrib == {}
    assert len(list(quality_element)) == 0
    assert quality_element.text == "1"

    metadata_values_element = root.find(
        "{http://marklogic.com/rest-api}metadata-values",
    )
    metadata_values_elements = list(metadata_values_element)
    assert metadata_values_element is not None
    assert metadata_values_element.attrib == {}
    assert len(metadata_values_elements) == 2
    for metadata_value_element in metadata_values_elements:
        assert (
            metadata_value_element.tag
            == "{http://marklogic.com/rest-api}metadata-value"
        )
        assert metadata_value_element.attrib in [
            {"key": "meta-name-1"},
            {"key": "meta-name-2"},
        ]
        assert len(list(metadata_value_element)) == 0
        assert metadata_value_element.text in ["meta-1", "meta-2"]


def test_to_xml_string(metadata):
    metadata_xml_string = metadata.to_xml_string()
    expected_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>\n',
        '<rapi:metadata xmlns:rapi="http://marklogic.com/rest-api">',
        "<rapi:collections>",
        "<rapi:collection>collection-1</rapi:collection>",
        "<rapi:collection>collection-2</rapi:collection>",
        "</rapi:collections>",
        "<rapi:permissions>",
        "<rapi:permission>",
        (
            "<rapi:role-name>role-1</rapi:role-name><rapi:capability>read"
            "</rapi:capability>"
        ),
        "</rapi:permission>",
        "<rapi:permission>",
        (
            "<rapi:role-name>role-2</rapi:role-name><rapi:capability>read"
            "</rapi:capability>"
        ),
        "</rapi:permission>",
        "<rapi:permission>",
        (
            "<rapi:role-name>role-2</rapi:role-name><rapi:capability>upda"
            "te</rapi:capability>"
        ),
        "</rapi:permission>",
        "</rapi:permissions>",
        '<prop:properties xmlns:prop="http://marklogic.com/xdmp/property">',
        "<prop-name-1>prop-value-1</prop-name-1>",
        "<prop-name-2>prop-value-2</prop-name-2>",
        "</prop:properties>",
        "<rapi:quality>1</rapi:quality>",
        "<rapi:metadata-values>",
        '<rapi:metadata-value key="meta-name-1">meta-1</rapi:metadata-value>',
        '<rapi:metadata-value key="meta-name-2">meta-2</rapi:metadata-value>',
        "</rapi:metadata-values>",
        "</rapi:metadata>",
    ]
    assert isinstance(metadata_xml_string, str)
    for line in expected_lines:
        assert line in metadata_xml_string


def test_to_xml_string_with_indent(metadata):
    metadata_xml_string = metadata.to_xml_string(indent=4)
    expected_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>\n',
        '<rapi:metadata xmlns:rapi="http://marklogic.com/rest-api">\n',
        "    <rapi:collections>\n",
        "        <rapi:collection>collection-1</rapi:collection>\n",
        "        <rapi:collection>collection-2</rapi:collection>\n",
        "    </rapi:collections>\n",
        "    <rapi:permissions>\n",
        "        <rapi:permission>\n",
        "            <rapi:role-name>role-1</rapi:role-name>\n",
        "            <rapi:capability>read</rapi:capability>\n",
        "        </rapi:permission>\n",
        "        <rapi:permission>\n",
        "            <rapi:role-name>role-2</rapi:role-name>\n",
        "            <rapi:capability>read</rapi:capability>\n",
        "        </rapi:permission>\n",
        "        <rapi:permission>\n",
        "            <rapi:role-name>role-2</rapi:role-name>\n",
        "            <rapi:capability>update</rapi:capability>\n",
        "        </rapi:permission>\n",
        "    </rapi:permissions>\n",
        '    <prop:properties xmlns:prop="http://marklogic.com/xdmp/property">\n',
        "        <prop-name-1>prop-value-1</prop-name-1>\n",
        "        <prop-name-2>prop-value-2</prop-name-2>\n",
        "    </prop:properties>\n",
        "    <rapi:quality>1</rapi:quality>\n",
        "    <rapi:metadata-values>\n",
        '        <rapi:metadata-value key="meta-name-1">meta-1</rapi:metadata-value>\n',
        '        <rapi:metadata-value key="meta-name-2">meta-2</rapi:metadata-value>\n',
        "    </rapi:metadata-values>\n",
        "</rapi:metadata>",
    ]
    assert isinstance(metadata_xml_string, str)
    for line in expected_lines:
        assert line in metadata_xml_string


def test_to_json_string_returns_raw_bytes_payload_unchanged():
    raw = b'{"collections":["c1"],"quality":7}'
    metadata = Metadata(raw=raw)

    assert metadata.to_json_string() == '{"collections":["c1"],"quality":7}'


def test_to_json_string_returns_raw_string_payload_unchanged():
    raw = '{"collections":["c1"],"quality":7}'
    metadata = Metadata(raw=raw)

    assert metadata.to_json_string() is raw


def test_to_json_string_with_indent_reserializes_raw_payload():
    metadata = Metadata(raw=b'{"collections":["c1"]}')

    rendered = metadata.to_json_string(indent=2)

    assert rendered != '{"collections":["c1"]}'
    assert "\n" in rendered
    assert "c1" in rendered


def test_to_json_string_after_field_access_reserializes():
    metadata = Metadata(raw=b'{"collections":["c1"]}')
    assert metadata.collections == ["c1"]

    assert metadata.to_json_string() == '{"collections": ["c1"]}'


def test_to_xml_string_returns_raw_bytes_payload_unchanged():
    raw = (
        b'<rapi:metadata xmlns:rapi="http://marklogic.com/rest-api">'
        b"<rapi:collections><rapi:collection>c1</rapi:collection></rapi:collections>"
        b"</rapi:metadata>"
    )
    metadata = Metadata(raw=raw)

    assert metadata.to_xml_string() == raw.decode("utf-8")


def test_to_xml_string_returns_raw_string_payload_unchanged():
    raw = (
        '<rapi:metadata xmlns:rapi="http://marklogic.com/rest-api">'
        "<rapi:collections><rapi:collection>c1</rapi:collection></rapi:collections>"
        "</rapi:metadata>"
    )
    metadata = Metadata(raw=raw)

    assert metadata.to_xml_string() is raw


def test_to_xml_string_with_indent_reserializes_raw_payload():
    raw = (
        b'<rapi:metadata xmlns:rapi="http://marklogic.com/rest-api">'
        b"<rapi:collections><rapi:collection>c1</rapi:collection></rapi:collections>"
        b"</rapi:metadata>"
    )
    metadata = Metadata(raw=raw)

    rendered = metadata.to_xml_string(indent=4)

    assert rendered != raw.decode("utf-8")
    assert "<rapi:collection>c1</rapi:collection>" in rendered


def test_collections_parse_from_raw_bytes_json():
    raw = b'{"collections":["c1","c2"]}'
    metadata = Metadata(raw=raw)

    assert sorted(metadata.collections) == ["c1", "c2"]


def test_collections_parse_from_raw_bytes_xml():
    raw = (
        b'<rapi:metadata xmlns:rapi="http://marklogic.com/rest-api">'
        b"<rapi:collections>"
        b"<rapi:collection>c1</rapi:collection>"
        b"<rapi:collection>c2</rapi:collection>"
        b"</rapi:collections>"
        b"</rapi:metadata>"
    )
    metadata = Metadata(raw=raw)

    assert sorted(metadata.collections) == ["c1", "c2"]


def test_copy_preserves_unparsed_raw_payload():
    raw = b'{"collections":["c1"]}'
    metadata = Metadata(raw=raw)

    cp = copy.copy(metadata)

    assert cp.to_json_string() == '{"collections":["c1"]}'


def test_copy_after_parse_yields_equal_metadata():
    raw = b'{"collections":["c1"]}'
    metadata = Metadata(raw=raw)
    assert metadata.collections == ["c1"]

    cp = copy.copy(metadata)

    assert cp == metadata


_RAPI_NS = "http://marklogic.com/rest-api"
_PROP_NS = "http://marklogic.com/xdmp/property"


def test_xml_with_all_empty_elements():
    raw = (
        f'<rapi:metadata xmlns:rapi="{_RAPI_NS}" xmlns:prop="{_PROP_NS}">'
        "<rapi:collections/>"
        "<rapi:permissions/>"
        "<prop:properties/>"
        "<rapi:quality>0</rapi:quality>"
        "<rapi:metadata-values/>"
        "</rapi:metadata>"
    ).encode()
    metadata = Metadata(raw=raw)

    assert metadata.collections == []
    assert metadata.permissions == []
    assert metadata.properties == {}
    assert metadata.quality == 0
    assert metadata.metadata_values == {}


def test_xml_with_some_empty_elements():
    raw = (
        f'<rapi:metadata xmlns:rapi="{_RAPI_NS}">'
        "<rapi:collections><rapi:collection>c1</rapi:collection></rapi:collections>"
        "<rapi:permissions/>"
        "</rapi:metadata>"
    ).encode()
    metadata = Metadata(raw=raw)

    assert metadata.collections == ["c1"]
    assert metadata.permissions == []


def test_xml_with_only_root_element():
    raw = f'<rapi:metadata xmlns:rapi="{_RAPI_NS}"/>'.encode()
    metadata = Metadata(raw=raw)

    assert metadata.collections is None
    assert metadata.permissions is None
    assert metadata.properties is None
    assert metadata.quality is None
    assert metadata.metadata_values is None


def test_xml_namespace_declarations_are_not_read_as_properties():
    raw = (
        f'<rapi:metadata xmlns:rapi="{_RAPI_NS}">'
        f'<prop:properties xmlns:prop="{_PROP_NS}">'
        "<color>red</color>"
        "</prop:properties>"
        "</rapi:metadata>"
    ).encode()
    metadata = Metadata(raw=raw)

    assert metadata.properties == {"color": "red"}


def _assert_expected_alternative_lines_in_string(
    string_value: str,
    expected_alternative_lines: list[list[str]],
):
    for alternative_lines in expected_alternative_lines:
        assert [line in string_value for line in alternative_lines].count(True) == 1


def test_given_from_constructor():
    metadata = Metadata(collections=["c-1"], quality=0)
    assert metadata.given == {"collections", "quality"}


def test_given_includes_empty_categories():
    metadata = Metadata(collections=[], properties={})
    assert metadata.given == {"collections", "properties"}


def test_nothing_given():
    metadata = Metadata()
    assert metadata.given == set()
    assert metadata.to_json() == {}


def test_given_from_raw_json():
    metadata = Metadata(raw='{"collections": ["c-1"], "quality": 2, "properties": {}}')
    assert metadata.given == {"collections", "quality", "properties"}


def test_given_from_raw_xml_with_empty_elements():
    raw = (
        f'<rapi:metadata xmlns:rapi="{_RAPI_NS}" xmlns:prop="{_PROP_NS}">'
        "<rapi:collections/>"
        "<prop:properties/>"
        "<rapi:metadata-values/>"
        "</rapi:metadata>"
    )
    metadata = Metadata(raw=raw)
    assert metadata.given == {"collections", "properties", "metadata_values"}


def test_given_from_raw_xml_without_some_elements():
    raw = (
        f'<rapi:metadata xmlns:rapi="{_RAPI_NS}">'
        "<rapi:quality>3</rapi:quality>"
        "</rapi:metadata>"
    )
    assert Metadata(raw=raw).given == {"quality"}


def test_to_json_string_with_given_categories_only():
    metadata = Metadata(collections=["c-1"])
    assert metadata.to_json_string() == '{"collections": ["c-1"]}'


def test_to_json_with_empty_given_category():
    metadata = Metadata(properties={}, quality=0)
    assert metadata.to_json() == {"properties": {}, "quality": 0}


def test_to_xml_string_with_given_categories_only():
    metadata = Metadata(quality=3)
    assert metadata.to_xml_string() == (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<rapi:metadata xmlns:rapi="{_RAPI_NS}">'
        "<rapi:quality>3</rapi:quality>"
        "</rapi:metadata>"
    )


def _given_metadata():
    return Metadata(
        collections=["c-1", "c-2"],
        permissions=[Permission("role-1", {Permission.READ})],
        properties={"p-1": 1},
        metadata_values={"m-1": "v-1"},
    )


@pytest.mark.parametrize(
    ("value", "expected"),
    [("c-3", ["c-1", "c-2", "c-3"]), (["c-2", "c-3", "c-3"], ["c-1", "c-2", "c-3"])],
)
def test_add_collections(value, expected):
    metadata = _given_metadata()
    assert metadata.add_collections(value) is None
    assert metadata.collections == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [("c-1", ["c-2"]), (["c-2", "c-9"], ["c-1"]), ({"c-1", "c-2"}, [])],
)
def test_delete_collections(value, expected):
    metadata = _given_metadata()
    metadata.delete_collections(value)
    assert metadata.collections == expected


@pytest.mark.parametrize("value", ["", " \n", ["c-3", ""]])
def test_add_blank_collection(value):
    metadata = _given_metadata()
    with pytest.raises(ValueError, match="must not be blank") as err:
        metadata.add_collections(value)
    assert str(err.value) == "Collection name must not be blank"
    assert metadata.collections == ["c-1", "c-2"]


def test_add_collections_with_non_str_item():
    metadata = _given_metadata()
    with pytest.raises(TypeError, match="Collection names must be str") as err:
        metadata.add_collections(["c-3", 1])
    assert str(err.value) == "Collection names must be str, not int"


def test_add_permissions_adds_roles_and_capabilities():
    metadata = _given_metadata()
    metadata.add_permissions({"role-1": "update", "role-2": ["read", "insert"]})
    assert set(metadata.permissions) == {
        Permission("role-1", {Permission.READ, Permission.UPDATE}),
        Permission("role-2", {Permission.READ, Permission.INSERT}),
    }


def test_add_permissions_with_unknown_capability():
    metadata = _given_metadata()
    with pytest.raises(ValueError, match="Unknown capability") as err:
        metadata.add_permissions({"role-2": ["read", "raed"]})
    expected = (
        "Unknown capability: raed; allowed: execute, insert, node-update, read, update"
    )
    assert str(err.value) == expected
    assert metadata.permissions == [Permission("role-1", {Permission.READ})]


def test_add_permissions_with_blank_role():
    metadata = _given_metadata()
    with pytest.raises(ValueError, match="must not be blank") as err:
        metadata.add_permissions({" ": ["read"]})
    assert str(err.value) == "Role name must not be blank"


@pytest.mark.parametrize("value", ["role-1", ["role-1", "role-9"]])
def test_delete_permissions_removes_roles(value):
    metadata = _given_metadata()
    metadata.delete_permissions(value)
    assert metadata.permissions == []


def _metadata_with_writer():
    return Metadata(
        permissions={"app-writer": ["read", "update"], "app-reader": ["read"]},
    )


def test_put_permissions_sets_roles_exactly():
    metadata = _metadata_with_writer()
    metadata.put_permissions({"app-writer": "read", "auditor": ["read"]})
    assert set(metadata.permissions) == {
        Permission("app-writer", {Permission.READ}),
        Permission("app-reader", {Permission.READ}),
        Permission("auditor", {Permission.READ}),
    }


def test_put_permissions_with_no_capabilities_removes_role():
    metadata = _metadata_with_writer()
    metadata.put_permissions({"app-writer": []})
    assert metadata.permissions == [Permission("app-reader", {Permission.READ})]


def test_put_properties():
    metadata = _given_metadata()
    metadata.put_properties({"p-1": 0, "p-2": {"nested": [1]}, "p-3": None})
    assert metadata.properties == {"p-1": 0, "p-2": {"nested": [1]}}


def test_put_properties_with_non_json_value():
    metadata = _given_metadata()
    with pytest.raises(TypeError, match="must be a JSON value") as err:
        metadata.put_properties({"p-2": 2, "p-3": object()})
    assert str(err.value) == "Property 'p-3' must be a JSON value, not object"
    assert metadata.properties == {"p-1": 1}


@pytest.mark.parametrize(("value", "expected"), [("p-1", {}), (["p-1", "p-9"], {})])
def test_delete_properties(value, expected):
    metadata = _given_metadata()
    metadata.delete_properties(value)
    assert metadata.properties == expected


def test_put_metadata_values():
    metadata = _given_metadata()
    metadata.put_metadata_values({"m-1": 1, "m-2": True})
    assert metadata.metadata_values == {"m-1": "1", "m-2": "true"}


def test_put_metadata_values_with_non_scalar_value():
    metadata = _given_metadata()
    with pytest.raises(TypeError, match="must be a str, int, float or bool") as err:
        metadata.put_metadata_values({"m-2": "ok", "m-3": [1]})
    expected = "Metadata value 'm-3' must be a str, int, float or bool, not list"
    assert str(err.value) == expected
    assert metadata.metadata_values == {"m-1": "v-1"}


def test_delete_metadata_values():
    metadata = _given_metadata()
    metadata.delete_metadata_values(["m-1", "m-9"])
    assert metadata.metadata_values == {}


def test_map_verb_rejects_non_mapping():
    metadata = _given_metadata()
    with pytest.raises(TypeError, match="must be a mapping") as err:
        metadata.put_properties(["p-1"])
    assert str(err.value) == "Properties must be a mapping, not list"


@pytest.mark.parametrize(
    ("verb", "argument", "category"),
    [
        ("add_collections", "c-1", "collections"),
        ("delete_collections", "c-1", "collections"),
        ("put_permissions", {"role-1": "read"}, "permissions"),
        ("add_permissions", {"role-1": "read"}, "permissions"),
        ("delete_permissions", "role-1", "permissions"),
        ("put_properties", {"p-1": 1}, "properties"),
        ("delete_properties", "p-1", "properties"),
        ("put_metadata_values", {"m-1": "v"}, "metadata_values"),
        ("delete_metadata_values", "m-1", "metadata_values"),
    ],
)
def test_verb_on_unknown_category(verb, argument, category):
    metadata = Metadata()
    with pytest.raises(ValueError, match="is unknown") as err:
        getattr(metadata, verb)(argument)
    assert str(err.value) == (
        f"Metadata category '{category}' is unknown: read the document with its "
        f"metadata first, or use patch_metadata to change it without reading"
    )
    assert metadata.given == set()


def test_add_collections_with_non_iterable():
    metadata = _given_metadata()
    with pytest.raises(TypeError, match="iterable of str") as err:
        metadata.add_collections(5)
    assert (
        str(err.value) == "Collection names must be str or an iterable of str, not int"
    )


def test_permissions_from_mapping():
    metadata = Metadata(permissions={"role-1": ["read", "update"], "role-2": "read"})
    assert metadata.permissions == [
        Permission("role-1", {Permission.READ, Permission.UPDATE}),
        Permission("role-2", {Permission.READ}),
    ]


def test_permissions_from_json_objects():
    metadata = Metadata()
    metadata.permissions = [{"role-name": "role-1", "capabilities": ["read"]}]
    assert metadata.permissions == [Permission("role-1", {Permission.READ})]


def test_permissions_with_wrong_item():
    with pytest.raises(TypeError, match="Permission instances") as err:
        Metadata(permissions=[("role-1", "read")])
    assert str(err.value) == (
        "Permissions must be Permission instances or JSON permission objects, not tuple"
    )


def test_permissions_with_unknown_capability_in_mapping():
    with pytest.raises(ValueError, match="Unknown capability"):
        Metadata(permissions={"role-1": ["raed"]})
