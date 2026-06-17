from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException

from app.services.scraper_base import (
    PRICE_RE,
    build_driver,
    scroll_to_load_all,
    safe_text,
    safe_attr,
)


def _extract_products(driver, price_selector: str) -> list[dict]:
    resultados = []
    cards = driver.find_elements(By.CLASS_NAME, "vtex-product-summary-2-x-container")

    for i in range(len(cards)):
        try:
            cards = driver.find_elements(
                By.CLASS_NAME, "vtex-product-summary-2-x-container"
            )
            if i >= len(cards):
                break
            product = cards[i]

            name = safe_text(product, By.CLASS_NAME, "vtex-product-summary-2-x-productBrand")
            image_url = safe_attr(product, By.TAG_NAME, "img", "src")

            price_text = safe_text(product, By.CLASS_NAME, price_selector)
            match = PRICE_RE.search(price_text)
            price = match.group(0) if match else price_text.strip()

            if not name and not price:
                continue

            resultados.append({"name": name, "price": price, "image_url": image_url})
        except StaleElementReferenceException:
            continue

    return resultados


def scrape_products_from_dia(query: str = "coca cola") -> list[dict]:
    driver = build_driver()
    try:
        driver.get(f"https://diaonline.supermercadosdia.com.ar/{query}")
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.ID, "gallery-layout-container"))
        )
        scroll_to_load_all(driver)
        return _extract_products(driver, "diaio-store-5-x-sellingPriceValue")
    except TimeoutException:
        return []
    finally:
        driver.quit()


def scrape_products_from_jumbo(query: str = "coca cola") -> list[dict]:
    driver = build_driver()
    try:
        driver.get(f"https://www.jumbo.com.ar/{query}")
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.ID, "gallery-layout-container"))
        )
        scroll_to_load_all(driver)
        return _extract_products(driver, "vtex-price-format-gallery")
    except TimeoutException:
        return []
    finally:
        driver.quit()


def scrape_products_from_masonline(query: str = "coca cola") -> list[dict]:
    driver = build_driver()
    try:
        driver.get(f"https://www.masonline.com.ar/{query}?_q={query}&map=ft")
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located(
                (By.CLASS_NAME, "valtech-gdn-search-result-0-x-galleryItem")
            )
        )
        scroll_to_load_all(driver)
        return _extract_products(driver, "valtech-gdn-dynamic-product-1-x-dynamicProductPrice")
    except TimeoutException:
        return []
    finally:
        driver.quit()
