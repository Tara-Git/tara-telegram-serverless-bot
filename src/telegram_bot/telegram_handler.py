
from src.telegram_bot.commands import handle_command
from src.telegram_bot.game_state import (
    complete_round,
    create_game,
    get_game_standings,
    get_next_bidder,
    submit_bid,
)


def _get_message_data(update):
    if not isinstance(update, dict):
        return None

    message = update.get("message")
    if not isinstance(message, dict):
        return None

    chat = message.get("chat")
    user = message.get("from", {})
    text = message.get("text")

    if not isinstance(chat, dict):
        return None
    if not isinstance(user, dict):
        user = {}

    chat_id = chat.get("id")
    user_id = user.get("id")

    if not isinstance(chat_id, int) or isinstance(chat_id, bool):
        return None
    if not isinstance(user_id, int) or isinstance(user_id, bool):
        user_id = None
    if not isinstance(text, str):
        return None

    return chat_id, user_id, text.strip()


def _response(chat_id, text, game):
    return {"chat_id": chat_id, "text": text, "game": game}


def _start_setup(chat_id, user_id, game):
    if game is not None and game.get("status") in ("active", "setup"):
        return _response(
            chat_id,
            "در حال حاضر یک بازی فعال یا در حال راه‌اندازی وجود دارد. "
            "ابتدا بازی فعلی را با /stop متوقف کن.",
            game,
        )

    new_game = {
        "status": "setup",
        "setup_step": "players",
        "owner_id": user_id,
    }
    return _response(
        chat_id,
        "راه‌اندازی بازی جدید!\n"
        "نام بازیکنان را با کاما جدا کن.\n"
        "مثال: Ali, Sara, Reza",
        new_game,
    )


def _handle_setup_message(chat_id, user_id, text, game):
    if user_id != game.get("owner_id"):
        return _response(
            chat_id,
            "فقط سازندهٔ بازی می‌تواند آن را مدیریت کند.",
            game,
        )

    step = game.get("setup_step")

    if step == "players":
        players = [name.strip() for name in text.split(",")]
        if (
            len(players) < 2
            or any(not name for name in players)
            or len(set(players)) != len(players)
        ):
            return _response(
                chat_id,
                "حداقل دو نام متفاوت وارد کن و آن‌ها را با کاما جدا کن.",
                game,
            )

        game["players"] = players
        game["setup_step"] = "deck_count"
        return _response(
            chat_id,
            "تعداد دسته‌های کارت را وارد کن. هر دسته ۵۲ کارت دارد.",
            game,
        )

    if step == "deck_count":
        try:
            deck_count = int(text)
        except ValueError:
            deck_count = 0

        if deck_count < 1:
            return _response(
                chat_id,
                "تعداد دسته‌ها باید یک عدد صحیح مثبت باشد.",
                game,
            )

        game["deck_count"] = deck_count
        game["setup_step"] = "difficulty"
        return _response(
            chat_id,
            "سختی بازی را انتخاب کن:\nnormal یا hard",
            game,
        )

    if step == "difficulty":
        difficulty = text.lower()
        if difficulty not in ("normal", "hard"):
            return _response(
                chat_id,
                "فقط normal یا hard را وارد کن.",
                game,
            )

        game["difficulty"] = difficulty
        if difficulty == "hard":
            game["setup_step"] = "joker_count"
            return _response(chat_id, "تعداد جوکرها را وارد کن.", game)

        game["joker_count"] = 0
        game["setup_step"] = "max_repeats"
        return _response(
            chat_id,
            "تعداد تکرار دور حداکثر را وارد کن: 1 یا 2",
            game,
        )

    if step == "joker_count":
        try:
            joker_count = int(text)
        except ValueError:
            joker_count = -1

        if joker_count < 0:
            return _response(
                chat_id,
                "تعداد جوکرها باید صفر یا بیشتر باشد.",
                game,
            )

        game["joker_count"] = joker_count
        game["setup_step"] = "max_repeats"
        return _response(
            chat_id,
            "تعداد تکرار دور حداکثر را وارد کن: 1 یا 2",
            game,
        )

    if step == "max_repeats":
        try:
            max_repeats = int(text)
        except ValueError:
            max_repeats = 0

        if max_repeats not in (1, 2):
            return _response(
                chat_id,
                "فقط عدد 1 یا 2 قابل قبول است.",
                game,
            )

        try:
            new_game = create_game(
                players=game["players"],
                deck_count=game["deck_count"],
                difficulty=game["difficulty"],
                max_repeats=max_repeats,
                joker_count=game["joker_count"],
            )
        except ValueError:
            return _response(
                chat_id,
                "تنظیمات بازی معتبر نیستند. لطفاً دوباره تلاش کن.",
                game,
            )

        new_game["owner_id"] = game["owner_id"]
        new_game["phase"] = "bidding"
        new_game["tricks_input"] = {}

        next_turn = get_next_bidder(new_game)
        text = (
            "بازی با موفقیت ساخته شد!\n"
            f'بازیکنان: {", ".join(new_game["players"])}\n'
            f'تعداد دسته‌ها: {new_game["deck_count"]}\n'
            f'سختی: {new_game["difficulty"]}\n'
            f'تعداد جوکرها: {new_game["joker_count"]}\n'
            f'حداکثر کارت هر بازیکن: {new_game["max_cards"]}\n'
            f'تعداد دورها: {len(new_game["rounds"])}\n'
            f'حاکم دور اول: {new_game["governor"]}\n\n'
            + _bid_prompt(new_game, next_turn)
        )
        return _response(chat_id, text, new_game)

    return _response(chat_id, "مرحلهٔ راه‌اندازی شناخته نشد.", game)


