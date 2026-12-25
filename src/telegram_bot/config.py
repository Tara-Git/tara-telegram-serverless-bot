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
