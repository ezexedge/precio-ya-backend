import json
import os

import redis

# Clave donde se guarda el JSON de ofertas.
OFFERS_KEY = "offers:data"

# 24 horas en segundos. Redis borra la clave automaticamente al vencer.
TTL_SECONDS = 24 * 60 * 60

_client: redis.Redis | None = None


def get_client() -> redis.Redis:
    """Devuelve un cliente Redis singleton creado a partir de REDIS_URL."""
    global _client
    if _client is None:
        url = os.getenv("REDIS_URL")
        if not url:
            raise RuntimeError("REDIS_URL no esta definido en el entorno")
        _client = redis.from_url(url, decode_responses=True)
    return _client


def get_cached_offers() -> dict | None:
    """Devuelve las ofertas cacheadas si la clave existe, sino None."""
    raw = get_client().get(OFFERS_KEY)
    if raw is None:
        return None
    try:
        return json.loads(raw)
    except (ValueError, TypeError):
        return None


def set_cached_offers(data: dict) -> None:
    """Guarda el JSON de ofertas con un TTL de 24hs."""
    payload = json.dumps(data, ensure_ascii=False)
    get_client().set(OFFERS_KEY, payload, ex=TTL_SECONDS)