def _bid_prompt(game, next_turn=None):
    if next_turn is None:
        next_turn = get_next_bidder(game)

    player = next_turn["player"]
    if player is None:
        return "حدس‌های این دور کامل شده‌اند."

    message = (
        f'دور {game["current_round_index"] + 1} '
        f'از {len(game["rounds"])}\n'
        f'کارت برای هر نفر: {game["current_round"]}\n'
        f'حاکم: {game["governor"]}\n'
        f'حدس {player} را وارد کن (عدد بین 0 تا {game["current_round"]}).'
    )
    forbidden = next_turn["forbidden_bid"]
    if forbidden is not None:
        message += (
            f"\nحدس {forbidden} برای حاکم ممنوع است، "
            "چون مجموع حدس‌ها برابر تعداد کارت‌های این دور می‌شود."
        )
    return message


def _standings_text(game):
    standings = get_game_standings(game)
    lines = ["جدول امتیازها:"]
    for item in standings:
        lines.append(
            f'{item["rank"]}. {item["player"]}: {item["score"]}'
        )
    return "\n".join(lines)


def _handle_bidding(chat_id, text, game):
    try:
        bid = int(text)
    except ValueError:
        return _response(
            chat_id,
            "لطفاً حدس را فقط به‌صورت عدد صحیح وارد کن.",
            game,
        )

    next_turn = get_next_bidder(game)
    player = next_turn["player"]

    try:
        submit_bid(game, player, bid)
    except ValueError as exc:
        return _response(chat_id, f"حدس ثبت نشد: {exc}", game)

    if not game["bidding_complete"]:
        next_turn = get_next_bidder(game)
        return _response(
            chat_id,
            f"حدس {player} ثبت شد.\n\n{_bid_prompt(game, next_turn)}",
            game,
        )

    game["phase"] = "tricks"
    game["tricks_input"] = {}
    first_player = game["players"][0]
    return _response(
        chat_id,
        "تمام حدس‌ها ثبت شدند:\n"
        + "\n".join(
            f"{name}: {game['bids'][name]}"
            for name in game["bidding_order"]
        )
        + f"\n\nحالا تعداد دست‌های برده‌شدهٔ {first_player} را وارد کن "
        f"(عدد بین 0 تا {game['current_round']}).",
        game,
    )


