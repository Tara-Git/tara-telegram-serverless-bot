
from src.telegram_bot.telegram_handler import process_telegram_update
from src.telegram_bot.telegram_api import send_telegram_message
from src.telegram_bot.dynamodb_client import get_games_table
from src.telegram_bot.dynamodb_games import load_game, save_game


def handle_telegram_update(update: dict) -> dict | None:
    if not isinstance(update, dict):
        return None

    message = update.get("message")

    if not isinstance(message, dict):
        return None

    chat = message.get("chat")

    if not isinstance(chat, dict):
        return None

    chat_id = chat.get("id")

    if not isinstance(chat_id, int) or isinstance(chat_id, bool):
        return None

    table = get_games_table()
    game = load_game(table, chat_id)

    response = process_telegram_update(update, game)

    if response is None:
        return None

    updated_game = response["game"]

    if updated_game is None:
        # The setup was rejected or the game was explicitly cleared.
        # Do not overwrite an existing game on an invalid transition.
        if game is not None and game.get("status") == "setup":
            save_game(table, chat_id, game)
    elif updated_game != game:
        save_game(table, chat_id, updated_game)

    result = send_telegram_message(
        chat_id=response["chat_id"],
        text=response["text"],
    )

    return {
        "chat_id": response["chat_id"],
        "text": response["text"],
        "telegram_result": result,
    }
