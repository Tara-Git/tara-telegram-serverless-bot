
import json
from unittest.mock import patch, MagicMock

from src.telegram_bot.lambda_handler import lambda_handler


TEST_SECRET = "test-webhook-secret"


def create_event(body, headers=None):
    if headers is None:
        headers = {
            "x-telegram-bot-api-secret-token": TEST_SECRET
        }

    return {"headers": headers, "body": body}


def test_valid_update_is_processed():
    event = create_event(json.dumps({"update_id": 123}))

    with (
        patch(
            "src.telegram_bot.lambda_handler.get_webhook_secret",
            return_value=TEST_SECRET,
        ),
        patch(
            "src.telegram_bot.lambda_handler.get_dynamodb_table",
            return_value=MagicMock(),
        ),
        patch(
            "src.telegram_bot.lambda_handler.register_update",
            return_value=True,
        ) as mock_register,
        patch(
            "src.telegram_bot.lambda_handler.handle_telegram_update"
        ) as mock_handler,
    ):
        response = lambda_handler(event, None)

    assert response["statusCode"] == 200
    assert json.loads(response["body"])["duplicate"] is False
    mock_register.assert_called_once()
    mock_handler.assert_called_once_with({"update_id": 123})


def test_duplicate_update_is_not_processed():
    event = create_event(json.dumps({"update_id": 123}))

    with (
        patch(
            "src.telegram_bot.lambda_handler.get_webhook_secret",
            return_value=TEST_SECRET,
        ),
        patch(
            "src.telegram_bot.lambda_handler.get_dynamodb_table",
            return_value=MagicMock(),
        ),
        patch(
            "src.telegram_bot.lambda_handler.register_update",
            return_value=False,
        ),
        patch(
            "src.telegram_bot.lambda_handler.handle_telegram_update"
        ) as mock_handler,
    ):
        response = lambda_handler(event, None)

    assert response["statusCode"] == 200
    assert json.loads(response["body"])["duplicate"] is True
    mock_handler.assert_not_called()


def test_storage_error_returns_503():
    event = create_event(json.dumps({"update_id": 123}))

    with (
        patch(
            "src.telegram_bot.lambda_handler.get_webhook_secret",
            return_value=TEST_SECRET,
        ),
        patch(
            "src.telegram_bot.lambda_handler.get_dynamodb_table",
            side_effect=RuntimeError("Database unavailable."),
        ),
        patch(
            "src.telegram_bot.lambda_handler.handle_telegram_update"
        ) as mock_handler,
    ):
        response = lambda_handler(event, None)

    assert response["statusCode"] == 503
    mock_handler.assert_not_called()


def test_invalid_update_id_returns_400():
    event = create_event(json.dumps({"update_id": True}))

    with (
        patch(
            "src.telegram_bot.lambda_handler.get_webhook_secret",
            return_value=TEST_SECRET,
        ),
        patch(
            "src.telegram_bot.lambda_handler.get_dynamodb_table"
        ) as mock_table,
    ):
        response = lambda_handler(event, None)

    assert response["statusCode"] == 400
    mock_table.assert_not_called()


def test_missing_secret_returns_403():
    event = create_event(
        json.dumps({"update_id": 123}),
        headers={},
    )

    with patch(
        "src.telegram_bot.lambda_handler.get_webhook_secret",
        return_value=TEST_SECRET,
    ):
        response = lambda_handler(event, None)

    assert response["statusCode"] == 403


def test_missing_server_secret_returns_503():
    event = create_event(json.dumps({"update_id": 123}))

    with patch(
        "src.telegram_bot.lambda_handler.get_webhook_secret",
        side_effect=ValueError("Secret missing."),
    ):
        response = lambda_handler(event, None)

    assert response["statusCode"] == 503


def test_invalid_json_returns_400():
    event = create_event("not-json")

    with patch(
        "src.telegram_bot.lambda_handler.get_webhook_secret",
        return_value=TEST_SECRET,
    ):
        response = lambda_handler(event, None)

    assert response["statusCode"] == 400


def test_non_dict_update_returns_400():
    event = create_event(json.dumps([1, 2, 3]))

    with patch(
        "src.telegram_bot.lambda_handler.get_webhook_secret",
        return_value=TEST_SECRET,
    ):
        response = lambda_handler(event, None)

    assert response["statusCode"] == 400


def test_invalid_event_returns_400():
    response = lambda_handler(None, None)

    assert response["statusCode"] == 400


def test_uppercase_secret_header_is_accepted():
    event = create_event(
        json.dumps({"update_id": 789}),
        headers={
            "X-Telegram-Bot-Api-Secret-Token": TEST_SECRET
        },
    )

    with (
        patch(
            "src.telegram_bot.lambda_handler.get_webhook_secret",
            return_value=TEST_SECRET,
        ),
        patch(
            "src.telegram_bot.lambda_handler.get_dynamodb_table",
            return_value=MagicMock(),
        ),
        patch(
            "src.telegram_bot.lambda_handler.register_update",
            return_value=True,
        ),
        patch(
            "src.telegram_bot.lambda_handler.handle_telegram_update"
        ),
    ):
        response = lambda_handler(event, None)

    assert response["statusCode"] == 200
