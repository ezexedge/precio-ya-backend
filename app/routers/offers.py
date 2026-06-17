from concurrent.futures import ThreadPoolExecutor

from fastapi import APIRouter, HTTPException

from app.schemas.product import OffersResponse
from app.services import cache, offers

router = APIRouter(prefix="/offers", tags=["offers"])


@router.get("/", response_model=OffersResponse)
def get_offers():
    # Si hay ofertas cacheadas y no pasaron 24hs, se devuelven directamente.
    cached = cache.get_cached_offers()
    if cached is not None:
        return cached

    try:
        scrapers = {
            "vea": offers.scrape_offers_from_vea,
            "jumbo": offers.scrape_offers_from_jumbo,
            "masonline": offers.scrape_offers_from_masonline,
        }
        with ThreadPoolExecutor(max_workers=len(scrapers)) as executor:
            futures = {key: executor.submit(fn) for key, fn in scrapers.items()}
            data = {key: future.result() for key, future in futures.items()}
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Error al scrapear ofertas: {e}")

    # Se guarda en Redis con TTL de 24hs para futuras consultas.
    cache.set_cached_offers(data)
    return data
