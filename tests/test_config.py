
def test_get_dynamodb_table_name_returns_value(monkeypatch):
    from src.telegram_bot.config import get_dynamodb_table_name

    monkeypatch.setenv("DYNAMODB_TABLE_NAME", "ProcessedUpdates")

    assert get_dynamodb_table_name() == "ProcessedUpdates"


def test_get_dynamodb_table_name_strips_whitespace(monkeypatch):
    from src.telegram_bot.config import get_dynamodb_table_name

    monkeypatch.setenv("DYNAMODB_TABLE_NAME", "  ProcessedUpdates  ")

    assert get_dynamodb_table_name() == "ProcessedUpdates"


def test_get_dynamodb_table_name_raises_when_missing(monkeypatch):
    from src.telegram_bot.config import get_dynamodb_table_name

    monkeypatch.delenv("DYNAMODB_TABLE_NAME", raising=False)

    import pytest

    with pytest.raises(ValueError):
        get_dynamodb_table_name()


def test_get_dynamodb_table_name_raises_when_empty(monkeypatch):
    from src.telegram_bot.config import get_dynamodb_table_name

    monkeypatch.setenv("DYNAMODB_TABLE_NAME", " ")

    import pytest

    with pytest.raises(ValueError):
        get_dynamodb_table_name()
