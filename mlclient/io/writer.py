"""The ML Documents Writer module.

It exports a class serializing Documents into files:
    * DocumentsWriter
        A class serializing Documents into files.
"""

from __future__ import annotations

import os
from collections.abc import Iterable
from pathlib import Path
from typing import cast

import aiofiles

from mlclient._logging import get_logger
from mlclient.models.documents import Document, Metadata

logger = get_logger(__name__)


class DocumentsWriter:
    """A class serializing Documents into files."""

    _JSON_METADATA_SUFFIX = ".metadata.json"
    _XML_METADATA_SUFFIX = ".metadata.xml"

    @classmethod
    async def write(
        cls,
        documents: Iterable[Document],
        output_path: str | Path,
    ) -> None:
        """Write documents to files under a path.

        Each document is written to ``output_path`` joined with its URI, without
        the URI's leading ``/`` when present: ``/dir/doc.xml`` and ``dir/doc.xml``
        are both written to ``<output_path>/dir/doc.xml``. When a document carries
        metadata, a ``.metadata.json`` or ``.metadata.xml`` sidecar is written
        alongside it - the suffix matches the format of the metadata payload so a
        round-trip through DocumentsLoader preserves it. DocumentsLoader loads
        both URI forms back as ``/dir/doc.xml``.

        Parameters
        ----------
        documents : Iterable[Document]
            The documents to write.
        output_path : str | Path
            A path to the output directory.

        Raises
        ------
        ValueError
            If a document URI maps to a path outside ``output_path``, also
            through a symbolic link, or to the output directory itself.
            Documents before it are already written.
        RuntimeError
            On Python versions before 3.13, if the output directory or a
            document path contains a symbolic link loop.
        """
        for document in documents:
            await cls.write_document(document, output_path)

    @classmethod
    async def write_document(
        cls,
        document: Document,
        output_path: str | Path,
    ) -> None:
        """Write a single document to a file under a path.

        The file path is ``output_path`` joined with the document URI, without
        the URI's leading ``/`` when present. For content-bearing documents
        writes the content body and, when present, a metadata sidecar. For
        metadata-only documents (``MetadataDocument``, whose ``content_bytes``
        is None) writes the sidecar without a content file.

        Parameters
        ----------
        document : Document
            The document to write.
        output_path : str | Path
            A path to the output directory.

        Raises
        ------
        ValueError
            If the document URI maps to a path outside ``output_path``, also
            through a symbolic link, or to the output directory itself. Nothing
            is written then.
        RuntimeError
            On Python versions before 3.13, if the output directory or the
            document path contains a symbolic link loop.
        """
        doc_path = cls._document_path(cast("str", document.uri), Path(output_path))
        doc_path.parent.mkdir(parents=True, exist_ok=True)

        if document.content_bytes is not None:
            logger.fine("Writing data into file [%s]", doc_path)
            async with aiofiles.open(doc_path, mode="wb") as file:
                await file.write(document.content_bytes)

        if document.metadata is not None:
            await cls._write_metadata(document.metadata, doc_path)

    @classmethod
    def _document_path(
        cls,
        uri: str,
        output_path: Path,
    ) -> Path:
        """Map a document URI to a file path under the output directory.

        Strips one leading ``/`` from the URI and joins the rest with the output
        directory. Resolves the output directory first, preserving the meaning
        of symbolic links followed by ``..``. URI segments are then normalized
        lexically against that absolute directory, so ``..`` segments that stay
        inside it are allowed. Finally the document file and both possible
        metadata sidecars are resolved through existing symbolic links, which
        must lead inside the output directory too.

        Parameters
        ----------
        uri : str
            The document URI.
        output_path : Path
            A path to the output directory.

        Returns
        -------
        Path
            The normalized path of the document file.

        Raises
        ------
        ValueError
            If the path is outside the output directory (``..`` segments, a
            URI starting with ``//`` or a symbolic link leading outside) or is
            the output directory itself.
        RuntimeError
            On Python versions before 3.13, if the output directory or the
            document path contains a symbolic link loop.
        """
        output_dir = output_path.resolve()
        doc_path = Path(os.path.normpath(output_dir / uri.removeprefix("/")))
        if doc_path == output_dir:
            msg = (
                f"Document URI [{uri}] does not name a file under the output "
                f"directory [{output_path}]"
            )
            raise ValueError(msg)
        written_paths = (
            doc_path,
            doc_path.with_suffix(cls._JSON_METADATA_SUFFIX),
            doc_path.with_suffix(cls._XML_METADATA_SUFFIX),
        )
        # ponytail: checked before writing, a symlink created meanwhile is missed
        if not all(path.resolve().is_relative_to(output_dir) for path in written_paths):
            msg = (
                f"Document URI [{uri}] maps to a path outside the output directory "
                f"[{output_path}]"
            )
            raise ValueError(msg)
        return doc_path

    @classmethod
    async def _write_metadata(
        cls,
        metadata: Metadata,
        doc_path: Path,
    ) -> None:
        """Write a document's metadata sidecar next to its content file.

        Prefers the raw payload when available to avoid a re-serialization
        round-trip, picking the sidecar suffix from its format. Falls back to a
        JSON serialization when the metadata was built from fields or has
        already been parsed.
        """
        raw = metadata.raw()
        if raw is not None:
            payload = raw if isinstance(raw, bytes) else raw.encode("utf-8")
            suffix = (
                cls._XML_METADATA_SUFFIX
                if cls._is_xml(raw)
                else cls._JSON_METADATA_SUFFIX
            )
        else:
            payload = metadata.to_json_string().encode("utf-8")
            suffix = cls._JSON_METADATA_SUFFIX

        metadata_path = doc_path.with_suffix(suffix)
        logger.fine("Writing metadata into file [%s]", metadata_path)
        async with aiofiles.open(metadata_path, mode="wb") as file:
            await file.write(payload)

    @classmethod
    def _is_xml(
        cls,
        raw: bytes | str,
    ) -> bool:
        """Tell whether a raw metadata payload is XML rather than JSON."""
        source = raw.decode("utf-8") if isinstance(raw, bytes) else raw
        return source.lstrip().startswith("<")
