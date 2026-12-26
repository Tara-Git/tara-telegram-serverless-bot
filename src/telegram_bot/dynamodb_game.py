
import json

from botocore.exceptions import ClientError


def load_game(table, chat_id: int) -> dict | None:
    if (
        not isinstance(chat_id, int)
        or isinstance(chat_id, bool)
    ):
        raise ValueError("chat_id must be an integer.")

    try:
        response = table.get_item(
            Key={"chat_id": chat_id}
        )
    except ClientError:
        raise

    item = response.get("Item")

    if item is None:
        return None

    game_data = item.get("game")

    if not isinstance(game_data, str):
        raise ValueError("Stored game data is invalid.")

    game = json.loads(game_data)

    if not isinstance(game, dict):
        raise ValueError("Stored game must be a dictionary.")

    return game


def save_game(table, chat_id: int, game: dict) -> None:
    if (
        not isinstance(chat_id, int)
        or isinstance(chat_id, bool)
    ):
        raise ValueError("chat_id must be an integer.")

    if not isinstance(game, dict):
        raise ValueError("game must be a dictionary.")

    game_data = json.dumps(
        game,
        ensure_ascii=False,
        separators=(",", ":"),
    )

    try:
        table.put_item(
            Item={
                "chat_id": chat_id,
                "game": game_data,
            }
        )
    except ClientError:
        raise
