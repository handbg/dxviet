import logging
import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)


def send_telegram_alert(message: str) -> None:
    if not settings.telegram_bot_token or not settings.telegram_chat_id:
        logger.warning("telegram not configured")
        return
    url = f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendMessage"
    try:
        httpx.post(url, json={"chat_id": settings.telegram_chat_id, "text": message}, timeout=10)
    except Exception as exc:
        logger.error("telegram alert failed: %s", exc)
