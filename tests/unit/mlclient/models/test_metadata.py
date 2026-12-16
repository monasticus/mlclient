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
        this_role = this_permission.role_name()
        that_permission = next(
            (
                permission
                for permission in those_permissions
                if permission.role_name() == this_role
            ),
            None,
        )
        assert that_permission is not None

        this_capabilities = this_permission.capabilities()
        that_capabilities = that_permission.capabilities()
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
    assert metadata_1.__hash__() == metadata_2.__hash__()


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
    assert metadata_1.__hash__() != metadata_2.__hash__()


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
    assert metadata_1.__hash__() != metadata_2.__hash__()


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
    assert metadata_1.__hash__() != metadata_2.__hash__()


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
    assert metadata_1.__hash__() != metadata_2.__hash__()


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
    assert metadata_1.__hash__() != metadata_2.__hash__()


def test_not_equal_when_other_is_not_metadata():
    metadata = Metadata(collections=["collection-1"])
    assert metadata != "not a metadata"
    assert metadata != 42


def test_copy(metadata):
    cp = copy.copy(metadata)
    assert cp is not metadata
    assert cp == metadata


def test_get_collections_when_exists():
    collections = ["collection-1", "collection-2"]
    metadata = Metadata(collections=collections)
    assert metadata.collections().sort() == collections.sort()


def test_get_collections_when_empty():
    metadata = Metadata()
    assert metadata.collections() == []


def test_get_permissions_when_exists():
    permission_1 = Permission("role-1", {Permission.READ})
    permission_2 = Permission("role-2", {Permission.READ, Permission.UPDATE})
    metadata = Metadata(permissions=[permission_1, permission_2])
    __assert_permissions_are_equal(metadata.permissions(), [permission_1, permission_2])


def test_get_permissions_when_empty():
    metadata = Metadata()
    assert metadata.permissions() == []


def test_get_properties_when_exists():
    properties = {"prop-name-1": "prop-value-1", "prop-name-2": "prop-value-2"}
    metadata = Metadata(properties=properties)
    assert metadata.properties() == properties


def test_get_properties_when_empty():
    metadata = Metadata()
    assert metadata.properties() == {}


def test_get_quality_when_exists():
    quality = 1
    metadata = Metadata(quality=quality)
    assert metadata.quality() == quality


def test_get_quality_when_empty():
    metadata = Metadata()
    assert metadata.quality() == 0


def test_get_metadata_values_when_exists():
    metadata_values = {"meta-name-1": "meta-1", "meta-name-2": "meta-2"}
    metadata = Metadata(metadata_values=metadata_values)
    assert metadata.metadata_values() == metadata_values


def test_get_metadata_values_when_empty():
    metadata = Metadata()
    assert metadata.metadata_values() == {}


def test_set_quality():
    metadata = Metadata()
    success = metadata.set_quality(1)
    assert success is True
    assert metadata.quality() == 1

    success = metadata.set_quality(2)
    assert success is True
    assert metadata.quality() == 2


def test_set_quality_when_not_int():
    metadata = Metadata()
    success = metadata.set_quality("1")
    assert success is False
    assert metadata.quality() == 0


def test_add_collection():
    metadata = Metadata()
    success = metadata.add_collection("collection-1")
    assert success is True
    assert metadata.collections() == ["collection-1"]

    success = metadata.add_collection("collection-2")
    assert success is True
    assert metadata.collections() == ["collection-1", "collection-2"]


def test_add_collection_when_exists():
    metadata = Metadata(collections=["collection-1"])
    success = metadata.add_collection("collection-1")
    assert success is False
    assert metadata.collections() == ["collection-1"]


def test_add_none_collection():
    metadata = Metadata(collections=["collection-1"])
    success = metadata.add_collection(None)
    assert success is False
    assert metadata.collections() == ["collection-1"]


def test_add_blank_collection():
    metadata = Metadata(collections=["collection-1"])
    success = metadata.add_collection(" \n")
    assert success is False
    assert metadata.collections() == ["collection-1"]


