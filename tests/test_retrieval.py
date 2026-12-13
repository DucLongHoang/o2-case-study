import pytest

from o2rag.config import Settings
from o2rag.data import store_to_chunk
from o2rag.models import Chunk
from o2rag.retrieval import Index, reciprocal_rank_fusion, tokenize

ZLICIN_EN = "What is the phone number of the O2 store in OC Metropole Zličín?"
ZLICIN_CS = "Jaké je telefonní číslo na prodejnu O2 v Metropoli Zličín?"


@pytest.fixture(scope="module")
def index(stores):
    return Index([store_to_chunk(s) for s in stores], Settings().embedding_model)


def chunk(store_id: str) -> Chunk:
    return Chunk(store_id=store_id, name=store_id, text="")


def test_tokenize_folds_case_and_diacritics():
    assert tokenize("Zličín") == tokenize("zlicin")


def test_rrf_prefers_documents_ranked_high_in_both_lists():
    a, b, c = chunk("a"), chunk("b"), chunk("c")
    fused = reciprocal_rank_fusion([[a, b], [c, b]])
    assert fused[0].store_id == "b"
    assert len(fused) == 3


def test_dense_finds_zlicin_in_english(index):
    assert index.dense(ZLICIN_EN, 5)[0].store_id == "734"


def test_dense_finds_zlicin_in_czech(index):
    assert index.dense(ZLICIN_CS, 5)[0].store_id == "734"


def test_bm25_finds_zlicin_by_exact_name(index):
    assert index.bm25("OC Metropole Zličín", 5)[0].store_id == "734"


def test_hybrid_returns_k_distinct_results(index):
    results = index.hybrid(ZLICIN_CS, 5)
    assert len({c.store_id for c in results}) == 5
