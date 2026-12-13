import anthropic

from o2rag.models import Chunk
from o2rag.retrieval import Index

TIMEZONE = "Europe/Prague"

SYSTEM_PROMPT = "TODO"


def build_prompt(question: str, chunks: list[Chunk]) -> str:
    raise NotImplementedError


def answer(
    client: anthropic.Anthropic, index: Index, question: str, model: str, k: int
) -> tuple[str, list[Chunk]]:
    raise NotImplementedError
