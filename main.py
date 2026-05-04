"""Monitor de preços Amazon: agendamento, scraping, SQLite e alertas."""

from __future__ import annotations

import json
import logging
import os
import sys
import time
from pathlib import Path

import schedule

from config import CHECK_INTERVAL_HOURS, PRODUCTS_JSON, PROJECT_ROOT
from database import get_last_price, init_db, save_price
from notifier import notify_price_alert
from scraper import fetch_product

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


def load_products(path: Path | None = None) -> list[dict]:
    p = path or PRODUCTS_JSON
    if not p.exists():
        logger.error("Arquivo não encontrado: %s", p)
        return []
    with open(p, encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        logger.error("products.json deve ser uma lista de objetos.")
        return []
    return data


def should_alert(
    current: float,
    target: float,
    last_recorded: float | None,
) -> bool:
    """Alerta ao atingir ou ficar abaixo do alvo vindo de cima (evita spam)."""
    if current > target:
        return False
    if last_recorded is None:
        return True
    return last_recorded > target


def check_all_products() -> None:
    products = load_products()
    if not products:
        return

    init_db()

    for item in products:
        name = item.get("name", "Produto")
        url = item.get("url", "").strip()
        try:
            target_price = float(item["target_price"])
        except (KeyError, TypeError, ValueError):
            logger.warning("Item sem target_price válido, ignorando: %s", item)
            continue

        if not url or "amazon." not in url.lower():
            logger.warning("URL inválida ou não Amazon, ignorando: %s", name)
            continue

        last_before = get_last_price(url)
        title, price = fetch_product(url)

        record_title = title or name
        save_price(url, record_title, price)

        if price is None:
            logger.warning("Não foi possível obter preço: %s", url)
            continue

        logger.info(
            "Verificado: %s — R$ %.2f (alvo R$ %.2f)",
            name[:50],
            price,
            target_price,
        )

        if should_alert(price, target_price, last_before):
            logger.info("Disparando alertas para: %s", name)
            notify_price_alert(name, url, price, target_price)


def schedule_jobs() -> None:
    check_all_products()

    hours = CHECK_INTERVAL_HOURS
    if hours <= 0:
        hours = 1.0

    if hours >= 1:
        schedule.every(hours).hours.do(check_all_products)
        logger.info("Verificações agendadas a cada %.2f hora(s).", hours)
    else:
        minutes = max(1, int(hours * 60))
        schedule.every(minutes).minutes.do(check_all_products)
        logger.info("Verificações agendadas a cada %s minuto(s).", minutes)


def main() -> None:
    try:
        os.chdir(PROJECT_ROOT)
    except OSError:
        logger.warning("Não foi possível usar o diretório do projeto: %s", PROJECT_ROOT)

    schedule_jobs()
    while True:
        schedule.run_pending()
        time.sleep(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("Encerrando.")
        sys.exit(0)
