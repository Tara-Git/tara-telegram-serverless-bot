import requests

from src.telegram_bot.config import get_bot_token


def send_telegram_message(
    chat_id: int,
    text: str,
) -> dict:
    if (
        not isinstance(chat_id, int)
        or isinstance(chat_id, bool)
    ):
        raise ValueError("Chat ID must be an integer.")

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Message text is required.")

    bot_token = get_bot_token()

    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"

    response = requests.post(
        url,
        json={
            "chat_id": chat_id,
            "text": text,
        },
        timeout=10,
    )

    response.raise_for_status()

    result = response.json()

    if not result.get("ok"):
        raise RuntimeError("Telegram API rejected the message.")

    return result
