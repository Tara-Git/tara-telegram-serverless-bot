import os


def get_bot_token() -> str:
    token = os.getenv("TELEGRAM_BOT_TOKEN")

    if token is None or not token.strip():
        raise ValueError(
            "TELEGRAM_BOT_TOKEN environment variable is not set."
        )

    return token.strip()
