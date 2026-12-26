
import json
from unittest.mock import MagicMock, patch

from src.telegram_bot.lambda_handler import lambda_handler


TEST_SECRET = "test-webhook-secret"


def make_event(update=None, secret=TEST_SECRET):
    if update is None:
        update = {"update_id": 123}

    return {
        "headers": {
            "X-Telegram-Bot-Api-Secret-Token": secret,
        },
        "body": json.dumps(update),
    }


def run_handler(
    event,
    claim_result=True,
    handler_side_effect=None,
    complete_result=True,
    table_side_effect=None,
    claim_side_effect=None,
):
    with (
        patch(
            "src.telegram_bot.lambda_handler.get_webhook_secret",
            return_value=TEST_SECRET,
        ),
        patch(
            "src.telegram_bot.lambda_handler.get_dynamodb_table",
            side_effect=table_side_effect,
            return_value=MagicMock(),
        ) as mock_get_table,
        patch(
            "src.telegram_bot.lambda_handler.claim_update",
            return_value=claim_result,
            side_effect=claim_side_effect,
        ) as mock_claim,
        patch(
            "src.telegram_bot.lambda_handler.complete_update",
            return_value=complete_result,
        ) as mock_complete,
        patch(
            "src.telegram_bot.lambda_handler.mark_update_retryable",
            return_value=True,
        ) as mock_retryable,
        patch(
            "src.telegram_bot.lambda_handler.handle_telegram_update",
            side_effect=handler_side_effect,
        ) as mock_handler,
        patch(
            "src.telegram_bot.lambda_handler.uuid.uuid4"
        ) as mock_uuid,
        patch(
            "src.telegram_bot.lambda_handler.time.time",
            return_value=1000,
        ),
    ):
        mock_uuid.return_value.hex = "worker-test"

        response = lambda_handler(event, None)

    return (
        response,
        mock_get_table,
        mock_claim,
        mock_complete,
        mock_retryable,
        mock_handler,
    )


def test_lambda_handler_processes_valid_update():
    response, _, claim, complete, _, handler = run_handler(
        make_event()
    )

    assert response["statusCode"] == 200
    assert json.loads(response["body"]) == {
        "ok": True,
        "duplicate": False,
    }

    claim.assert_called_once()
    complete.assert_called_once()
    handler.assert_called_once_with({"update_id": 123})


def test_lambda_handler_returns_duplicate_when_update_not_claimed():
    response, _, claim, complete, _, handler = run_handler(
        make_event(),
        claim_result=False,
    )

    assert response["statusCode"] == 200
    assert json.loads(response["body"])["duplicate"] is True

    claim.assert_called_once()
    complete.assert_not_called()
    handler.assert_not_called()


def test_lambda_handler_marks_update_retryable_when_processing_fails():
    response, _, _, complete, retryable, handler = run_handler(
        make_event(),
        handler_side_effect=RuntimeError("Processing failed"),
    )

    assert response["statusCode"] == 503
    retryable.assert_called_once()
    complete.assert_not_called()
    handler.assert_called_once()


def test_lambda_handler_returns_503_when_claim_fails():
    response, _, _, complete, _, handler = run_handler(
        make_event(),
        claim_side_effect=RuntimeError("DynamoDB unavailable"),
    )

    assert response["statusCode"] == 503
    complete.assert_not_called()
    handler.assert_not_called()


def test_lambda_handler_returns_503_when_table_is_unavailable():
    response, get_table, claim, _, _, handler = run_handler(
        make_event(),
        table_side_effect=RuntimeError("DynamoDB unavailable"),
    )

    assert response["statusCode"] == 503
    get_table.assert_called_once()
    claim.assert_not_called()
    handler.assert_not_called()


def test_lambda_handler_returns_503_when_update_cannot_be_completed():
    response, _, _, complete, _, handler = run_handler(
        make_event(),
        complete_result=False,
    )

    assert response["statusCode"] == 503
    complete.assert_called_once()
    handler.assert_called_once()


def test_lambda_handler_rejects_invalid_event():
    response = lambda_handler("not-an-event", None)

    assert response["statusCode"] == 400


def test_lambda_handler_rejects_invalid_json():
    event = {
        "headers": {
            "X-Telegram-Bot-Api-Secret-Token": TEST_SECRET,
        },
        "body": "{invalid json",
    }

    response, _, claim, _, _, handler = run_handler(event)

    assert response["statusCode"] == 400
    claim.assert_not_called()
    handler.assert_not_called()


def test_lambda_handler_rejects_non_dict_update():
    event = {
        "headers": {
            "X-Telegram-Bot-Api-Secret-Token": TEST_SECRET,
        },
        "body": json.dumps(["not", "a", "dict"]),
    }

    response, _, claim, _, _, handler = run_handler(event)

    assert response["statusCode"] == 400
    claim.assert_not_called()
    handler.assert_not_called()


def test_lambda_handler_rejects_invalid_update_id():
    event = make_event({"update_id": True})

    response, _, claim, _, _, handler = run_handler(event)

    assert response["statusCode"] == 400
    claim.assert_not_called()
    handler.assert_not_called()


def test_lambda_handler_rejects_wrong_webhook_secret():
    event = make_event(secret="wrong-secret")

    response, _, claim, _, _, handler = run_handler(event)

    assert response["statusCode"] == 403
    claim.assert_not_called()
    handler.assert_not_called()


def test_lambda_handler_returns_503_when_webhook_secret_is_missing():
    with patch(
        "src.telegram_bot.lambda_handler.get_webhook_secret",
        side_effect=ValueError("Missing secret"),
    ):
        response = lambda_handler(make_event(), None)

    assert response["statusCode"] == 503
