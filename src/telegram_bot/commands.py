
from src.telegram_bot.game_state import (
    get_game_standings,
    stop_game,
)


def handle_command(command: str, game: dict | None = None) -> str:
    if not isinstance(command, str):
        return "Invalid command."

    command_parts = command.strip().split()

    if not command_parts:
        return "Unknown command. Use /help."

    command_name = command_parts[0].lower().split("@")[0]

    if command_name == "/start":
        return (
            "سلام! به ربات بازی حکم خوش آمدید. "
            "برای دیدن راهنما، /help را بفرست."
        )

    if command_name == "/help":
        return (
            "دستورات ربات:\n"
            "/start - شروع و معرفی ربات\n"
            "/help - راهنمای دستورات\n"
            "/newgame - ساخت بازی جدید\n"
            "/stop - توقف بازی فعلی\n"
            "/score - نمایش امتیازها"
        )

    if command_name == "/newgame":
        return "برای شروع بازی جدید، مراحل راه‌اندازی را دنبال کن."

    if command_name == "/stop":
        if game is None:
            return "No active game."

        try:
            stop_game(game)
        except ValueError:
            return "Game is not active."

        standings = game["final_standings"]
        lines = ["بازی متوقف شد.", "رتبه‌بندی نهایی:"]

        for item in standings:
            lines.append(
                f'{item["rank"]}. {item["player"]}: {item["score"]}'
            )

        return "\n".join(lines)

    if command_name == "/score":
        if game is None:
            return "No game found."

        standings = get_game_standings(game)
        lines = ["جدول امتیازها:"]

        for item in standings:
            lines.append(
                f'{item["rank"]}. {item["player"]}: {item["score"]}'
            )

        return "\n".join(lines)

    return "Unknown command. Use /help."
