from src.telegram_bot.commands import handle_command


def process_telegram_update(
    update: dict,
    game: dict | None = None,
) -> dict | None:
    if not isinstance(update, dict):
        return None

    message = update.get("message")

    if not isinstance(message, dict):
        return None

    chat = message.get("chat")

    if not isinstance(chat, dict):
        return None

    chat_id = chat.get("id")
    text = message.get("text")

    if not isinstance(chat_id, int) or isinstance(chat_id, bool):
        return None

    if not isinstance(text, str):
        return None

    text = text.strip()

    if not text.startswith("/"):
        return None

    response = handle_command(text, game)

    return {
        "chat_id": chat_id,
        "text": response,
    }
