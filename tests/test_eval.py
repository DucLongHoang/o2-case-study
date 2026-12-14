import pytest

from rag.eval import GoldenItem, eval_answers, harder_items, hit_rate, mean_reciprocal_rank


def test_hit_rate_counts_misses():
    assert hit_rate([1, None, 3, None]) == 0.5


def test_mrr_counts_a_miss_as_zero():
    assert mean_reciprocal_rank([1, 2, None, 4]) == pytest.approx((1 + 0.5 + 0 + 0.25) / 4)


def test_eval_answers_scores_facts_and_refusals():
    items = [
        GoldenItem(question="phone", expected_store_id="1", expected_substrings=["257210978"]),
        GoldenItem(question="unknown", expected_store_id=None),
        GoldenItem(question="invented", expected_store_id=None),
    ]
    replies = {
        "phone": "It is +420 257 210 978.",
        "unknown": "I could not find that store.",
        "invented": "It is open 9:00-21:00.",
    }
    metrics, mistakes = eval_answers(replies.__getitem__, items)
    assert metrics["accuracy"] == 1.0
    assert metrics["refusal_rate"] == 0.5
    assert len(mistakes) == 1


def test_harder_items_have_no_accents_or_house_number(stores):
    palladium = next(item for item in harder_items(stores) if item.expected_store_id == "740")
    assert "namesti republiky, praha" in palladium.question
    assert "1078" not in palladium.question
