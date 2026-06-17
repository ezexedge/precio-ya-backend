# app/schemas/product.py
from pydantic import BaseModel

class Product(BaseModel):
    name: str
    price: str
    image_url: str | None = None
    href: str = "www.google.com"

class ProductsResponse(BaseModel):
    jumbo: list[Product]
    dia: list[Product]
    masonline: list[Product]


class Offer(BaseModel):
    name: str
    brand: str | None = None
    image_url: str | None = None
    price: str | None = None          # Precio regular (sin oferta)
    price_offer: str | None = None    # Precio con descuento aplicado
    discount: str | None = None       # Ej: "-47%"
    href: str = "www.google.com"


class OffersResponse(BaseModel):
    vea: list[Offer]
    jumbo: list[Offer]
    masonline: list[Offer]
