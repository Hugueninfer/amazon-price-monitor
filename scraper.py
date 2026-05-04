"""Extração de título e preço de páginas de produto da Amazon."""

from __future__ import annotations

import random
import re
import time
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent

from config import REQUEST_TIMEOUT_SECONDS, SCRAPER_MAX_DELAY_SECONDS, SCRAPER_MIN_DELAY_SECONDS

_UA = UserAgent()


def _random_delay() -> None:
    lo = min(SCRAPER_MIN_DELAY_SECONDS, SCRAPER_MAX_DELAY_SECONDS)
    hi = max(SCRAPER_MIN_DELAY_SECONDS, SCRAPER_MAX_DELAY_SECONDS)
    time.sleep(random.uniform(lo, hi))


def _headers() -> dict[str, str]:
    try:
        ua = _UA.random
    except Exception:
        ua = (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
    return {
        "User-Agent": ua,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    }


def _parse_price_text(text: str) -> float | None:
    if not text:
        return None
    # Remove símbolos e mantém dígitos, vírgula e ponto
    cleaned = re.sub(r"[^\d,.]", "", text.strip())
    if not cleaned:
        return None
    # Amazon BR costuma usar "1.234,56"
    if "," in cleaned and "." in cleaned:
        # Assume milhar com ponto e decimal com vírgula
        cleaned = cleaned.replace(".", "").replace(",", ".")
    elif "," in cleaned:
        parts = cleaned.split(",")
        if len(parts[-1]) == 2:
            cleaned = "".join(parts[:-1]) + "." + parts[-1]
        else:
            cleaned = cleaned.replace(",", ".")
    try:
        return float(cleaned)
    except ValueError:
        return None


def _extract_price(soup: BeautifulSoup) -> float | None:
    # Preço principal / oferta
    for sel in (
        "#priceblock_ourprice",
        "#priceblock_dealprice",
        "#corePrice_feature_div .a-price .a-offscreen",
        "span.a-price.aok-align-center .a-offscreen",
        "span.a-price-whole",
        "span[data-a-color='price'] .a-offscreen",
    ):
        node = soup.select_one(sel)
        if node:
            price = _parse_price_text(node.get_text(strip=True))
            if price is not None:
                return price

    # Fallback: qualquer .a-offscreen com R$
    for off in soup.select("span.a-offscreen"):
        t = off.get_text(strip=True)
        if "R$" in t or re.search(r"\d", t):
            price = _parse_price_text(t)
            if price is not None:
                return price
    return None


def _extract_title(soup: BeautifulSoup) -> str | None:
    meta = soup.select_one('meta[name="title"]')
    if meta and meta.get("content"):
        return meta["content"].strip()
    h1 = soup.select_one("#productTitle")
    if h1:
        return h1.get_text(strip=True)
    og = soup.select_one('meta[property="og:title"]')
    if og and og.get("content"):
        return og["content"].strip()
    return None


def fetch_product(url: str) -> tuple[str | None, float | None]:
    """
    Baixa a página do produto e retorna (título, preço).
    Retorna (None, None) em caso de falha ou bloqueio.
    """
    parsed = urlparse(url)
    if parsed.netloc and "amazon." not in parsed.netloc.lower():
        return None, None

    _random_delay()
    try:
        resp = requests.get(
            url,
            headers=_headers(),
            timeout=REQUEST_TIMEOUT_SECONDS,
            allow_redirects=True,
        )
    except requests.RequestException:
        return None, None

    if resp.status_code != 200:
        return None, None

    soup = BeautifulSoup(resp.text, "html.parser")
    low = resp.text.lower()
    # Bloqueio comum da Amazon para bots
    if (
        "enter the characters you see below" in low
        or "sorry, we just need to make sure you're not a robot" in low
    ):
        return None, None

    title = _extract_title(soup)
    price = _extract_price(soup)
    return title, price
