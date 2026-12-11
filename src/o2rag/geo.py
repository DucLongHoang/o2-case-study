from o2rag.models import Store

EARTH_RADIUS_KM = 6371.0


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    raise NotImplementedError


def nearest_stores(stores: list[Store], store_id: str, k: int = 3) -> list[tuple[Store, float]]:
    raise NotImplementedError
