"""Export known document URIs in bounded batches, including metadata sidecars."""

from __future__ import annotations

import asyncio
from collections.abc import Iterable
from itertools import islice

from mlclient import MLClientManager
from mlclient.io import DocumentsWriter


async def export(
    environment: str,
    connection: str,
    uris: Iterable[str],
    output: str,
    *,
    batch_size: int = 100,
) -> None:
    """Read and write bounded batches of documents and their metadata.

    Parameters
    ----------
    environment, connection : str
        Environment and content connection identifiers.
    uris : iterable of str
        Known document URIs. ``DocumentsWriter`` writes ``/dir/doc.xml`` and
        ``dir/doc.xml`` alike to ``output/dir/doc.xml``.
        Avoid extremely large documents in one batch.
    output : str
        Local export directory; existing corresponding files will be replaced.
    batch_size : int, default 100
        Maximum URIs per request.

    Returns
    -------
    None
        Writes documents and metadata sidecars.

    Raises
    ------
    ValueError
        If batch size is not positive, or a document or its metadata sidecar
        would be written outside the directory, symlinks included. Documents
        before it are already written.
    Exception
        If a read or file write fails.
    """
    if batch_size < 1:
        message = "batch_size must be positive"
        raise ValueError(message)
    pending = iter(uris)
    manager = await asyncio.to_thread(MLClientManager, environment)
    async with manager.get_async_client(connection) as ml:
        while batch := list(islice(pending, batch_size)):
            documents = await ml.documents.read(
                batch,
                category=["content", "metadata"],
            )
            await DocumentsWriter.write(documents.values(), output)
