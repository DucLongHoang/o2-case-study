import pytest

from o2rag.geo import haversine_km, nearest_stores


def test_prague_to_brno_is_about_185_km():
    assert haversine_km(50.0755, 14.4378, 49.1951, 16.6068) == pytest.approx(185, abs=5)


def test_nearest_stores_excludes_the_store_itself(stores):
    nearest = nearest_stores(stores, "734", k=3)
    assert len(nearest) == 3
    assert "734" not in [s.id for s, _ in nearest]
    distances = [d for _, d in nearest]
    assert distances == sorted(distances)