def test_add_permission():
    permission_1 = Permission("role-1", {Permission.READ})
    permission_2 = Permission("role-2", {Permission.READ, Permission.UPDATE})
    metadata = Metadata()
    success = metadata.add_permission("role-1", Permission.READ)
    assert success is True
    __assert_permissions_are_equal(metadata.permissions(), [permission_1])

    success = metadata.add_permission("role-2", Permission.READ)
    assert success is True
    success = metadata.add_permission("role-2", Permission.UPDATE)
    assert success is True
    __assert_permissions_are_equal(metadata.permissions(), [permission_1, permission_2])


def test_add_permission_when_exists():
    permission = Permission("role-1", {Permission.READ})
    metadata = Metadata(permissions=[permission])
    success = metadata.add_permission("role-1", Permission.READ)
    assert success is False
    __assert_permissions_are_equal(metadata.permissions(), [permission])


def test_add_permission_with_none_role():
    permission = Permission("role-1", {Permission.READ})
    metadata = Metadata(permissions=[permission])
    success = metadata.add_permission(None, Permission.UPDATE)
    assert success is False
    __assert_permissions_are_equal(metadata.permissions(), [permission])


def test_add_permission_with_none_capability():
    permission = Permission("role-1", {Permission.READ})
    metadata = Metadata(permissions=[permission])
    success = metadata.add_permission("role-1", None)
    assert success is False
    __assert_permissions_are_equal(metadata.permissions(), [permission])


def test_put_property():
    metadata = Metadata()
    metadata.put_property("prop-name-1", "prop-value-1")
    assert metadata.properties() == {
        "prop-name-1": "prop-value-1",
    }

    metadata.put_property("prop-name-2", "prop-value-2")
    assert metadata.properties() == {
        "prop-name-1": "prop-value-1",
        "prop-name-2": "prop-value-2",
    }


def test_put_property_when_exists():
    metadata = Metadata(properties={"prop-name-1": "prop-value-1"})
    metadata.put_property("prop-name-1", "prop-value-2")
    assert metadata.properties() == {
        "prop-name-1": "prop-value-2",
    }


def test_put_none_property():
    metadata = Metadata(properties={"prop-name-1": "prop-value-1"})
    metadata.put_property("prop-name-1", None)
    assert metadata.properties() == {
        "prop-name-1": "prop-value-1",
    }


def test_put_metadata_value():
    metadata = Metadata()
    metadata.put_metadata_value("meta-name-1", "meta-1")
    assert metadata.metadata_values() == {
        "meta-name-1": "meta-1",
    }

    metadata.put_metadata_value("meta-name-2", "meta-2")
    assert metadata.metadata_values() == {
        "meta-name-1": "meta-1",
        "meta-name-2": "meta-2",
    }


def test_put_metadata_value_when_exists():
    metadata = Metadata(metadata_values={"meta-name-1": "meta-1"})
    metadata.put_metadata_value("meta-name-1", "meta-2")
    assert metadata.metadata_values() == {
        "meta-name-1": "meta-2",
    }


def test_put_none_metadata_value():
    metadata = Metadata(metadata_values={"meta-name-1": "meta-1"})
    metadata.put_metadata_value("meta-name-1", None)
    assert metadata.metadata_values() == {
        "meta-name-1": "meta-1",
    }


def test_remove_collection():
    metadata = Metadata(collections=["collection-1", "collection-2"])
    success = metadata.remove_collection("collection-1")
    assert success is True
    assert metadata.collections() == ["collection-2"]

    success = metadata.remove_collection("collection-2")
    assert success is True
    assert metadata.collections() == []


def test_remove_collection_when_does_not_exist():
    metadata = Metadata(collections=["collection-1"])
    success = metadata.remove_collection("collection-2")
    assert success is False
    assert metadata.collections() == ["collection-1"]


