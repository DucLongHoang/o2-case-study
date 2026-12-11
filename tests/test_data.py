from conftest import by_id

from o2rag.data import store_to_chunk


def test_zlicin_chunk_has_phone_and_hours(stores):
    text = store_to_chunk(by_id(stores, "734")).text
    assert "257210978" in text.replace(" ", "")
    assert "9:00" in text and "21:00" in text


def test_brandys_chunk_mentions_the_closed_saturday(stores):
    text = store_to_chunk(by_id(stores, "800")).text.lower()
    assert "zavřeno" in text or "closed" in text


def test_every_store_chunks(stores):
    assert all(store_to_chunk(s).text for s in stores)
