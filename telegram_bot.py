"""TitanTrade Telegram botu — mesaj gönderimi + webhook yardımcıları.

Uygulamanın KENDİ botudur (eski Python sinyal botunun token'ıyla alakasız).
Senkron httpx kullanır; async endpoint'lerden ``asyncio.to_thread`` ile çağrılır.
Hata fırlatmaz — başarısızsa loglar (bildirim kesintisi uygulamayı durdurmaz).
"""

from __future__ import annotations

import logging

import httpx

from config import get_settings

logger = logging.getLogger("nexustrade.telegram")


def _api_url(method: str) -> str:
    token = get_settings().telegram_bot_token
    return f"https://api.telegram.org/bot{token}/{method}"


def send_telegram(chat_id, text: str, parse_mode: str = "HTML") -> bool:
    """Bir Telegram sohbetine mesaj gönderir. Başarılıysa True; asla raise etmez."""
    settings = get_settings()
    if not settings.telegram_bot_token:
        logger.warning("TELEGRAM_BOT_TOKEN yok — mesaj gönderilmedi (chat=%s)", chat_id)
        return False
    try:
        resp = httpx.post(
            _api_url("sendMessage"),
            json={
                "chat_id": chat_id,
                "text": text,
                "parse_mode": parse_mode,
                "disable_web_page_preview": True,
            },
            timeout=15,
        )
        if resp.status_code == 200 and resp.json().get("ok"):
            return True
        logger.error("Telegram hatası %s: %s", resp.status_code, resp.text[:300])
        return False
    except Exception:  # noqa: BLE001 — bildirim hatası asla yukarı taşınmaz
        logger.exception("Telegram mesajı gönderilemedi (chat=%s)", chat_id)
        return False


def set_webhook(webhook_url: str) -> dict:
    """Telegram webhook'unu ayarlar (kurulum/elle çağrı için). Yanıtı döndürür."""
    settings = get_settings()
    payload = {"url": webhook_url, "allowed_updates": ["message"]}
    if settings.telegram_webhook_secret:
        payload["secret_token"] = settings.telegram_webhook_secret
    resp = httpx.post(_api_url("setWebhook"), json=payload, timeout=15)
    return resp.json()