def test_remove_permission():
    permissions = [
        Permission("role-1", {Permission.READ}),
        Permission("role-2", {Permission.READ, Permission.UPDATE}),
    ]
    metadata = Metadata(permissions=permissions)
    success = metadata.remove_permission("role-2", Permission.READ)
    assert success is True
    __assert_permissions_are_equal(
        metadata.permissions(),
        [
            Permission("role-1", {Permission.READ}),
            Permission("role-2", {Permission.UPDATE}),
        ],
    )

    success = metadata.remove_permission("role-2", Permission.UPDATE)
    assert success is True
    __assert_permissions_are_equal(
        metadata.permissions(),
        [
            Permission("role-1", {Permission.READ}),
        ],
    )

    success = metadata.remove_permission("role-1", Permission.READ)
    assert success is True
    assert metadata.permissions() == []


def test_remove_permission_when_does_not_exist():
    permission = Permission("role-1", {Permission.READ})
    metadata = Metadata(permissions=[permission])
    success = metadata.remove_permission("role-2", Permission.READ)
    assert success is False
    __assert_permissions_are_equal(metadata.permissions(), [permission])

    success = metadata.remove_permission("role-1", Permission.UPDATE)
    assert success is False
    __assert_permissions_are_equal(metadata.permissions(), [permission])


def test_remove_permission_when_none():
    permission = Permission("role-1", {Permission.READ})
    metadata = Metadata(permissions=[permission])
    success = metadata.remove_permission(None, Permission.READ)
    assert success is False
    __assert_permissions_are_equal(metadata.permissions(), [permission])

    success = metadata.remove_permission("role-1", None)
    assert success is False
    __assert_permissions_are_equal(metadata.permissions(), [permission])


def test_remove_property():
    properties = {"prop-name-1": "prop-value-1", "prop-name-2": "prop-value-2"}
    metadata = Metadata(properties=properties)
    success = metadata.remove_property("prop-name-1")
    assert success is True
    assert metadata.properties() == {
        "prop-name-2": "prop-value-2",
    }

    success = metadata.remove_property("prop-name-2")
    assert success is True
    assert metadata.properties() == {}


def test_remove_property_when_does_not_exist():
    metadata = Metadata(properties={"prop-name-1": "prop-value-1"})
    success = metadata.remove_property("prop-name-2")
    assert success is False
    assert metadata.properties() == {
        "prop-name-1": "prop-value-1",
    }


def test_remove_metadata_value():
    metadata_values = {"meta-name-1": "meta-1", "meta-name-2": "meta-2"}
    metadata = Metadata(metadata_values=metadata_values)
    success = metadata.remove_metadata_value("meta-name-1")
    assert success is True
    assert metadata.metadata_values() == {
        "meta-name-2": "meta-2",
    }

    success = metadata.remove_metadata_value("meta-name-2")
    assert success is True
    assert metadata.metadata_values() == {}


def test_remove_metadata_value_when_does_not_exist():
    metadata = Metadata(metadata_values={"meta-name-1": "meta-1"})
    success = metadata.remove_metadata_value("meta-name-2")
    assert success is False
    assert metadata.metadata_values() == {
        "meta-name-1": "meta-1",
    }


def test_duplicated_collections():
    collections = ["collection-1", "collection-1"]
    metadata = Metadata(collections=collections)
    assert metadata.collections() == ["collection-1"]


def test_duplicated_permissions():
    permission_1 = Permission("role-1", {Permission.READ})
    permission_2 = Permission("role-1", {Permission.READ})
    permission_3 = Permission("role-1", {Permission.READ, Permission.UPDATE})
    permission_4 = Permission("role-2", {Permission.READ, Permission.UPDATE})
    permissions = [permission_1, permission_2, permission_3, permission_4]
    metadata = Metadata(permissions=permissions)
    __assert_permissions_are_equal(metadata.permissions(), [permission_1, permission_4])


def test_properties_with_none_values():
    properties = {
        "prop-name-1": "prop-value-1",
        "prop-name-2": None,
        "prop-name-3": "prop-value-1",
        "prop-name-4": None,
    }
    metadata = Metadata(properties=properties)
    assert metadata.properties() == {
        "prop-name-1": "prop-value-1",
        "prop-name-3": "prop-value-1",
    }


