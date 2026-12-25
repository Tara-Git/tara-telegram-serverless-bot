import pytest
from unittest.mock import patch, Mock

from src.telegram_bot.telegram_api import send_telegram_message


@patch("src.telegram_bot.telegram_api.requests.post")
def test_send_telegram_message_success(mock_post):
    mock_response = Mock()
    mock_response.json.return_value = {
        "ok": True,
        "result": {"message_id": 100},
    }

    mock_post.return_value = mock_response

    result = send_telegram_message(
        "fake-token",
        12345,
        "Hello",
    )

    assert result["ok"] is True

    mock_post.assert_called_once_with(
        "https://api.telegram.org/botfake-token/sendMessage",
        json={
            "chat_id": 12345,
            "text": "Hello",
        },
        timeout=10,
    )


def test_send_message_rejects_empty_token():
    with pytest.raises(ValueError):
        send_telegram_message("", 12345, "Hello")


def test_send_message_rejects_invalid_chat_id():
    with pytest.raises(ValueError):
        send_telegram_message("fake-token", "12345", "Hello")


def test_send_message_rejects_empty_text():
    with pytest.raises(ValueError):
        send_telegram_message("fake-token", 12345, "  ")


@patch("src.telegram_bot.telegram_api.requests.post")
def test_send_message_handles_http_error(mock_post):
    mock_post.return_value.raise_for_status.side_effect = (
        requests_error()
    )

    with pytest.raises(Exception):
        send_telegram_message("fake-token", 12345, "Hello")


def requests_error():
    import requests
    return requests.exceptions.HTTPError("HTTP error")


@patch("src.telegram_bot.telegram_api.requests.post")
def test_send_message_handles_telegram_rejection(mock_post):
    mock_response = Mock()
    mock_response.json.return_value = {
        "ok": False,
        "description": "Chat not found",
    }

    mock_post.return_value = mock_response

    with pytest.raises(RuntimeError):
        send_telegram_message("fake-token", 12345, "Hello")
