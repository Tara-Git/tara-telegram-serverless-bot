
import json
from unittest.mock import patch

from src.telegram_bot.lambda_handler import (
    lambda_handler,
    PROCESSED_UPDATE_IDS,
)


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


def setup_function():
    PROCESSED_UPDATE_IDS.clear()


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
    assert json.loads(response["body"]) == {
        "ok": True,
        "duplicate": False,
    }
    mock_handler.assert_called_once()


def test_duplicate_update_is_not_processed_twice():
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
        first_response = lambda_handler(event, None)
        second_response = lambda_handler(event, None)

    assert first_response["statusCode"] == 200
    assert second_response["statusCode"] == 200

    assert json.loads(second_response["body"]) == {
        "ok": True,
        "duplicate": True,
    }

    assert mock_handler.call_count == 1


def test_invalid_update_id_returns_400():
    event = create_event(json.dumps({"update_id": -1}))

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

    assert response["statusCode"] == 400
    mock_handler.assert_not_called()


def test_missing_update_id_returns_400():
    event = create_event(json.dumps({"message": "hello"}))

    with patch(
        "src.telegram_bot.lambda_handler.get_webhook_secret",
        return_value=TEST_SECRET,
    ):
        response = lambda_handler(event, None)

    assert response["statusCode"] == 400


def test_boolean_update_id_returns_400():
    event = create_event(json.dumps({"update_id": True}))

    with patch(
        "src.telegram_bot.lambda_handler.get_webhook_secret",
        return_value=TEST_SECRET,
    ):
        response = lambda_handler(event, None)

    assert response["statusCode"] == 400


def test_update_is_not_marked_when_processing_fails():
    event = create_event(json.dumps({"update_id": 456}))

    with (
        patch(
            "src.telegram_bot.lambda_handler.get_webhook_secret",
            return_value=TEST_SECRET,
        ),
        patch(
            "src.telegram_bot.lambda_handler.handle_telegram_update",
            side_effect=RuntimeError("Processing failed."),
        ),
    ):
        try:
            lambda_handler(event, None)
        except RuntimeError:
            pass
        else:
            raise AssertionError("Expected RuntimeError")

    assert 456 not in PROCESSED_UPDATE_IDS


def test_missing_secret_header_returns_403():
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


def test_wrong_secret_returns_403():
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


def test_missing_server_secret_returns_503():
    event = create_event(json.dumps({"update_id": 123}))

    with patch(
        "src.telegram_bot.lambda_handler.get_webhook_secret",
        side_effect=ValueError("Secret missing."),
    ):
        response = lambda_handler(event, None)

    assert response["statusCode"] == 503


def test_invalid_json_returns_400():
    event = create_event("not-valid-json")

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
            "src.telegram_bot.lambda_handler.handle_telegram_update"
        ),
    ):
        response = lambda_handler(event, None)

    assert response["statusCode"] == 200
