import re
import time

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.common.exceptions import (
    NoSuchElementException,
    StaleElementReferenceException,
)

PRICE_RE = re.compile(r"\$\s?[\d.]+,\d{2}")


def build_driver() -> webdriver.Chrome:
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,3000")
    return webdriver.Chrome(options=options)


def scroll_to_load_all(driver, pause: float = 0.6, max_scrolls: int = 25) -> None:
    last_height = driver.execute_script("return document.body.scrollHeight")
    for _ in range(max_scrolls):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(pause)
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            break
        last_height = new_height
    driver.execute_script("window.scrollTo(0, 0);")
    time.sleep(0.3)


def safe_text(product, by, selector: str) -> str:
    try:
        return product.find_element(by, selector).text
    except (NoSuchElementException, StaleElementReferenceException):
        return ""


def safe_attr(product, by, selector: str, attr: str) -> str:
    try:
        return product.find_element(by, selector).get_attribute(attr) or ""
    except (NoSuchElementException, StaleElementReferenceException):
        return ""
