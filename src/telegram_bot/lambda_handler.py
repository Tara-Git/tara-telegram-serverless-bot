import json

from src.telegram_bot.application import handle_telegram_update


def lambda_handler(event: dict, context: object) -> dict:
    if not isinstance(event, dict):
        return {
            "statusCode": 400,
            "body": json.dumps({"error": "Invalid event."}),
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

    handle_telegram_update(update)

    return {
        "statusCode": 200,
        "headers": {
            "Content-Type": "application/json",
        },
        "body": json.dumps({"ok": True}),
    }
