from unittest.mock import patch

from src.telegram_bot.application import handle_telegram_update


@patch("src.telegram_bot.application.send_telegram_message")
def test_handle_start_command(mock_send):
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


@patch("src.telegram_bot.application.send_telegram_message")
def test_handle_help_command(mock_send):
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


@patch("src.telegram_bot.application.send_telegram_message")
def test_invalid_update_does_not_send_message(mock_send):
    result = handle_telegram_update({"invalid": True})

    assert result is None
    mock_send.assert_not_called()


@patch("src.telegram_bot.application.send_telegram_message")
def test_normal_text_does_not_send_message(mock_send):
    update = {
        "message": {
            "chat": {"id": 12345},
            "text": "Hello",
        }
    }

    result = handle_telegram_update(update)

    assert result is None
    mock_send.assert_not_called()
