from __future__ import annotations

import json
import logging
from pathlib import Path

import pytest

from mlclient.io import DocumentsLoader, DocumentsWriter
from mlclient.models import Document, Metadata


@pytest.mark.asyncio
async def test_write_document_content(tmp_path):
    doc = Document.create("/dir/doc-1.xml", "<root><child>data</child></root>")

    await DocumentsWriter.write_document(doc, str(tmp_path))

    written = tmp_path / "dir/doc-1.xml"
    assert written.read_bytes() == b"<root><child>data</child></root>"


@pytest.mark.asyncio
async def test_write_document_writes_json_content(tmp_path):
    doc = Document.create("/dir/doc-2.json", {"name": "Smith"})

    await DocumentsWriter.write_document(doc, str(tmp_path))

    written = tmp_path / "dir/doc-2.json"
    assert json.loads(written.read_text()) == {"name": "Smith"}


@pytest.mark.asyncio
async def test_write_document_with_raw_json_metadata(tmp_path):
    metadata = Metadata(raw=b'{"collections": ["some-collection"]}')
    doc = Document.create("/dir/doc-1.xml", "<root/>", metadata=metadata)

    await DocumentsWriter.write_document(doc, str(tmp_path))

    sidecar = tmp_path / "dir/doc-1.metadata.json"
    assert sidecar.exists()
    assert json.loads(sidecar.read_text()) == {"collections": ["some-collection"]}
    assert not (tmp_path / "dir/doc-1.metadata.xml").exists()


@pytest.mark.asyncio
async def test_write_document_with_raw_xml_metadata(tmp_path):
    raw = (
        b'<rapi:metadata xmlns:rapi="http://marklogic.com/rest-api">'
        b"<rapi:collections><rapi:collection>some-collection</rapi:collection>"
        b"</rapi:collections></rapi:metadata>"
    )
    metadata = Metadata(raw=raw)
    doc = Document.create("/dir/doc-1.xml", "<root/>", metadata=metadata)

    await DocumentsWriter.write_document(doc, str(tmp_path))

    sidecar = tmp_path / "dir/doc-1.metadata.xml"
    assert sidecar.read_bytes() == raw
    assert not (tmp_path / "dir/doc-1.metadata.json").exists()


@pytest.mark.asyncio
async def test_write_document_serializes_field_built_metadata_as_json(tmp_path):
    metadata = Metadata(collections=["some-collection"])
    doc = Document.create("/dir/doc-1.xml", "<root/>", metadata=metadata)

    await DocumentsWriter.write_document(doc, str(tmp_path))

    sidecar = tmp_path / "dir/doc-1.metadata.json"
    assert json.loads(sidecar.read_text())["collections"] == ["some-collection"]


@pytest.mark.asyncio
async def test_write_metadata_only_document_skips_content_file(tmp_path):
    metadata = Metadata(collections=["some-collection"])
    doc = Document.metadata_update("/dir/doc-1.xml", metadata)

    await DocumentsWriter.write_document(doc, str(tmp_path))

    assert not (tmp_path / "dir/doc-1.xml").exists()
    assert (tmp_path / "dir/doc-1.metadata.json").exists()


@pytest.mark.asyncio
async def test_write_documents(tmp_path):
    docs = [
        Document.create("/dir/doc-1.xml", "<root/>"),
        Document.create("/dir/doc-2.json", {"name": "Smith"}),
    ]

    await DocumentsWriter.write(docs, str(tmp_path))

    assert (tmp_path / "dir/doc-1.xml").exists()
    assert (tmp_path / "dir/doc-2.json").exists()


@pytest.mark.asyncio
async def test_write_document_creates_missing_directories(tmp_path):
    doc = Document.create("/deeply/nested/dir/doc-1.xml", "<root/>")

    await DocumentsWriter.write_document(doc, str(tmp_path))

    assert (tmp_path / "deeply/nested/dir/doc-1.xml").exists()


@pytest.mark.asyncio
async def test_io_honors_an_application_fine_method(tmp_path, monkeypatch):
    messages = []

    def fine(logger, message, *args, **_kwargs):
        if logger.name.startswith("mlclient.io."):
            messages.append(message % args)

    monkeypatch.setattr(logging.Logger, "fine", fine)
    document = Document.create(
        "/document.xml",
        "<root/>",
        metadata=Metadata(collections=["fine-test"]),
    )

    await DocumentsWriter.write_document(document, tmp_path)
    loaded = list(DocumentsLoader.load(str(tmp_path / "document.xml")))

    assert len(loaded) == 1
    assert messages == [
        f"Writing data into file [{tmp_path / 'document.xml'}]",
        f"Writing metadata into file [{tmp_path / 'document.metadata.json'}]",
        f"Document [{tmp_path / 'document.xml'}] loaded with metadata "
        f"[{tmp_path / 'document.metadata.json'}]",
    ]


