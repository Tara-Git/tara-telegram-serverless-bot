
from unittest.mock import MagicMock

import pytest
from botocore.exceptions import ClientError

from src.telegram_bot.dynamodb_store import register_update


def create_client_error(code):
    return ClientError(
        {
            "Error": {
                "Code": code,
                "Message": "Test error",
            }
        },
        "PutItem",
    )


def test_register_new_update_returns_true():
    table = MagicMock()

    result = register_update(table, 123)

    assert result is True
    table.put_item.assert_called_once_with(
        Item={"update_id": 123},
        ConditionExpression="attribute_not_exists(update_id)",
    )


def test_register_duplicate_update_returns_false():
    table = MagicMock()
    table.put_item.side_effect = create_client_error(
        "ConditionalCheckFailedException"
    )

    result = register_update(table, 123)

    assert result is False


def test_register_update_rejects_negative_id():
    table = MagicMock()

    with pytest.raises(ValueError):
        register_update(table, -1)

    table.put_item.assert_not_called()


def test_register_update_rejects_string_id():
    table = MagicMock()

    with pytest.raises(ValueError):
        register_update(table, "123")

    table.put_item.assert_not_called()


def test_register_update_rejects_boolean_id():
    table = MagicMock()

    with pytest.raises(ValueError):
        register_update(table, True)

    table.put_item.assert_not_called()


def test_unexpected_dynamodb_error_is_propagated():
    table = MagicMock()
    table.put_item.side_effect = create_client_error(
        "ProvisionedThroughputExceededException"
    )

    with pytest.raises(ClientError):
        register_update(table, 123)
