
import hmac
import json
import time
import uuid

from src.telegram_bot.application import handle_telegram_update
from src.telegram_bot.config import get_webhook_secret
from src.telegram_bot.dynamodb_client import get_dynamodb_table
from src.telegram_bot.dynamodb_store import (
    claim_update,
    complete_update,
    mark_update_retryable,
)


def _response(status_code: int, data: dict) -> dict:
    return {
        "statusCode": status_code,
        "body": json.dumps(data),
    }


def lambda_handler(event: dict, context: object) -> dict:
    if not isinstance(event, dict):
        return _response(400, {"error": "Invalid event."})

    try:
        expected_secret = get_webhook_secret()
    except ValueError:
        return _response(503, {"error": "Webhook secret is not configured."})

    headers = event.get("headers")
    provided_secret = None

    if isinstance(headers, dict):
        for key, value in headers.items():
            if isinstance(key, str) and key.lower() == (
                "x-telegram-bot-api-secret-token"
            ):
                provided_secret = value
                break

    if (
        not isinstance(provided_secret, str)
        or not hmac.compare_digest(provided_secret, expected_secret)
    ):
        return _response(403, {"error": "Unauthorized."})

    body = event.get("body")
    if not isinstance(body, str):
        return _response(400, {"error": "Invalid request body."})

    try:
        update = json.loads(body)
    except json.JSONDecodeError:
        return _response(400, {"error": "Invalid JSON."})

    if not isinstance(update, dict):
        return _response(400, {"error": "Invalid update."})

    update_id = update.get("update_id")

    if (
        not isinstance(update_id, int)
        or isinstance(update_id, bool)
        or update_id < 0
    ):
        return _response(400, {"error": "Invalid update_id."})

    owner_id = uuid.uuid4().hex
    now = int(time.time())

    try:
        table = get_dynamodb_table()
        claimed = claim_update(
            table=table,
            update_id=update_id,
            owner_id=owner_id,
            now=now,
        )
    except Exception:
        return _response(503, {"error": "Update storage unavailable."})

    if not claimed:
        return _response(200, {"ok": True, "duplicate": True})

    try:
        handle_telegram_update(update)
    except Exception:
        try:
            mark_update_retryable(
                table=table,
                update_id=update_id,
                owner_id=owner_id,
                now=int(time.time()),
            )
        except Exception:
            pass

        return _response(503, {"error": "Update processing failed."})

    try:
        completed = complete_update(
            table=table,
            update_id=update_id,
            owner_id=owner_id,
            now=int(time.time()),
        )
    except Exception:
        return _response(503, {"error": "Could not finalize update."})

    if not completed:
        return _response(503, {"error": "Could not finalize update."})

    return _response(200, {"ok": True, "duplicate": False})
