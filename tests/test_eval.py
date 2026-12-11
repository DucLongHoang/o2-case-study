import pytest

from o2rag.eval import hit_rate, mean_reciprocal_rank


def test_hit_rate_counts_misses():
    assert hit_rate([1, None, 3, None]) == 0.5


def test_mrr_counts_a_miss_as_zero():
    assert mean_reciprocal_rank([1, 2, None, 4]) == pytest.approx((1 + 0.5 + 0 + 0.25) / 4)
