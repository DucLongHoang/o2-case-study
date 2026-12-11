from pathlib import Path

from o2rag.models import Chunk, Store, StoreExport


def load_export(path: Path) -> StoreExport:
    raise NotImplementedError


def format_hours(store: Store) -> str:
    raise NotImplementedError


def store_to_chunk(store: Store) -> Chunk:
    raise NotImplementedError