def _handle_tricks(chat_id, text, game):
    try:
        tricks = int(text)
    except ValueError:
        tricks = -1

    player_index = len(game["tricks_input"])
    player = game["players"][player_index]
    cards = game["current_round"]

    if tricks < 0 or tricks > cards:
        return _response(
            chat_id,
            f"تعداد دست‌های {player} باید عددی بین 0 و {cards} باشد.",
            game,
        )

    game["tricks_input"][player] = tricks

    if len(game["tricks_input"]) < len(game["players"]):
        next_player = game["players"][len(game["tricks_input"])]
        return _response(
            chat_id,
            f"ثبت شد: {player} = {tricks}\n"
            f"حالا تعداد دست‌های برده‌شدهٔ {next_player} را وارد کن "
            f"(0 تا {cards}).",
            game,
        )

    if sum(game["tricks_input"].values()) != cards:
        game["tricks_input"] = {}
        first_player = game["players"][0]
        return _response(
            chat_id,
            f"مجموع دست‌های واردشده باید دقیقاً {cards} باشد. "
            "نتیجهٔ این دور ثبت نشد؛ دوباره از ابتدا وارد کن.\n"
            f"تعداد دست‌های {first_player}:",
            game,
        )

    try:
        complete_round(game, game["tricks_input"])
    except ValueError as exc:
        game["tricks_input"] = {}
        return _response(
            chat_id,
            f"نتیجه ثبت نشد: {exc}\n"
            f'دوباره تعداد دست‌های {game["players"][0]} را وارد کن.',
            game,
        )

    last_round = game["round_history"][-1]
    lines = [
        f'نتیجهٔ دور {last_round["round_number"]}:',
        f'تعداد کارت هر نفر: {last_round["cards_per_player"]}',
        f'حاکم: {last_round["governor"]}',
        "",
    ]
    for name in game["players"]:
        result = last_round["results"][name]
        lines.append(
            f'{name}: حدس {result["bid"]}، '
            f'دست واقعی {result["tricks_won"]}، '
            f'امتیاز این دور {result["score"]}'
        )

    lines.extend(["", _standings_text(game)])

    if game["status"] == "completed":
        lines.insert(0, "🎉 بازی به پایان رسید!")
        lines.append("\nرتبه‌بندی نهایی:")
        return _response(chat_id, "\n".join(lines), game)

    game["phase"] = "bidding"
    game["tricks_input"] = {}
    lines.extend(
        [
            "",
            "دور بعد شروع شد.",
            _bid_prompt(game),
        ]
    )
    return _response(chat_id, "\n".join(lines), game)


def process_telegram_update(
    update: dict,
    game: dict | None = None,
) -> dict | None:
    message_data = _get_message_data(update)
    if message_data is None:
        return None

    chat_id, user_id, text = message_data
    if not text:
        return None

    command_name = text.split()[0].lower().split("@")[0]

    if game is not None and game.get("status") in ("setup", "active"):
        if user_id != game.get("owner_id"):
            return _response(
                chat_id,
                "فقط سازندهٔ بازی اجازهٔ مدیریت آن را دارد.",
                game,
            )

    if command_name == "/newgame":
        if user_id is None:
            return _response(
                chat_id,
                "برای شروع بازی، شناسهٔ کاربری تلگرام لازم است.",
                game,
            )
        return _start_setup(chat_id, user_id, game)

    if text.startswith("/"):
        response = handle_command(text, game)
        return _response(chat_id, response, game)

    if isinstance(game, dict) and game.get("status") == "setup":
        if user_id is None:
            return _response(chat_id, "شناسهٔ کاربری معتبر نیست.", game)
        return _handle_setup_message(chat_id, user_id, text, game)

    if isinstance(game, dict) and game.get("status") == "active":
        if user_id != game.get("owner_id"):
            return _response(
                chat_id,
                "فقط سازندهٔ بازی اجازهٔ مدیریت آن را دارد.",
                game,
            )
        if game.get("phase") == "bidding":
            return _handle_bidding(chat_id, text, game)
        if game.get("phase") == "tricks":
            return _handle_tricks(chat_id, text, game)

    return None
