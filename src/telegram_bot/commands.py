
from src.telegram_bot.game_state import get_game_standings, stop_game


def handle_command(text: str, game: dict | None = None) -> str:
    if not isinstance(text, str):
        return "Invalid command."

    parts = text.strip().split()
    if not parts:
        return "Invalid command."

    command = parts[0].lower().split("@")[0]

    if command == "/start":
        return (
            "سلام! خوش آمدید به ربات بازی حکم.\n"
            "برای ساخت بازی جدید، دستور /newgame را بفرستید.\n"
            "برای راهنما، دستور /help را بفرستید."
        )

    if command == "/help":
        return (
            "راهنمای ربات:\n"
            "/newgame - ساخت بازی جدید\n"
            "/score - مشاهده جدول امتیازها\n"
            "/stop - توقف بازی فعلی\n"
            "/help - نمایش راهنما"
        )

    if command == "/newgame":
        return "برای شروع بازی جدید، دستور /newgame را وارد کنید."

    if command == "/score":
        if not isinstance(game, dict):
            return "No game found."

        if game.get("status") == "setup":
            return "Game setup is not complete."

        if not isinstance(game.get("scores"), dict):
            return "No game found."

        standings = get_game_standings(game)

        if not standings:
            return "No scores available."

        lines = ["جدول امتیازها:"]

        for item in standings:
            lines.append(
                f'{item["rank"]}. {item["player"]}: {item["score"]}'
            )

        return "\n".join(lines)

    if command == "/stop":
        if not isinstance(game, dict):
            return "No active game."

        if game.get("status") == "setup":
            game["status"] = "stopped"
            return "راه‌اندازی بازی متوقف شد."

        if game.get("status") != "active":
            return "No active game."

        try:
            stop_game(game)
        except (ValueError, KeyError):
            return "Could not stop the game."

        standings = get_game_standings(game)

        lines = [
            "بازی متوقف شد.",
            "رتبه‌بندی نهایی تا این مرحله:",
        ]

        for item in standings:
            lines.append(
                f'{item["rank"]}. {item["player"]}: {item["score"]}'
            )

        return "\n".join(lines)

    return "Unknown command."
