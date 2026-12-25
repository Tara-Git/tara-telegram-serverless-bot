
import json
from unittest.mock import patch

from src.telegram_bot.lambda_handler import lambda_handler


TEST_SECRET = "test-webhook-secret"


def create_event(body, headers=None):
    if headers is None:
        headers = {
            "x-telegram-bot-api-secret-token": TEST_SECRET
        }

    return {
        "headers": headers,
        "body": body,
    }


def test_lambda_handler_returns_200_for_valid_request():
    event = create_event(json.dumps({"update_id": 123}))

    with (
        patch(
            "src.telegram_bot.lambda_handler.get_webhook_secret",
            return_value=TEST_SECRET,
        ),
        patch(
            "src.telegram_bot.lambda_handler.handle_telegram_update"
        ) as mock_handler,
    ):
        response = lambda_handler(event, None)

    assert response["statusCode"] == 200
    assert json.loads(response["body"]) == {"ok": True}
    mock_handler.assert_called_once_with({"update_id": 123})


def test_lambda_handler_rejects_missing_secret_header():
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


def test_lambda_handler_rejects_wrong_secret():
    event = create_event(
        json.dumps({"update_id": 123}),
        headers={
            "x-telegram-bot-api-secret-token": "wrong-secret"
        },
    )

    with patch(
        "src.telegram_bot.lambda_handler.get_webhook_secret",
        return_value=TEST_SECRET,
    ):
        response = lambda_handler(event, None)

    assert response["statusCode"] == 403


def test_lambda_handler_returns_503_when_secret_is_not_configured():
    event = create_event(json.dumps({"update_id": 123}))

    with patch(
        "src.telegram_bot.lambda_handler.get_webhook_secret",
        side_effect=ValueError("Secret is missing."),
    ):
        response = lambda_handler(event, None)

    assert response["statusCode"] == 503


def test_lambda_handler_accepts_uppercase_header_name():
    event = create_event(
        json.dumps({"update_id": 123}),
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
            "src.telegram_bot.lambda_handler.handle_telegram_update"
        ),
    ):
        response = lambda_handler(event, None)

    assert response["statusCode"] == 200


def test_lambda_handler_returns_400_for_invalid_json():
    event = create_event("not-valid-json")

    with patch(
        "src.telegram_bot.lambda_handler.get_webhook_secret",
        return_value=TEST_SECRET,
    ):
        response = lambda_handler(event, None)

    assert response["statusCode"] == 400


def test_lambda_handler_returns_400_for_non_dict_update():
    event = create_event(json.dumps([1, 2, 3]))

    with patch(
        "src.telegram_bot.lambda_handler.get_webhook_secret",
        return_value=TEST_SECRET,
    ):
        response = lambda_handler(event, None)

    assert response["statusCode"] == 400


def test_lambda_handler_returns_400_for_invalid_event():
    with patch(
        "src.telegram_bot.lambda_handler.get_webhook_secret"
    ) as mock_secret:
        response = lambda_handler(None, None)

    assert response["statusCode"] == 400
    mock_secret.assert_not_called()


def test_lambda_handler_returns_400_when_body_is_missing():
    event = {
        "headers": {
            "x-telegram-bot-api-secret-token": TEST_SECRET
        }
    }

    with patch(
        "src.telegram_bot.lambda_handler.get_webhook_secret",
        return_value=TEST_SECRET,
    ):
        response = lambda_handler(event, None)

    assert response["statusCode"] == 400
