from collections.abc import AsyncIterator
from typing import TypedDict

from langchain_anthropic import ChatAnthropic
from langgraph.graph.state import CompiledStateGraph

from o2rag.models import Chunk
from o2rag.retrieval import Index

TIMEZONE = "Europe/Prague"

SYSTEM_PROMPT = "TODO"


class State(TypedDict, total=False):
    question: str
    chunks: list[Chunk]
    answer: str


def build_prompt(question: str, chunks: list[Chunk]) -> str:
    raise NotImplementedError


def build_graph(index: Index, llm: ChatAnthropic, k: int) -> CompiledStateGraph:
    raise NotImplementedError


async def stream_answer(graph: CompiledStateGraph, question: str) -> AsyncIterator[str]:
    raise NotImplementedError
    yield
