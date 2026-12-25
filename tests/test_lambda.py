import json
from unittest.mock import patch

from src.telegram_bot.lambda_handler import lambda_handler


def create_event(update):
    return {
        "body": json.dumps(update),
    }


@patch("src.telegram_bot.lambda_handler.handle_telegram_update")
def test_lambda_handler_success(mock_handle):
    update = {
        "message": {
            "chat": {"id": 12345},
            "text": "/start",
        }
    }

    response = lambda_handler(create_event(update), None)

    assert response["statusCode"] == 200
    assert json.loads(response["body"]) == {"ok": True}

    mock_handle.assert_called_once_with(update)


@patch("src.telegram_bot.lambda_handler.handle_telegram_update")
def test_lambda_handler_ignores_normal_text(mock_handle):
    update = {
        "message": {
            "chat": {"id": 12345},
            "text": "Hello",
        }
    }

    response = lambda_handler(create_event(update), None)

    assert response["statusCode"] == 200
    mock_handle.assert_called_once_with(update)


def test_lambda_handler_rejects_invalid_json():
    event = {"body": "not-json"}

    response = lambda_handler(event, None)

    assert response["statusCode"] == 400
    assert json.loads(response["body"])["error"] == "Invalid JSON."


def test_lambda_handler_rejects_missing_body():
    response = lambda_handler({}, None)

    assert response["statusCode"] == 400


def test_lambda_handler_rejects_non_dict_event():
    response = lambda_handler("invalid", None)

    assert response["statusCode"] == 400


def test_lambda_handler_rejects_non_dict_update():
    response = lambda_handler({"body": "[]"}, None)

    assert response["statusCode"] == 400
