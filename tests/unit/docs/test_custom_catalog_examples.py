"""Check the guide's two Python interfaces against the shared catalog contract."""

import json
import runpy
from pathlib import Path

import httpx
import pytest
import respx

EXAMPLES = Path(__file__).resolve().parents[3] / "docs" / "examples"
PRODUCT = {"sku": "A-1", "name": "Coffee", "stock": 7}


@pytest.fixture(params=["custom_resources", "custom_api"])
def catalog_example(request):
    source = request.param
    namespace = runpy.run_path(str(EXAMPLES / f"{source}.py"))
    path = "/v1/resources/catalog" if source == "custom_resources" else "/app/catalog"
    key = "rs:sku" if source == "custom_resources" else "sku"
    return namespace, f"http://localhost:8000{path}", key


@respx.mock
@pytest.mark.parametrize(
    ("operation", "method"), [("create", "POST"), ("update", "PUT"), ("read", "GET")]
)
def test_catalog_domain_arguments_become_query_and_body(
    catalog_example, operation, method
):
    namespace, url, key = catalog_example
    route = respx.route(method=method, url=url).mock(
        return_value=httpx.Response(201 if operation == "create" else 200, json=PRODUCT)
    )
    with namespace["AppClient"]() as ml:
        args = ("A-1",) if operation == "read" else ("A-1", "Coffee", 7)
        assert getattr(ml.catalog, operation)(*args, timeout=7) == PRODUCT
    request = route.calls.last.request
    assert dict(request.url.params) == {key: "A-1"}
    assert request.extensions["timeout"] == {
        "connect": 7,
        "read": 7,
        "write": 7,
        "pool": 7,
    }
    if operation == "read":
        assert request.content == b""
    else:
        assert request.headers["Content-Type"] == "application/json"
        assert json.loads(request.content) == {"name": "Coffee", "stock": 7}


@respx.mock
@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("operation", "method"), [("create", "POST"), ("update", "PUT"), ("read", "GET")]
)
async def test_async_catalog_matches_the_same_contract(
    catalog_example, operation, method
):
    namespace, url, key = catalog_example
    route = respx.route(method=method, url=url).mock(
        return_value=httpx.Response(201 if operation == "create" else 200, json=PRODUCT)
    )
    async with namespace["AsyncAppClient"]() as ml:
        args = ("A-1",) if operation == "read" else ("A-1", "Coffee", 7)
        assert await getattr(ml.catalog, operation)(*args, timeout=None) == PRODUCT
    request = route.calls.last.request
    assert dict(request.url.params) == {key: "A-1"}
    assert request.extensions["timeout"] == {
        "connect": None,
        "read": None,
        "write": None,
        "pool": None,
    }
    if operation != "read":
        assert json.loads(request.content) == {"name": "Coffee", "stock": 7}


@respx.mock
def test_catalog_missing_product_remains_an_http_error(catalog_example):
    namespace, url, _ = catalog_example
    respx.get(url).mock(return_value=httpx.Response(404, json={"error": "Unknown sku"}))
    with namespace["AppClient"]() as ml, pytest.raises(httpx.HTTPStatusError) as err:
        ml.catalog.read("missing")
    assert err.value.response.status_code == 404


@respx.mock
def test_custom_resource_domain_methods_inherit_and_clear_scope():
    namespace = runpy.run_path(str(EXAMPLES / "custom_resources.py"))
    route = respx.put("http://localhost:8000/v1/resources/catalog").mock(
        return_value=httpx.Response(200, json=PRODUCT)
    )
    with namespace["AppClient"]() as ml:
        catalog = ml.catalog(database="catalog", txid="123")
        assert isinstance(catalog, namespace["CatalogService"])
        assert not route.called
        assert catalog.update("A-1", "Coffee", 7) == PRODUCT
        assert dict(route.calls.last.request.url.params) == {
            "rs:sku": "A-1",
            "database": "catalog",
            "txid": "123",
        }
        catalog(database=None, txid=None).update("A-1", "Coffee", 7)
        assert dict(route.calls.last.request.url.params) == {"rs:sku": "A-1"}
        catalog.update("A-1", "Coffee", 7)
        assert route.calls.last.request.url.params["txid"] == "123"
        ml.catalog.update("A-1", "Coffee", 7)
        assert dict(route.calls.last.request.url.params) == {"rs:sku": "A-1"}
