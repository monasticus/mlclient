"""Replace a collection on documents without rewriting their content."""

from mlclient import MLClient


def replace_collection(ml: MLClient, uris: str | list[str], old: str, new: str) -> None:
    """Move documents from one collection to another, keeping their other metadata."""
    ml.documents.patch_metadata(uris, delete_collections=old, add_collections=new)
