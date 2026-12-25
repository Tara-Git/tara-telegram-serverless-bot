import requests


def send_telegram_message(
    bot_token: str,
    chat_id: int,
    text: str,
) -> dict:
    if not isinstance(bot_token, str) or not bot_token.strip():
        raise ValueError("Bot token is required.")

    if (
        not isinstance(chat_id, int)
        or isinstance(chat_id, bool)
    ):
        raise ValueError("Chat ID must be an integer.")

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Message text is required.")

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
