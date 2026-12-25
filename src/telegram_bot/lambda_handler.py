
import hmac
import json

from src.telegram_bot.application import handle_telegram_update
from src.telegram_bot.config import get_webhook_secret
from src.telegram_bot.dynamodb_client import get_dynamodb_table
from src.telegram_bot.dynamodb_store import register_update


def lambda_handler(event: dict, context: object) -> dict:
    if not isinstance(event, dict):
        return {
            "statusCode": 400,
            "body": json.dumps({"error": "Invalid event."}),
        }

    headers = event.get("headers")
    provided_secret = None

    if isinstance(headers, dict):
        for key, value in headers.items():
            if (
                isinstance(key, str)
                and key.lower() == "x-telegram-bot-api-secret-token"
            ):
                provided_secret = value
                break

    try:
        expected_secret = get_webhook_secret()
    except ValueError:
        return {
            "statusCode": 503,
            "body": json.dumps({"error": "Webhook secret is not configured."}),
        }

    if (
        not isinstance(provided_secret, str)
        or not hmac.compare_digest(provided_secret, expected_secret)
    ):
        return {
            "statusCode": 403,
            "body": json.dumps({"error": "Unauthorized request."}),
        }

    body = event.get("body")

    if not isinstance(body, str):
        return {
            "statusCode": 400,
            "body": json.dumps({"error": "Missing request body."}),
        }

    try:
        update = json.loads(body)
    except json.JSONDecodeError:
        return {
            "statusCode": 400,
            "body": json.dumps({"error": "Invalid JSON."}),
        }

    if not isinstance(update, dict):
        return {
            "statusCode": 400,
            "body": json.dumps({"error": "Invalid update format."}),
        }

    update_id = update.get("update_id")

    if (
        not isinstance(update_id, int)
        or isinstance(update_id, bool)
        or update_id < 0
    ):
        return {
            "statusCode": 400,
            "body": json.dumps({"error": "Invalid update_id."}),
        }

    try:
        table = get_dynamodb_table()
        is_new_update = register_update(table, update_id)
    except Exception:
        return {
            "statusCode": 503,
            "body": json.dumps({"error": "Update storage unavailable."}),
        }

    if not is_new_update:
        return {
            "statusCode": 200,
            "body": json.dumps({
                "ok": True,
                "duplicate": True,
            }),
        }

    handle_telegram_update(update)

    return {
        "statusCode": 200,
        "headers": {
            "Content-Type": "application/json",
        },
        "body": json.dumps({
            "ok": True,
            "duplicate": False,
        }),
    }
