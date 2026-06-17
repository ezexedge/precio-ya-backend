from concurrent.futures import ThreadPoolExecutor

from fastapi import APIRouter, HTTPException, Query

from app.schemas.product import ProductsResponse
from app.services import products

router = APIRouter(prefix="/products", tags=["scrape"])


@router.get("/", response_model=ProductsResponse)
def get_products(productName: str = Query(..., min_length=1, description="Nombre del producto a buscar")):
    try:
        with ThreadPoolExecutor() as executor:
            future_jumbo = executor.submit(products.scrape_products_from_jumbo, productName)
            future_dia = executor.submit(products.scrape_products_from_dia, productName)
            future_masonline = executor.submit(products.scrape_products_from_masonline, productName)

            jumbo = future_jumbo.result()
            dia = future_dia.result()
            masonline = future_masonline.result()

        return {"jumbo": jumbo, "dia": dia, "masonline": masonline}
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Error al scrapear: {e}")