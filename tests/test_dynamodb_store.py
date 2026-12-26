
from unittest.mock import MagicMock

import pytest
from botocore.exceptions import ClientError

from src.telegram_bot.dynamodb_store import (
    register_update,
    claim_update,
    complete_update,
    mark_update_retryable,
)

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


def test_claim_new_update_succeeds():
    table = MagicMock()

    result = claim_update(
        table,
        update_id=100,
        owner_id="worker-a",
        now=1000,
        lease_seconds=60,
    )

    assert result is True

    item = table.put_item.call_args.kwargs["Item"]

    assert item["update_id"] == 100
    assert item["status"] == "PROCESSING"
    assert item["owner_id"] == "worker-a"
    assert item["lease_until"] == 1060
    assert item["attempts"] == 1


def test_claim_existing_unexpired_update_fails():
    table = MagicMock()

    table.put_item.side_effect = create_client_error(
        "ConditionalCheckFailedException"
    )
    table.update_item.side_effect = create_client_error(
        "ConditionalCheckFailedException"
    )

    result = claim_update(
        table,
        update_id=100,
        owner_id="worker-b",
        now=1020,
    )

    assert result is False


def test_claim_expired_update_succeeds():
    table = MagicMock()

    table.put_item.side_effect = create_client_error(
        "ConditionalCheckFailedException"
    )

    result = claim_update(
        table,
        update_id=100,
        owner_id="worker-b",
        now=1100,
    )

    assert result is True
    table.update_item.assert_called_once()

    condition = table.update_item.call_args.kwargs[
        "ConditionExpression"
    ]

    assert "lease_until <= :now" in condition


def test_claim_rejects_invalid_owner():
    table = MagicMock()

    with pytest.raises(ValueError):
        claim_update(table, 100, "", 1000)

    table.put_item.assert_not_called()


def test_complete_update_succeeds():
    table = MagicMock()

    result = complete_update(
        table,
        update_id=100,
        owner_id="worker-a",
        now=1050,
    )

    assert result is True
    table.update_item.assert_called_once()

    values = table.update_item.call_args.kwargs[
        "ExpressionAttributeValues"
    ]

    assert values[":completed"] == "COMPLETED"
    assert values[":owner"] == "worker-a"


def test_complete_update_rejects_wrong_owner():
    table = MagicMock()

    table.update_item.side_effect = create_client_error(
        "ConditionalCheckFailedException"
    )

    result = complete_update(
        table,
        update_id=100,
        owner_id="worker-b",
        now=1050,
    )

    assert result is False


def test_mark_update_retryable_succeeds():
    table = MagicMock()

    result = mark_update_retryable(
        table,
        update_id=100,
        owner_id="worker-a",
        now=1050,
    )

    assert result is True

    values = table.update_item.call_args.kwargs[
        "ExpressionAttributeValues"
    ]

    assert values[":retryable"] == "RETRYABLE"


def test_unexpected_error_during_claim_is_propagated():
    table = MagicMock()

    table.put_item.side_effect = create_client_error(
        "ProvisionedThroughputExceededException"
    )

    with pytest.raises(ClientError):
        claim_update(
            table,
            update_id=100,
            owner_id="worker-a",
            now=1000,
        )
