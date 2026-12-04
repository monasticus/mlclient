import pytest

from mlclient.models import Permission


def test_permissions_are_equal():
    assert Permission("role-1", {Permission.READ}) == Permission(
        "role-1",
        {Permission.READ},
    )


def test_permissions_are_not_equal():
    assert Permission("role-1", {Permission.READ}) != Permission(
        "role-2",
        {Permission.READ},
    )
    assert Permission("role-1", {Permission.READ}) != Permission(
        "role-1",
        {Permission.UPDATE},
    )
    assert Permission("role-1", {Permission.READ}) != Permission(
        "role-2",
        {Permission.UPDATE},
    )


def test_permissions_hashes_are_equal():
    assert (
        Permission("role-1", {Permission.READ}).__hash__()
        == Permission("role-1", {Permission.READ}).__hash__()
    )


def test_permissions_hashes_are_not_equal():
    assert (
        Permission("role-1", {Permission.READ}).__hash__()
        != Permission("role-2", {Permission.READ}).__hash__()
    )
    assert (
        Permission("role-1", {Permission.READ}).__hash__()
        != Permission("role-1", {Permission.UPDATE}).__hash__()
    )
    assert (
        Permission("role-1", {Permission.READ}).__hash__()
        != Permission("role-2", {Permission.UPDATE}).__hash__()
    )


def test_str():
    permission = Permission("custom-role", {Permission.READ})
    expected_str = "Permission(role_name='custom-role', capabilities={'read'})"
    assert str(permission) == expected_str


def test_role_name():
    permission = Permission("custom_role", {Permission.READ})
    assert permission.role_name == "custom_role"


def test_capabilities():
    capabilities = {
        Permission.READ,
        Permission.INSERT,
        Permission.UPDATE,
        Permission.NODE_UPDATE,
        Permission.EXECUTE,
    }
    permission = Permission("custom_role", capabilities)
    assert permission.capabilities == frozenset(capabilities)


def test_single_capability_as_str():
    assert Permission("custom_role", "read").capabilities == {"read"}


def test_node_update_capability_has_server_name():
    assert Permission.NODE_UPDATE == "node-update"


def test_wrong_capabilities():
    capabilities = {Permission.READ, "raed", "ANY"}
    with pytest.raises(ValueError, match="Unknown capability") as err:
        Permission("custom_role", capabilities)
    expected = (
        "Unknown capability: ANY, raed; "
        "allowed: execute, insert, node-update, read, update"
    )
    assert str(err.value) == expected


def test_blank_role_name():
    with pytest.raises(ValueError, match="must not be blank") as err:
        Permission(" ", {Permission.READ})
    assert str(err.value) == "Role name must not be blank"


def test_permission_is_immutable():
    permission = Permission("custom_role", {Permission.READ})
    with pytest.raises(AttributeError):
        permission.role_name = "other"
    with pytest.raises(AttributeError):
        permission.capabilities = frozenset()
    with pytest.raises(AttributeError):
        permission.capabilities.add(Permission.UPDATE)


def test_to_json():
    permission = Permission("custom_role", {Permission.UPDATE, Permission.READ})
    assert permission.to_json() == {
        "role-name": "custom_role",
        "capabilities": [Permission.READ, Permission.UPDATE],
    }
