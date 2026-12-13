import re
from collections.abc import Callable
from pathlib import Path

from pydantic import BaseModel

from o2rag.models import Chunk, Store


class GoldenItem(BaseModel):
    question: str
    expected_store_id: str | None
    expected_substrings: list[str] = []


def load_golden(path: Path) -> list[GoldenItem]:
    with open(path, encoding="utf-8") as file:
        return [GoldenItem.model_validate_json(line) for line in file if line.strip()]


def short_name(store: Store) -> str:
    first_part = store.name.split(",")[0]
    return re.sub(r"\s+\d[\w/]*$", "", first_part)


def template_items(stores: list[Store]) -> list[GoldenItem]:
    return [
        GoldenItem(
            question=f"Jaké je telefonní číslo na O2 {short_name(store)}, {store.address.city}?",
            expected_store_id=store.id,
            expected_substrings=[phone.number for phone in store.phones],
        )
        for store in stores
    ]


def hit_rate(ranks: list[int | None]) -> float:
    if not ranks:
        return 0.0

    return sum(1 for rank in ranks if rank is not None) / len(ranks)


def mean_reciprocal_rank(ranks: list[int | None]) -> float:
    if not ranks:
        return 0.0

    return sum(1 / rank for rank in ranks if rank is not None) / len(ranks)


def _rank_of(store_id: str, results: list[Chunk]) -> int | None:
    for i, chunk in enumerate(results):
        if chunk.store_id == store_id:
            return i + 1
    return None


def eval_retrieval(
    search: Callable[[str, int], list[Chunk]], items: list[GoldenItem], k: int
) -> dict[str, float]:
    ranks: list[int | None] = []

    for item in items:
        if item.expected_store_id is None:
            continue
        results = search(item.question, k)
        rank = _rank_of(item.expected_store_id, results)
        ranks.append(rank)

    return {
        "n": len(ranks),
        "hit_rate": hit_rate(ranks),
        "mean_reciprocal_rank": mean_reciprocal_rank(ranks),
    }


def eval_answers(answer: Callable[[str], str], items: list[GoldenItem]) -> dict[str, float]:
    raise NotImplementedError
