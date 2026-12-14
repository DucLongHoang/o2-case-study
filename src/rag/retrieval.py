import re
import unicodedata
from collections import defaultdict

import numpy as np
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

from rag.models import Chunk

RRF_K = 60


def normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text.lower())
    return "".join(char for char in decomposed if not unicodedata.combining(char))


def tokenize(text: str) -> list[str]:
    return re.findall(r"\w+", normalize(text))


def reciprocal_rank_fusion(rankings: list[list[Chunk]]) -> list[Chunk]:
    score_by_store_id: defaultdict[str, float] = defaultdict(float)
    chunk_by_store_id: dict[str, Chunk] = {}
    for ranking in rankings:
        for rank, chunk in enumerate(ranking, start=1):
            score_by_store_id[chunk.store_id] += 1 / (RRF_K + rank)
            chunk_by_store_id[chunk.store_id] = chunk
    best_first = sorted(score_by_store_id, key=score_by_store_id.__getitem__, reverse=True)
    return [chunk_by_store_id[store_id] for store_id in best_first]


class Index:
    def __init__(self, chunks: list[Chunk], model_name: str) -> None:
        self.chunks = chunks
        self.model = SentenceTransformer(model_name)
        self.embeddings = self.model.encode(
            [f"passage: {normalize(chunk.text)}" for chunk in chunks], normalize_embeddings=True
        )
        self.bm25_index = BM25Okapi([tokenize(chunk.text) for chunk in chunks])

    def dense(self, query: str, k: int) -> list[Chunk]:
        query_vector = self.model.encode(f"query: {normalize(query)}", normalize_embeddings=True)
        return self._top(self.embeddings @ query_vector, k)

    def bm25(self, query: str, k: int) -> list[Chunk]:
        return self._top(self.bm25_index.get_scores(tokenize(query)), k)

    def hybrid(self, query: str, k: int) -> list[Chunk]:
        store_count = len(self.chunks)
        fused = reciprocal_rank_fusion(
            [self.dense(query, store_count), self.bm25(query, store_count)]
        )
        return fused[:k]

    def _top(self, scores: np.ndarray, k: int) -> list[Chunk]:
        best_first = np.argsort(scores)[::-1][:k]
        return [self.chunks[i] for i in best_first]
