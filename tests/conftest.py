from pathlib import Path

import pytest

from o2rag.data import load_export
from o2rag.models import Store

SNAPSHOT = Path(__file__).parent.parent / "data" / "stores-snapshot.json"


@pytest.fixture(scope="session")
def stores() -> list[Store]:
    return load_export(SNAPSHOT).premises


def by_id(stores: list[Store], store_id: str) -> Store:
    return next(s for s in stores if s.id == store_id)
