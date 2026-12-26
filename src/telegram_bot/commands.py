
from src.telegram_bot.game_state import get_game_standings, stop_game


def handle_command(text: str, game: dict | None = None) -> str:
    if not isinstance(text, str):
        return "دستور معتبر نیست."

    command = text.strip().split()[0].lower().split("@")[0]

    if command == "/start":
        return (
            "سلام! به ربات بازی حکم خوش آمدی. 🃏\n"
            "برای ساخت بازی جدید، دستور /newgame را بفرست.\n"
            "برای دیدن راهنما، /help را بفرست."
        )

    if command == "/help":
        return (
            "راهنمای ربات:\n"
            "/newgame - ساخت بازی جدید\n"
            "/score - مشاهده جدول امتیازها\n"
            "/stop - توقف بازی فعلی\n"
            "/help - نمایش راهنما\n\n"
            "در زمان بازی، فقط سازنده بازی باید پاسخ‌ها و "
            "اطلاعات هر دور را وارد کند."
        )

    if command == "/newgame":
        return "برای شروع بازی جدید، دستور /newgame را وارد کن."

    if command == "/score":
        if not isinstance(game, dict):
            return "هنوز بازی‌ای ساخته نشده است."

        if game.get("status") == "setup":
            return "بازی هنوز در مرحله راه‌اندازی است."

        if not isinstance(game.get("scores"), dict):
            return "جدول امتیازها هنوز آماده نیست."

        standings = get_game_standings(game)
        if not standings:
            return "هنوز امتیازی ثبت نشده است."

        lines = ["جدول امتیازها:"]
        for item in standings:
            lines.append(
                f'{item["rank"]}. {item["player"]}: {item["score"]}'
            )
        return "\n".join(lines)

    if command == "/stop":
        if not isinstance(game, dict):
            return "بازی فعالی برای متوقف کردن وجود ندارد."

        if game.get("status") == "setup":
            game["status"] = "stopped"
            return "راه‌اندازی بازی متوقف شد."

        if game.get("status") != "active":
            return "بازی فعالی برای متوقف کردن وجود ندارد."

        try:
            stop_game(game)
        except (ValueError, KeyError):
            return "متوقف کردن بازی ممکن نشد."

        standings = get_game_standings(game)
        lines = ["بازی متوقف شد.", "جدول نهایی تا این مرحله:"]

        for item in standings:
            lines.append(
                f'{item["rank"]}. {item["player"]}: {item["score"]}'
            )

        return "\n".join(lines)

    return (
        "این دستور را نمی‌شناسم.\n"
        "برای دیدن دستورهای قابل استفاده، /help را بفرست."
    )
