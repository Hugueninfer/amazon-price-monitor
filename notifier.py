"""Alertas por e-mail (Gmail SMTP) e Telegram."""

from __future__ import annotations

import smtplib
from email.message import EmailMessage
import requests

from config import (
    EMAIL_TO,
    GMAIL_PASSWORD,
    GMAIL_USER,
    TELEGRAM_BOT_TOKEN,
    TELEGRAM_CHAT_ID,
)


def send_email(
    subject: str,
    body: str,
    *,
    to_addr: str | None = None,
) -> bool:
    """Envia e-mail via Gmail (SMTP SSL). Requer senha de app."""
    if not GMAIL_USER or not GMAIL_PASSWORD:
        return False
    recipient = to_addr or EMAIL_TO or GMAIL_USER
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = GMAIL_USER
    msg["To"] = recipient
    msg.set_content(body)

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(GMAIL_USER, GMAIL_PASSWORD)
            smtp.send_message(msg)
        return True
    except smtplib.SMTPException:
        return False


def send_telegram(text: str) -> bool:
    """Envia mensagem via Bot API do Telegram."""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return False
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    try:
        r = requests.post(
            url,
            json={
                "chat_id": TELEGRAM_CHAT_ID,
                "text": text,
                "disable_web_page_preview": False,
            },
            timeout=30,
        )
        return r.ok
    except requests.RequestException:
        return False


def notify_price_alert(
    product_name: str,
    product_url: str,
    current_price: float,
    target_price: float,
) -> None:
    """Dispara e-mail e Telegram com o mesmo conteúdo."""
    subject = f"[Amazon] Preço abaixo do alvo: {product_name[:60]}"
    body = (
        f"Produto: {product_name}\n"
        f"URL: {product_url}\n"
        f"Preço atual: R$ {current_price:.2f}\n"
        f"Seu alvo: R$ {target_price:.2f}\n"
    )
    send_email(subject, body)
    send_telegram(f"{subject}\n\n{body}")
