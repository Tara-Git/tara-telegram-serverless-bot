
from unittest.mock import patch

from src.telegram_bot.application import handle_telegram_update


@patch("src.telegram_bot.application.get_games_table")
@patch("src.telegram_bot.application.load_game")
@patch("src.telegram_bot.application.save_game")
@patch("src.telegram_bot.application.send_telegram_message")
def test_handle_start_command(
    mock_send,
    mock_save,
    mock_load,
    mock_table,
):
    mock_load.return_value = None
    mock_send.return_value = {
        "ok": True,
        "result": {"message_id": 100},
    }

    update = {
        "message": {
            "chat": {"id": 12345},
            "text": "/start",
        }
    }

    result = handle_telegram_update(update)

    assert result["chat_id"] == 12345
    assert "خوش آمدید" in result["text"]
    assert result["telegram_result"]["ok"] is True

    mock_send.assert_called_once_with(
        chat_id=12345,
        text=result["text"],
    )

    mock_save.assert_not_called()


@patch("src.telegram_bot.application.get_games_table")
@patch("src.telegram_bot.application.load_game")
@patch("src.telegram_bot.application.save_game")
@patch("src.telegram_bot.application.send_telegram_message")
def test_handle_help_command(
    mock_send,
    mock_save,
    mock_load,
    mock_table,
):
    mock_load.return_value = None
    mock_send.return_value = {"ok": True}

    update = {
        "message": {
            "chat": {"id": 12345},
            "text": "/help",
        }
    }

    result = handle_telegram_update(update)

    assert result["chat_id"] == 12345
    assert "/stop" in result["text"]
    mock_send.assert_called_once()


@patch("src.telegram_bot.application.get_games_table")
@patch("src.telegram_bot.application.load_game")
@patch("src.telegram_bot.application.save_game")
@patch("src.telegram_bot.application.send_telegram_message")
def test_invalid_update_does_not_send_message(
    mock_send,
    mock_save,
    mock_load,
    mock_table,
):
    result = handle_telegram_update({"invalid": True})

    assert result is None
    mock_send.assert_not_called()
    mock_load.assert_not_called()


@patch("src.telegram_bot.application.get_games_table")
@patch("src.telegram_bot.application.load_game")
@patch("src.telegram_bot.application.save_game")
@patch("src.telegram_bot.application.send_telegram_message")
def test_normal_text_does_not_send_message(
    mock_send,
    mock_save,
    mock_load,
    mock_table,
):
    mock_load.return_value = None

    update = {
        "message": {
            "chat": {"id": 12345},
            "text": "Hello",
        }
    }

    result = handle_telegram_update(update)

    assert result is None
    mock_send.assert_not_called()
    mock_save.assert_not_called()


@patch("src.telegram_bot.application.get_games_table")
@patch("src.telegram_bot.application.load_game")
@patch("src.telegram_bot.application.save_game")
@patch("src.telegram_bot.application.send_telegram_message")
def test_newgame_is_saved(
    mock_send,
    mock_save,
    mock_load,
    mock_table,
):
    mock_load.return_value = None
    mock_send.return_value = {"ok": True}

    update = {
        "message": {
            "chat": {"id": 12345},
            "from": {"id": 777},
            "text": "/newgame",
        }
    }

    result = handle_telegram_update(update)

    assert result is not None
    assert "نام بازیکنان" in result["text"]

    mock_save.assert_called_once()

    saved_chat_id = mock_save.call_args.args[1]
    saved_game = mock_save.call_args.args[2]

    assert saved_chat_id == 12345
    assert saved_game["status"] == "setup"
    assert saved_game["owner_id"] == 777
