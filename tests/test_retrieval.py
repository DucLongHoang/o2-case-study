from o2rag.models import Chunk
from o2rag.retrieval import reciprocal_rank_fusion, tokenize


def chunk(store_id: str) -> Chunk:
    return Chunk(store_id=store_id, name=store_id, text="")


def test_tokenize_folds_diacritics():
    assert tokenize("Zličín") == tokenize("zlicin")


def test_rrf_prefers_documents_ranked_high_in_both_lists():
    a, b, c = chunk("a"), chunk("b"), chunk("c")
    fused = reciprocal_rank_fusion([[a, b], [c, b]])
    assert fused[0].store_id == "b"
    assert len(fused) == 3
