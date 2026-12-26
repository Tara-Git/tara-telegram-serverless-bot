import os


def get_bot_token() -> str:
    token = os.getenv("TELEGRAM_BOT_TOKEN")

    if token is None or not token.strip():
        raise ValueError(
            "TELEGRAM_BOT_TOKEN environment variable is not set."
        )

    return token.strip()


def get_webhook_secret() -> str:
    secret = os.getenv("TELEGRAM_WEBHOOK_SECRET")

    if secret is None or not secret.strip():
        raise ValueError(
            "TELEGRAM_WEBHOOK_SECRET environment variable is not set."
        )

    return secret.strip()


def get_dynamodb_table_name() -> str:
    table_name = os.getenv("DYNAMODB_TABLE_NAME")

    if table_name is None or not table_name.strip():
        raise ValueError(
            "DYNAMODB_TABLE_NAME environment variable is not set."
        )

    return table_name.strip()

def get_games_table_name() -> str:
    table_name = os.getenv("GAMES_TABLE_NAME")

    if not table_name or not table_name.strip():
        raise ValueError("GAMES_TABLE_NAME is not configured.")

    return table_name.strip()
