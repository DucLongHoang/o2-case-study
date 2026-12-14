import re
from collections.abc import Callable
from pathlib import Path

from pydantic import BaseModel

from rag.models import Chunk, Store
from rag.retrieval import normalize

PHONE_OR_TIME = re.compile(r"\d{3} ?\d{3} ?\d{3}|\d{1,2}:\d{2}")


class GoldenItem(BaseModel):
    question: str
    expected_store_id: str | None
    expected_substrings: list[str] = []


def load_golden(path: Path) -> list[GoldenItem]:
    with open(path, encoding="utf-8") as file:
        return [GoldenItem.model_validate_json(line) for line in file if line.strip()]


def without_house_number(text: str) -> str:
    return re.sub(r"\s+\d[\w/]*$", "", text)


def short_name(store: Store) -> str:
    return without_house_number(store.name.split(",")[0])


def template_items(stores: list[Store]) -> list[GoldenItem]:
    return [
        GoldenItem(
            question=f"Jaké je telefonní číslo na O2 {short_name(store)}, {store.address.city}?",
            expected_store_id=store.id,
            expected_substrings=[phone.number for phone in store.phones],
        )
        for store in stores
    ]


def harder_items(stores: list[Store]) -> list[GoldenItem]:
    items = []
    for store in stores:
        street = without_house_number(store.address.street)
        question = (
            f"Dobrý den, hledám obchod na {street}, {store.address.city}. "
            "Dejte mi prosím kontakt, jak email tak telefon"
        )
        items.append(
            GoldenItem(
                question=normalize(question),
                expected_store_id=store.id,
                expected_substrings=[phone.number for phone in store.phones],
            )
        )
    return items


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


def is_correct(item: GoldenItem, text: str) -> bool:
    if not item.expected_substrings:
        return PHONE_OR_TIME.search(text) is None

    compact_text = text.replace(" ", "").lower()
    return all(
        expected.replace(" ", "").lower() in compact_text for expected in item.expected_substrings
    )


def eval_answers(
    answer: Callable[[str], str], items: list[GoldenItem]
) -> tuple[dict[str, float], list[str]]:
    answered: list[bool] = []
    refused: list[bool] = []
    mistakes: list[str] = []

    for item in items:
        text = answer(item.question)
        correct = is_correct(item, text)
        if item.expected_substrings:
            answered.append(correct)
        else:
            refused.append(correct)
        if not correct:
            mistakes.append(f"{item.question} -> {text}")

    metrics = {
        "n_answerable": len(answered),
        "accuracy": sum(answered) / len(answered) if answered else 0.0,
        "n_unanswerable": len(refused),
        "refusal_rate": sum(refused) / len(refused) if refused else 0.0,
    }
    return metrics, mistakes


if __name__ == "__main__":
    import anthropic

    from rag.config import Settings
    from rag.data import load_export, store_to_chunk
    from rag.rag import answer
    from rag.retrieval import Index

    settings = Settings()
    stores = load_export(settings.data_path).premises
    index = Index([store_to_chunk(store) for store in stores], settings.embedding_model)
    client = anthropic.Anthropic()
    items = template_items(stores) + load_golden(Path("data/golden_manual.jsonl"))
    items += harder_items(stores)

    for name, search in [("bm25", index.bm25), ("dense", index.dense), ("hybrid", index.hybrid)]:
        print(name, eval_retrieval(search, items, settings.top_k))

    metrics, mistakes = eval_answers(
        lambda question: answer(client, index, question, settings.llm_model, settings.top_k)[0],
        items,
    )
    print("answers", metrics)
    for mistake in mistakes:
        print("WRONG:", mistake)
