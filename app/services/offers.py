import re

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException

from app.services.scraper_base import (
    build_driver,
    scroll_to_load_all,
    safe_text,
    safe_attr,
)

OFFER_PRICE_RE = re.compile(r"\$\s?[\d.]+(?:,\d+)?")

_BRAND_CLASS = "vtex-product-summary-2-x-productBrandName"
_NAME_CLASS = "vtex-product-summary-2-x-productBrand"


def _price(text: str) -> str | None:
    m = OFFER_PRICE_RE.search(text)
    return m.group(0) if m else (text.strip() or None)


def _extract_offers(driver, offer_class, regular_class, discount_classes) -> list[dict]:
    resultados = []
    seen = set()
    cards = driver.find_elements(By.CLASS_NAME, "vtex-product-summary-2-x-container")

    for i in range(len(cards)):
        try:
            cards = driver.find_elements(
                By.CLASS_NAME, "vtex-product-summary-2-x-container"
            )
            if i >= len(cards):
                break
            card = cards[i]

            name = safe_text(card, By.CLASS_NAME, _NAME_CLASS).strip()
            brand = safe_text(card, By.CLASS_NAME, _BRAND_CLASS).strip()
            image_url = safe_attr(card, By.TAG_NAME, "img", "src")

            offer_price = _price(safe_text(card, By.CLASS_NAME, offer_class))
            regular_price = _price(safe_text(card, By.CLASS_NAME, regular_class))

            discount = None
            for cls in discount_classes:
                discount = safe_text(card, By.CLASS_NAME, cls).strip()
                if discount:
                    break

            if regular_price:
                price, price_offer = regular_price, offer_price
            else:
                price, price_offer = offer_price, None

            if not name and not price:
                continue

            key = (name, price, price_offer)
            if key in seen:
                continue
            seen.add(key)

            resultados.append({
                "name": name,
                "brand": brand or None,
                "image_url": image_url or None,
                "price": price,
                "price_offer": price_offer,
                "discount": discount or None,
            })
        except StaleElementReferenceException:
            continue

    return resultados


def scrape_offers_from_vea() -> list[dict]:
    driver = build_driver()
    try:
        driver.get("https://www.vea.com.ar/")
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located(
                (By.CLASS_NAME, "vtex-product-summary-2-x-container")
            )
        )
        scroll_to_load_all(driver)
        return _extract_offers(
            driver,
            offer_class="veaargentina-store-theme-1dCOMij_MzTzZOCohX1K7w",
            regular_class="veaargentina-store-theme-2t-mVsKNpKjmCAEM_AMCQH",
            discount_classes=["veaargentina-store-theme-SpFtPOZlANEkxX04GqL31"],
        )
    except TimeoutException:
        return []
    finally:
        driver.quit()


def _extract_masonline_offers(driver) -> list[dict]:
    resultados = []
    seen = set()
    cards = driver.find_elements(By.CLASS_NAME, "vtex-product-summary-2-x-container")

    for i in range(len(cards)):
        try:
            cards = driver.find_elements(
                By.CLASS_NAME, "vtex-product-summary-2-x-container"
            )
            if i >= len(cards):
                break
            card = cards[i]

            name = safe_text(card, By.CLASS_NAME, _NAME_CLASS).strip()
            image_url = safe_attr(card, By.TAG_NAME, "img", "src")

            offer_price = _price(
                safe_text(
                    card,
                    By.CLASS_NAME,
                    "valtech-gdn-dynamic-product-1-x-dynamicProductPrice--price-plp-card",
                )
            )
            regular_price = _price(
                safe_text(
                    card,
                    By.CLASS_NAME,
                    "valtech-gdn-dynamic-product-1-x-weighableListPrice--price-plp-card",
                )
            )
            discount = safe_text(
                card,
                By.CLASS_NAME,
                "valtech-gdn-dynamic-product-1-x-weighableSavingsPercentage--price-plp-card",
            ).strip()

            if regular_price:
                price, price_offer = regular_price, offer_price
            else:
                price, price_offer = offer_price, None

            if not name and not price:
                continue

            key = (name, price, price_offer)
            if key in seen:
                continue
            seen.add(key)

            resultados.append({
                "name": name,
                "brand": None,
                "image_url": image_url or None,
                "price": price,
                "price_offer": price_offer,
                "discount": discount or None,
            })
        except StaleElementReferenceException:
            continue

    return resultados


def scrape_offers_from_masonline() -> list[dict]:
    driver = build_driver()
    try:
        driver.get("https://www.masonline.com.ar/3195?map=productClusterIds")
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located(
                (By.CLASS_NAME, "vtex-product-summary-2-x-container")
            )
        )
        scroll_to_load_all(driver)
        return _extract_masonline_offers(driver)
    except TimeoutException:
        return []
    finally:
        driver.quit()


def scrape_offers_from_jumbo() -> list[dict]:
    driver = build_driver()
    try:
        driver.get(
            "https://www.jumbo.com.ar/55707?map=productClusterIds&evento=jumboofertas"
        )
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.ID, "gallery-layout-container"))
        )
        scroll_to_load_all(driver)
        return _extract_offers(
            driver,
            offer_class="jumboargentinaio-store-theme-1dCOMij_MzTzZOCohX1K7w",
            regular_class="jumboargentinaio-store-theme-2t-mVsKNpKjmCAEM_AMCQH",
            discount_classes=[
                "jumboargentinaio-store-theme-3Hc7_vKK9au6dX_Su4b0Ae",
                "jumboargentinaio-store-theme-MnHW0PCgcT3ih2-RUT-t_",
            ],
        )
    except TimeoutException:
        return []
    finally:
        driver.quit()
