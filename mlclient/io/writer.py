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
            written path contains a symbolic link loop.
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
            If the document URI maps to a path outside ``output_path``, or a
            file it writes resolves outside it through a symbolic link, or the
            URI maps to the output directory itself. Nothing is written then.
        RuntimeError
            On Python versions before 3.13, if the output directory or a
            written path contains a symbolic link loop.
        """
        uri = cast("str", document.uri)
        doc_path = cls._document_path(uri, Path(output_path))
        metadata = document.metadata
        sidecar = (
            cls._metadata_sidecar(metadata, doc_path)
            if metadata.raw() is not None or metadata.given
            else None
        )
        written_paths = [doc_path.parent]
        if document.content_bytes is not None:
            written_paths.append(doc_path)
        if sidecar is not None:
            written_paths.append(sidecar[0])
        cls._reject_symlinks_leaving_output(uri, Path(output_path), written_paths)
        doc_path.parent.mkdir(parents=True, exist_ok=True)

        if document.content_bytes is not None:
            logger.fine("Writing data into file [%s]", doc_path)
            async with aiofiles.open(doc_path, mode="wb") as file:
                await file.write(document.content_bytes)

        if sidecar is not None:
            metadata_path, payload = sidecar
            logger.fine("Writing metadata into file [%s]", metadata_path)
            async with aiofiles.open(metadata_path, mode="wb") as file:
                await file.write(payload)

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
        inside it are allowed. Symbolic links below the output directory are
        checked separately, for the files actually written.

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
            If the path is outside the output directory (``..`` segments or a
            URI starting with ``//``) or is the output directory itself.
        RuntimeError
            On Python versions before 3.13, if the output directory path
            contains a symbolic link loop.
        """
        output_dir = output_path.resolve()
        doc_path = Path(os.path.normpath(output_dir / uri.removeprefix("/")))
        if doc_path == output_dir:
            msg = (
                f"Document URI [{uri}] does not name a file under the output "
                f"directory [{output_path}]"
            )
            raise ValueError(msg)
        if not doc_path.is_relative_to(output_dir):
            raise ValueError(cls._outside_output_message(uri, output_path))
        return doc_path

    @classmethod
    def _metadata_sidecar(
        cls,
        metadata: Metadata,
        doc_path: Path,
    ) -> tuple[Path, bytes]:
        """Choose the path and payload of a document's metadata sidecar.

        Prefers the raw payload when available to avoid a re-serialization
        round-trip, picking the sidecar suffix from its format. Falls back to a
        JSON serialization when the metadata was built from fields or has
        already been parsed.

        Parameters
        ----------
        metadata : Metadata
            The document's metadata.
        doc_path : Path
            The path of the document file the sidecar accompanies.

        Returns
        -------
        tuple[Path, bytes]
            The sidecar path and the bytes to write into it.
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
        return doc_path.with_suffix(suffix), payload

    @classmethod
    def _reject_symlinks_leaving_output(
        cls,
        uri: str,
        output_path: Path,
        written_paths: list[Path],
    ) -> None:
        """Reject a write whose paths lead outside the output directory.

        Each path is resolved through its existing symbolic links, so a linked
        directory on the way or a file that is itself a link counts where it
        points. Paths the write does not touch are not checked, so links there
        do not block it.

        Parameters
        ----------
        uri : str
            The document URI, for the error message.
        output_path : Path
            A path to the output directory.
        written_paths : list[Path]
            The directory that will be created and the files that will be
            written.

        Raises
        ------
        ValueError
            If any path resolves outside the output directory.
        RuntimeError
            On Python versions before 3.13, if a path contains a symbolic link
            loop.
        """
        output_dir = output_path.resolve()
        # ponytail: checked before writing, a symlink created meanwhile is missed
        if not all(path.resolve().is_relative_to(output_dir) for path in written_paths):
            raise ValueError(cls._outside_output_message(uri, output_path))

    @classmethod
    def _outside_output_message(
        cls,
        uri: str,
        output_path: Path,
    ) -> str:
        """Describe a document URI that maps outside the output directory."""
        return (
            f"Document URI [{uri}] maps to a path outside the output directory "
            f"[{output_path}]"
        )

    @classmethod
    def _is_xml(
        cls,
        raw: bytes | str,
    ) -> bool:
        """Tell whether a raw metadata payload is XML rather than JSON."""
        source = raw.decode("utf-8") if isinstance(raw, bytes) else raw
        return source.lstrip().startswith("<")
