import pytest

from src.telegram_bot.config import get_bot_token


def test_get_bot_token_returns_value(monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "test-token")

    assert get_bot_token() == "test-token"


def test_get_bot_token_strips_whitespace(monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "  test-token  ")

    assert get_bot_token() == "test-token"


def test_get_bot_token_raises_when_missing(monkeypatch):
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)

    with pytest.raises(ValueError):
        get_bot_token()


def test_get_bot_token_raises_when_empty(monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "   ")

    with pytest.raises(ValueError):
        get_bot_token()
