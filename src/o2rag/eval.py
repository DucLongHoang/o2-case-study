from collections.abc import Callable
from pathlib import Path

from langgraph.graph.state import CompiledStateGraph
from pydantic import BaseModel

from o2rag.models import Chunk, Store


class GoldenItem(BaseModel):
    question: str
    expected_store_id: str | None
    expected_substrings: list[str] = []


def load_golden(path: Path) -> list[GoldenItem]:
    raise NotImplementedError


def template_items(stores: list[Store], n: int, seed: int = 0) -> list[GoldenItem]:
    raise NotImplementedError


def hit_rate(ranks: list[int | None]) -> float:
    raise NotImplementedError


def mean_reciprocal_rank(ranks: list[int | None]) -> float:
    raise NotImplementedError


def eval_retrieval(
    search: Callable[[str, int], list[Chunk]], items: list[GoldenItem], k: int
) -> dict[str, float]:
    raise NotImplementedError


async def eval_answers(graph: CompiledStateGraph, items: list[GoldenItem]) -> dict[str, float]:
    raise NotImplementedError
