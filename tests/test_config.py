import pytest
import requests
from unittest.mock import patch, Mock

from src.telegram_bot.telegram_api import send_telegram_message


@patch("src.telegram_bot.telegram_api.requests.post")
@patch("src.telegram_bot.telegram_api.get_bot_token")
def test_send_telegram_message_success(mock_token, mock_post):
    mock_token.return_value = "fake-token"

    mock_response = Mock()
    mock_response.json.return_value = {
        "ok": True,
        "result": {"message_id": 100},
    }
    mock_post.return_value = mock_response

    result = send_telegram_message(12345, "Hello")

    assert result["ok"] is True

    mock_post.assert_called_once_with(
        "https://api.telegram.org/botfake-token/sendMessage",
        json={"chat_id": 12345, "text": "Hello"},
        timeout=10,
    )


def test_send_message_rejects_invalid_chat_id():
    with pytest.raises(ValueError):
        send_telegram_message("12345", "Hello")


def test_send_message_rejects_empty_text():
    with pytest.raises(ValueError):
        send_telegram_message(12345, "  ")


@patch("src.telegram_bot.telegram_api.requests.post")
@patch("src.telegram_bot.telegram_api.get_bot_token")
def test_send_message_handles_http_error(mock_token, mock_post):
    mock_token.return_value = "fake-token"
    mock_post.return_value.raise_for_status.side_effect = (
        requests.exceptions.HTTPError("HTTP error")
    )

    with pytest.raises(requests.exceptions.HTTPError):
        send_telegram_message(12345, "Hello")


@patch("src.telegram_bot.telegram_api.requests.post")
@patch("src.telegram_bot.telegram_api.get_bot_token")
def test_send_message_handles_telegram_rejection(mock_token, mock_post):
    mock_token.return_value = "fake-token"

    mock_response = Mock()
    mock_response.json.return_value = {
        "ok": False,
        "description": "Chat not found",
    }
    mock_post.return_value = mock_response

    with pytest.raises(RuntimeError):
        send_telegram_message(12345, "Hello")


@patch("src.telegram_bot.telegram_api.get_bot_token")
def test_send_message_does_not_send_without_token(mock_token):
    mock_token.side_effect = ValueError("Token is missing")

    with pytest.raises(ValueError):
        send_telegram_message(12345, "Hello")
