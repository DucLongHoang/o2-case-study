from o2rag.models import Chunk

RRF_K = 60


def tokenize(text: str) -> list[str]:
    raise NotImplementedError


def reciprocal_rank_fusion(rankings: list[list[Chunk]]) -> list[Chunk]:
    raise NotImplementedError


class Index:
    def __init__(self, chunks: list[Chunk], embedding_model: str) -> None:
        raise NotImplementedError

    def bm25(self, query: str, k: int) -> list[Chunk]:
        raise NotImplementedError

    def dense(self, query: str, k: int) -> list[Chunk]:
        raise NotImplementedError

    def hybrid(self, query: str, k: int) -> list[Chunk]:
        raise NotImplementedError
