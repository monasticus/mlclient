"""Validate bundled knowledge routes, endpoint indexes and runnable templates."""

import asyncio
import inspect
import re
import runpy
from importlib.resources import files
from pathlib import Path

import pytest
import yaml
from cleo.testers.command_tester import CommandTester

from mlclient import MLClient, MLClientManager
from mlclient.cli import MLCLIentApplication
from mlclient.xquery import cts
from mlclient.models import Document, Metadata
from mlclient.services import AsyncDocumentsService, AsyncEvalService


def template(name):
    path = files("mlclient").joinpath("resources", "skills", "mlclient", "assets", name)
    return runpy.run_path(str(path))


@pytest.fixture
def skill(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setattr(Path, "home", lambda: home)
    tester = CommandTester(MLCLIentApplication().find("install skill"))
    tester.execute("codex")
    return tmp_path / ".agents/skills/mlclient"


@pytest.fixture
def _environment(skill):
    directory = Path.cwd() / ".mlclient"
    directory.mkdir()
    (directory / "mlclient-test.yaml").write_text(
        "host: localhost\nauth: app\napp-servers:\n"
        "  - id: content\n    port: 8100\n    rest: true\n",
    )
    return skill


def test_skill_metadata_and_local_reference_links_are_complete(skill):
    text = (skill / "SKILL.md").read_text()
    metadata = yaml.safe_load(text.split("---", 2)[1])
    assert metadata["name"] == "mlclient"
    assert len(metadata["description"]) > 100
    for path in skill.rglob("*.md"):
        for target in re.findall(r"\]\(([^)]+)\)", path.read_text()):
            if target.startswith(("https:", "http:")):
                continue
            file_part, _, anchor = target.partition("#")
            linked = path.parent / file_part if file_part else path
            assert linked.exists(), (path, target)
            if anchor:
                assert anchor in heading_anchors(linked), (path, target)


def heading_anchors(path):
    """Return the GitHub-style anchors of a Markdown file's headings."""
    headings = re.findall(r"^#+ (.+)$", path.read_text(), re.MULTILINE)
    return {
        re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")
        for heading in headings
    }


@pytest.mark.parametrize(("version", "count"), [(10, 390), (11, 397), (12, 404)])
def test_endpoint_index_links_every_endpoint_to_its_versioned_documentation(
    skill,
    version,
    count,
):
    directory = skill / "references"
    rows = re.findall(
        r"^\| `(GET|HEAD|POST|PUT|PATCH|DELETE) ([^`]+)` \| (.+) "
        r"\| \[docs\]\((.+)\) \|$",
        (directory / f"endpoints/v{version}.md").read_text(),
        re.MULTILINE,
    )
    assert len(rows) == count
    methods = set(
        re.findall(
            r"^## `(ml\.[^`]+)`",
            (directory / "api-methods.md").read_text(),
            re.MULTILINE,
        ),
    )
    for verb, _, route, url in rows:
        assert url.startswith(f"https://docs.marklogic.com/{version}.0/REST/{verb}/")
        if route != "-":
            assert re.fullmatch(r"`(ml\.[^`]+)`( with `[^`]+`)?", route), route
            assert re.match(r"`(ml\.[^`]+)`", route)[1] in methods


def test_every_indexed_python_wrapper_exists_with_recorded_signature(skill):
    text = (skill / "references/api-methods.md").read_text()
    entries = re.findall(r"## `(ml\.[^`]+)`.*?```python\n(.*?)\n```", text, re.DOTALL)
    assert len(entries) > 40
    ml = MLClient()
    for name, recorded in entries:
        value = ml
        for part in name.split(".")[1:]:
            value = getattr(value, part)
        signature = inspect.signature(value)
        assert "timeout" in signature.parameters
        assert recorded.startswith("self")
        for parameter in signature.parameters:
            assert re.search(r"\b" + parameter + r"\b", recorded)


@pytest.mark.usefixtures("_environment")
@pytest.mark.asyncio
async def test_concurrent_template_bounds_concurrency_and_preserves_order(
    mocker,
):
    evaluate = template("concurrent_eval.py")["evaluate"]
    active = 0
    peak = 0

    async def result(_service, _code, *, database):
        nonlocal active, peak
        active += 1
        peak = max(peak, active)
        await asyncio.sleep(0)
        active -= 1
        return database

    mocker.patch.object(AsyncEvalService, "file", autospec=True, side_effect=result)
    result = await evaluate(
        "test",
        "content",
        ["a", "b", "c", "d", "e"],
        "query.xqy",
        concurrency=2,
    )
    assert result == {key: key for key in ["a", "b", "c", "d", "e"]}
    assert peak == 2
    assert active == 0


@pytest.mark.usefixtures("_environment")
@pytest.mark.asyncio
async def test_concurrent_template_cancels_siblings_before_client_closure(
    mocker,
):
    evaluate = template("concurrent_eval.py")["evaluate"]
    cancelled = asyncio.Event()

    async def result(_service, _code, *, database):
        if database == "bad":
            await asyncio.sleep(0)
            message = "failed evaluation"
            raise RuntimeError(message)
        try:
            await asyncio.Event().wait()
        finally:
            cancelled.set()

    mocker.patch.object(AsyncEvalService, "file", autospec=True, side_effect=result)
    with pytest.raises(RuntimeError, match="failed evaluation"):
        await evaluate(
            "test",
            "content",
            ["bad", "waiting", "never"],
            "query.xqy",
            concurrency=2,
        )
    assert cancelled.is_set()


@pytest.mark.usefixtures("_environment")
@pytest.mark.asyncio
async def test_concurrent_template_does_not_wait_for_a_slow_database(mocker):
    evaluate = template("concurrent_eval.py")["evaluate"]
    last_finished = asyncio.Event()

    async def result(_service, _code, *, database):
        if database == "slow":
            await last_finished.wait()
        if database == "last":
            last_finished.set()
        return database

    mocker.patch.object(AsyncEvalService, "file", autospec=True, side_effect=result)
    result = await asyncio.wait_for(
        evaluate("test", "content", ["slow", "next", "last"], "q.xqy", concurrency=2),
        timeout=1,
    )
    assert list(result) == ["slow", "next", "last"]


@pytest.mark.usefixtures("_environment")
@pytest.mark.asyncio
async def test_concurrent_template_runs_a_repeated_database_once(mocker):
    evaluate = template("concurrent_eval.py")["evaluate"]
    calls = []

    async def result(_service, _code, *, database):
        calls.append(database)
        return database

    mocker.patch.object(AsyncEvalService, "file", autospec=True, side_effect=result)
    result = await evaluate("test", "content", ["a", "b", "a"], "q.xqy")
    assert sorted(calls) == ["a", "b"]
    assert result == {"a": "a", "b": "b"}


@pytest.mark.usefixtures("_environment")
@pytest.mark.asyncio
async def test_concurrent_template_rejects_invalid_concurrency():
    evaluate = template("concurrent_eval.py")["evaluate"]
    with pytest.raises(ValueError, match="positive"):
        await evaluate("test", "content", [], "query.xqy", concurrency=0)


@pytest.mark.usefixtures("_environment")
@pytest.mark.asyncio
async def test_export_template_keeps_binary_metadata_and_bounds_batches(
    mocker,
    tmp_path,
):
    export = template("export_documents.py")["export"]
    docs = {
        "/a.bin": Document.binary(
            "/a.bin",
            b"\x00\xff",
            metadata=Metadata(collections=["test"]),
        ),
        "/b.json": Document.json("/b.json", {"name": "b"}),
    }

    async def read(_service, uris, *, category):
        assert category == ["content", "metadata"]
        assert len(uris) <= 1
        return {uri: docs[uri] for uri in uris}

    mocker.patch.object(AsyncDocumentsService, "read", autospec=True, side_effect=read)
    target = tmp_path / "export"
    await export("test", "content", docs, str(target), batch_size=1)
    assert (target / "a.bin").read_bytes() == b"\x00\xff"
    assert "test" in (target / "a.metadata.json").read_text()
    assert "b" in (target / "b.json").read_text()


@pytest.mark.usefixtures("_environment")
@pytest.mark.asyncio
async def test_export_template_rejects_invalid_batch_size(tmp_path):
    export = template("export_documents.py")["export"]
    with pytest.raises(ValueError, match="positive"):
        await export("test", "content", [], str(tmp_path), batch_size=0)


@pytest.mark.usefixtures("_environment")
@pytest.mark.asyncio
async def test_export_template_writes_uri_without_leading_slash(mocker, tmp_path):
    export = template("export_documents.py")["export"]
    mock_documents_read(mocker)
    target = tmp_path / "export"
    await export("test", "content", ["dir/relative.json"], str(target))
    assert (target / "dir" / "relative.json").is_file()


@pytest.mark.usefixtures("_environment")
@pytest.mark.asyncio
@pytest.mark.parametrize("uri", ["/../escaped.json", "//tmp/escaped"])
async def test_export_template_rejects_uri_leaving_output(mocker, tmp_path, uri):
    export = template("export_documents.py")["export"]
    mock_documents_read(mocker)
    with pytest.raises(ValueError, match="outside the output directory"):
        await export("test", "content", [uri], str(tmp_path / "export"))
    assert not (tmp_path / "escaped.json").exists()
    assert not (tmp_path / "export").exists()


@pytest.mark.usefixtures("_environment")
@pytest.mark.asyncio
async def test_export_template_rejects_metadata_symlink_escape(mocker, tmp_path):
    export = template("export_documents.py")["export"]
    mock_documents_read(mocker, metadata=Metadata(collections=["test"]))
    target = tmp_path / "export"
    target.mkdir()
    victim = tmp_path / "victim"
    victim.write_text("keep")
    (target / "a.metadata.json").symlink_to(victim)
    with pytest.raises(ValueError, match="outside the output directory"):
        await export("test", "content", ["/a.json"], str(target))
    assert victim.read_text() == "keep"


def mock_documents_read(mocker, metadata=None):
    async def read(_service, uris, *, category):
        assert category == ["content", "metadata"]
        return {
            uri: Document.json(uri, {"uri": uri}, metadata=metadata) for uri in uris
        }

    mocker.patch.object(AsyncDocumentsService, "read", autospec=True, side_effect=read)


def test_bundled_skill_is_readable_from_the_installed_package():
    skill = files("mlclient").joinpath("resources", "skills", "mlclient")
    assert skill.joinpath("SKILL.md").is_file()
    assert (
        skill.joinpath("assets", "search_page.xqy")
        .read_text()
        .startswith("xquery version")
    )


@pytest.mark.usefixtures("_environment")
@pytest.mark.asyncio
async def test_uri_template_keeps_cursor_lookahead_and_fixed_forest_scope(mocker):
    pages = template("uri_pages.py")["uri_pages"]
    evaluate = mocker.patch.object(
        AsyncEvalService,
        "expression",
        side_effect=[["/a", "/b", "/c"], ["/c", "/d", "/e"], "/e"],
    )
    query = cts.collection_query("orders")
    async with MLClientManager("test").get_async_client("content") as ml:
        result = [
            batch
            async for batch in pages(
                ml,
                query,
                batch_size=2,
                forest_ids=[101, 102],
                database="Orders",
            )
        ]
    assert result == [["/a", "/b"], ["/c", "/d"], ["/e"]]
    assert evaluate.await_count == 3
    for call, cursor in zip(evaluate.call_args_list, ["", "/c", "/e"]):
        code, variables = call.args[0].compile()
        cursor_name = re.search(r"cts:uris\(\$(\w+)", code).group(1)
        assert variables[cursor_name] == cursor
        first, last = re.search(r"\[\$(\w+) to \$(\w+)\]", code).groups()
        assert int(variables[first]) == 1
        assert int(variables[last]) == 3
        assert "101" in variables.values()
        assert "102" in variables.values()
        assert call.kwargs == {"database": "Orders"}


@pytest.mark.usefixtures("_environment")
@pytest.mark.asyncio
async def test_uri_template_finishes_empty_scope_and_bounds_final_page(mocker):
    pages = template("uri_pages.py")["uri_pages"]
    evaluate = mocker.patch.object(AsyncEvalService, "expression", return_value=[])
    async with MLClientManager("test").get_async_client("content") as ml:
        assert [page async for page in pages(ml, cts.true_query())] == []
        evaluate.return_value = ["/a", "/b"]
        assert [
            page
            async for page in pages(
                ml,
                cts.true_query(),
                batch_size=2,
            )
        ] == [["/a", "/b"]]
    assert evaluate.await_count == 2


@pytest.mark.parametrize(
    "options",
    [{"batch_size": 0}, {"batch_size": True}, {"batch_size": "10"}, {"forest_ids": []}],
)
@pytest.mark.asyncio
async def test_uri_template_rejects_invalid_bounds_before_io(options):
    pages = template("uri_pages.py")["uri_pages"]
    with pytest.raises(ValueError, match="batch_size"):
        await pages(None, cts.true_query(), **options).__anext__()


@pytest.mark.asyncio
async def test_uri_template_requires_a_builder():
    pages = template("uri_pages.py")["uri_pages"]
    with pytest.raises(TypeError, match="builder"):
        await pages(None, "cts:true-query()").__anext__()


@pytest.mark.usefixtures("_environment")
@pytest.mark.parametrize("value", [123, ["/a", "/b", ""]])
@pytest.mark.asyncio
async def test_uri_template_rejects_bad_values_and_stalled_cursor(mocker, value):
    pages = template("uri_pages.py")["uri_pages"]
    mocker.patch.object(AsyncEvalService, "expression", return_value=value)
    async with MLClientManager("test").get_async_client("content") as ml:
        with pytest.raises((TypeError, ValueError)):
            await pages(ml, cts.true_query(), batch_size=2).__anext__()


@pytest.mark.usefixtures("_environment")
@pytest.mark.asyncio
async def test_uri_template_retains_successor_when_boundary_uri_disappears(mocker):
    pages = template("uri_pages.py")["uri_pages"]
    evaluate = mocker.patch.object(
        AsyncEvalService,
        "expression",
        side_effect=[["/a", "/b", "/c"], ["/d", "/e"]],
    )
    async with MLClientManager("test").get_async_client("content") as ml:
        result = [batch async for batch in pages(ml, cts.true_query(), batch_size=2)]
    assert result == [["/a", "/b"], ["/d", "/e"]]
    assert evaluate.await_count == 2