def test_properties_with_non_string_values():
    properties = {
        "prop-name-1": [1, 2, 3],
        "prop-name-2": {"nested-key": 0.5},
        "prop-name-3": Permission("custom-role", {Permission.READ}),
        "prop-name-4": True,
    }
    metadata = Metadata(properties=properties)
    assert metadata.properties() == {
        "prop-name-1": "[1, 2, 3]",
        "prop-name-2": "{'nested-key': 0.5}",
        "prop-name-3": "Permission(role_name='custom-role', capabilities={'read'})",
        "prop-name-4": "True",
    }


def test_metadata_values_with_none_values():
    metadata_values = {
        "meta-name-1": "meta-1",
        "meta-name-2": None,
        "meta-name-3": "meta-3",
        "meta-name-4": None,
    }
    metadata = Metadata(metadata_values=metadata_values)
    assert metadata.metadata_values() == {
        "meta-name-1": "meta-1",
        "meta-name-3": "meta-3",
    }


def test_metadata_values_stringified():
    metadata_values = {
        "meta-name-1": [1, 2, 3],
        "meta-name-2": {"nested-key": 0.5},
        "meta-name-3": Permission("custom-role", {Permission.READ}),
        "meta-name-4": True,
    }
    metadata = Metadata(metadata_values=metadata_values)
    assert metadata.metadata_values() == {
        "meta-name-1": "[1, 2, 3]",
        "meta-name-2": "{'nested-key': 0.5}",
        "meta-name-3": "Permission(role_name='custom-role', capabilities={'read'})",
        "meta-name-4": "True",
    }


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
    metadata.collections()  # forces parse, drops raw

    rendered = metadata.to_json_string()

    assert "permissions" in rendered
    assert "quality" in rendered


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

    assert sorted(metadata.collections()) == ["c1", "c2"]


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

    assert sorted(metadata.collections()) == ["c1", "c2"]


def test_copy_preserves_unparsed_raw_payload():
    raw = b'{"collections":["c1"]}'
    metadata = Metadata(raw=raw)

    cp = copy.copy(metadata)

    assert cp.to_json_string() == '{"collections":["c1"]}'


def test_copy_after_parse_yields_equal_metadata():
    raw = b'{"collections":["c1"]}'
    metadata = Metadata(raw=raw)
    metadata.collections()  # forces parse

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

    assert metadata.collections() == []
    assert metadata.permissions() == []
    assert metadata.properties() == {}
    assert metadata.quality() == 0
    assert metadata.metadata_values() == {}


def test_xml_with_some_empty_elements():
    raw = (
        f'<rapi:metadata xmlns:rapi="{_RAPI_NS}">'
        "<rapi:collections><rapi:collection>c1</rapi:collection></rapi:collections>"
        "<rapi:permissions/>"
        "</rapi:metadata>"
    ).encode()
    metadata = Metadata(raw=raw)

    assert metadata.collections() == ["c1"]
    assert metadata.permissions() == []


def test_xml_with_only_root_element():
    raw = f'<rapi:metadata xmlns:rapi="{_RAPI_NS}"/>'.encode()
    metadata = Metadata(raw=raw)

    assert metadata.collections() == []
    assert metadata.permissions() == []
    assert metadata.properties() == {}
    assert metadata.quality() == 0
    assert metadata.metadata_values() == {}


def test_xml_namespace_declarations_are_not_read_as_properties():
    raw = (
        f'<rapi:metadata xmlns:rapi="{_RAPI_NS}">'
        f'<prop:properties xmlns:prop="{_PROP_NS}">'
        "<color>red</color>"
        "</prop:properties>"
        "</rapi:metadata>"
    ).encode()
    metadata = Metadata(raw=raw)

    assert metadata.properties() == {"color": "red"}


def _assert_expected_alternative_lines_in_string(
    string_value: str,
    expected_alternative_lines: list[list[str]],
):
    for alternative_lines in expected_alternative_lines:
        assert [line in string_value for line in alternative_lines].count(True) == 1