@pytest.mark.asyncio
async def test_write_document_with_relative_uri_keeps_its_first_character(tmp_path):
    doc = Document.create("catalog-item/doc-1.xml", "<root/>")

    await DocumentsWriter.write_document(doc, str(tmp_path))

    assert (tmp_path / "catalog-item/doc-1.xml").read_bytes() == b"<root/>"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "uri",
    [
        "/../outside.xml",
        "../outside.xml",
        "/dir/../../outside.xml",
        "//outside.xml",
    ],
)
async def test_write_document_rejects_uri_escaping_output_directory(tmp_path, uri):
    output_path = tmp_path / "output"
    doc = Document.create(uri, "<root/>")

    with pytest.raises(ValueError, match="outside the output directory") as error:
        await DocumentsWriter.write_document(doc, output_path)

    assert str(error.value) == (
        f"Document URI [{uri}] maps to a path outside the output directory "
        f"[{output_path}]"
    )
    assert list(tmp_path.iterdir()) == []


@pytest.mark.asyncio
@pytest.mark.parametrize("uri", ["/", "/dir/.."])
async def test_write_document_rejects_uri_mapping_to_output_directory(tmp_path, uri):
    doc = Document.create(uri, "<root/>")

    with pytest.raises(ValueError, match="does not name a file") as error:
        await DocumentsWriter.write_document(doc, tmp_path)

    assert str(error.value) == (
        f"Document URI [{uri}] does not name a file under the output directory "
        f"[{tmp_path}]"
    )


@pytest.mark.asyncio
async def test_write_document_allows_dot_segments_staying_inside(tmp_path):
    doc = Document.create("/dir/../doc-1.xml", "<root/>")

    await DocumentsWriter.write_document(doc, tmp_path)

    assert (tmp_path / "doc-1.xml").read_bytes() == b"<root/>"


@pytest.mark.asyncio
@pytest.mark.parametrize("output_path", ["out", "out/"])
async def test_written_documents_load_back_with_the_same_uris(
    tmp_path,
    monkeypatch,
    output_path,
):
    monkeypatch.chdir(tmp_path)
    docs = [
        Document.create("/about/doc-1.xml", "<root/>"),
        Document.create("/dir/doc-2.json", {"name": "Smith"}),
    ]

    await DocumentsWriter.write(docs, output_path)
    loaded = DocumentsLoader.load(output_path)

    assert sorted(doc.uri for doc in loaded) == ["/about/doc-1.xml", "/dir/doc-2.json"]


@pytest.mark.asyncio
@pytest.mark.parametrize("uri", ["../victim.xml", "/../victim.xml"])
@pytest.mark.parametrize(
    ("output_path", "victim_path"),
    [
        (".", "../victim.xml"),
        (Path(), "../victim.xml"),
        ("out/..", "../victim.xml"),
        ("..", "../../victim.xml"),
    ],
)
async def test_relative_output_directory_rejects_parent_escape_before_writing(
    tmp_path,
    monkeypatch,
    output_path,
    victim_path,
    uri,
):
    working_directory = tmp_path / "work" / "inside"
    (working_directory / "out").mkdir(parents=True)
    monkeypatch.chdir(working_directory)
    victim = working_directory / victim_path
    victim.write_bytes(b"KEEP")
    metadata_path = victim.with_suffix(".metadata.json")
    doc = Document.xml(uri, "<changed/>", metadata=Metadata(collections=["export"]))

    with pytest.raises(ValueError, match="outside the output directory") as error:
        await DocumentsWriter.write_document(doc, output_path)

    assert str(error.value) == (
        f"Document URI [{uri}] maps to a path outside the output directory "
        f"[{output_path}]"
    )
    assert victim.read_bytes() == b"KEEP"
    assert not metadata_path.exists()


