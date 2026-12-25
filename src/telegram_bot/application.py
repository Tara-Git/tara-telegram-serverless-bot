from src.telegram_bot.telegram_handler import process_telegram_update
from src.telegram_bot.telegram_api import send_telegram_message


def handle_telegram_update(
    update: dict,
    game: dict | None = None,
) -> dict | None:
    response = process_telegram_update(update, game)

    if response is None:
        return None

    result = send_telegram_message(
        chat_id=response["chat_id"],
        text=response["text"],
    )

    return {
        "chat_id": response["chat_id"],
        "text": response["text"],
        "telegram_result": result,
    }
