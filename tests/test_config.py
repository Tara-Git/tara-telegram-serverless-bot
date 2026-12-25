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


from src.telegram_bot.config import get_webhook_secret


def test_get_webhook_secret_returns_value(monkeypatch):
    monkeypatch.setenv("TELEGRAM_WEBHOOK_SECRET", "test-secret")

    assert get_webhook_secret() == "test-secret"


def test_get_webhook_secret_strips_whitespace(monkeypatch):
    monkeypatch.setenv("TELEGRAM_WEBHOOK_SECRET", "  test-secret  ")

    assert get_webhook_secret() == "test-secret"


def test_get_webhook_secret_raises_when_missing(monkeypatch):
    monkeypatch.delenv("TELEGRAM_WEBHOOK_SECRET", raising=False)

    try:
        get_webhook_secret()
    except ValueError as error:
        assert "not set" in str(error)
    else:
        raise AssertionError("Expected ValueError")


def test_get_webhook_secret_raises_when_empty(monkeypatch):
    monkeypatch.setenv("TELEGRAM_WEBHOOK_SECRET", "   ")

    try:
        get_webhook_secret()
    except ValueError as error:
        assert "not set" in str(error)
    else:
        raise AssertionError("Expected ValueError")
