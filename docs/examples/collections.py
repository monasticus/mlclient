"""Replace a collection on one document without rewriting its content."""

from mlclient import MLClient
from mlclient.models import Metadata, MetadataDocument


def replace_collection(ml: MLClient, uri: str, old: str, new: str) -> bool:
    """Read and update collections in one transaction; return whether it changed."""
    if not new or not new.strip():
        raise ValueError("New collection must not be blank")
    with ml.transaction() as transaction:
        document = ml.documents.read(uri, category="collections", **transaction)
        collections = document.metadata.collections
        if old == new or old not in collections:
            return False
        replaced = [new if name == old else name for name in collections]
        update = MetadataDocument(uri, Metadata(collections=replaced))
        ml.documents.write(update, **transaction)
        return True