@pytest.mark.asyncio
async def test_writer_and_loader_preserve_output_directory_with_symlink_and_parent(
    tmp_path,
    monkeypatch,
):
    actual_directory = tmp_path / "actual" / "child"
    actual_directory.mkdir(parents=True)
    (tmp_path / "link").symlink_to(actual_directory, target_is_directory=True)
    monkeypatch.chdir(tmp_path)
    doc = Document.binary(
        "/nested/data.bin",
        b"\x00\xff",
        metadata=Metadata(collections=["export"]),
    )

    await DocumentsWriter.write_document(doc, "link/../export")

    written = tmp_path / "actual" / "export" / "nested" / "data.bin"
    assert written.read_bytes() == b"\x00\xff"
    assert written.with_suffix(".metadata.json").is_file()
    assert not (tmp_path / "export").exists()
    loaded = list(DocumentsLoader.load("link/../export"))
    assert len(loaded) == 1
    assert loaded[0].uri == "/nested/data.bin"
    assert loaded[0].content_bytes == b"\x00\xff"
    assert loaded[0].metadata.collections() == ["export"]


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("link", "uri"),
    [
        ("link", "/link/new/doc-1.xml"),
        ("doc-1.xml", "/doc-1.xml"),
        ("doc-1.metadata.json", "/doc-1.xml"),
    ],
)
async def test_write_document_rejects_symlink_leaving_output_directory(
    tmp_path,
    link,
    uri,
):
    output_path = tmp_path / "out"
    output_path.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    victim = outside / "victim.xml"
    victim.write_bytes(b"KEEP")
    link_target = outside if link == "link" else victim
    (output_path / link).symlink_to(link_target)
    doc = Document.xml(uri, "<changed/>", metadata=Metadata(collections=["export"]))

    with pytest.raises(ValueError, match="outside the output directory") as error:
        await DocumentsWriter.write_document(doc, output_path)

    assert str(error.value) == (
        f"Document URI [{uri}] maps to a path outside the output directory "
        f"[{output_path}]"
    )
    assert sorted(path.name for path in outside.iterdir()) == ["victim.xml"]
    assert victim.read_bytes() == b"KEEP"


@pytest.mark.asyncio
async def test_write_document_follows_symlink_staying_inside_output_directory(
    tmp_path,
):
    output_path = tmp_path / "out"
    (output_path / "real").mkdir(parents=True)
    (output_path / "alias").symlink_to(output_path / "real")
    doc = Document.create("/alias/doc-1.xml", "<root/>")

    await DocumentsWriter.write_document(doc, output_path)

    assert (output_path / "real" / "doc-1.xml").read_bytes() == b"<root/>"


@pytest.mark.asyncio
async def test_write_document_into_symlinked_output_directory(tmp_path):
    (tmp_path / "real").mkdir()
    (tmp_path / "out").symlink_to(tmp_path / "real")
    doc = Document.create("/dir/doc-1.xml", "<root/>")

    await DocumentsWriter.write_document(doc, tmp_path / "out")

    assert (tmp_path / "real" / "dir" / "doc-1.xml").read_bytes() == b"<root/>"


XML_METADATA = b'<rapi:metadata xmlns:rapi="http://marklogic.com/rest-api"/>'


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("unused_link", "doc", "expected_files"),
    [
        (
            "doc-1.metadata.xml",
            Document.xml("/doc-1.xml", "<root/>"),
            ["doc-1.xml"],
        ),
        (
            "doc-1.metadata.xml",
            Document.xml("/doc-1.xml", "<root/>", metadata=Metadata(collections=[])),
            ["doc-1.metadata.json", "doc-1.xml"],
        ),
        (
            "doc-1.metadata.json",
            Document.xml("/doc-1.xml", "<root/>", metadata=Metadata(raw=XML_METADATA)),
            ["doc-1.metadata.xml", "doc-1.xml"],
        ),
        (
            "doc-1.xml",
            Document.metadata_update("/doc-1.xml", Metadata(collections=[])),
            ["doc-1.metadata.json"],
        ),
    ],
)
async def test_write_document_ignores_symlink_at_path_it_does_not_write(
    tmp_path,
    unused_link,
    doc,
    expected_files,
):
    output_path = tmp_path / "out"
    output_path.mkdir()
    victim = tmp_path / "victim.xml"
    victim.write_bytes(b"KEEP")
    (output_path / unused_link).symlink_to(victim)

    await DocumentsWriter.write_document(doc, output_path)

    written_files = [path for path in output_path.iterdir() if not path.is_symlink()]
    assert sorted(path.name for path in written_files) == expected_files
    assert victim.read_bytes() == b"KEEP"
