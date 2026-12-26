from src.telegram_bot.telegram_handler import process_telegram_update

def make_user_update(text, user_id=111, chat_id=12345):
    return {
        "message": {
            "chat": {"id": chat_id},
            "from": {"id": user_id},
            "text": text,
        }
    }


def test_newgame_starts_setup():
    result = process_telegram_update(
        make_user_update("/newgame")
    )

    assert result["game"]["status"] == "setup"
    assert result["game"]["setup_step"] == "players"
    assert result["game"]["owner_id"] == 111


def test_setup_rejects_non_owner():
    game = {
        "status": "setup",
        "setup_step": "players",
        "owner_id": 111,
    }

    result = process_telegram_update(
        make_user_update("Ali, Sara", user_id=222),
        game,
    )

    assert result["game"]["setup_step"] == "players"
    assert "فقط" in result["text"]


def test_setup_accepts_player_names():
    game = {
        "status": "setup",
        "setup_step": "players",
        "owner_id": 111,
    }

    result = process_telegram_update(
        make_user_update("Ali, Sara, Reza"),
        game,
    )

    assert result["game"]["players"] == [
        "Ali",
        "Sara",
        "Reza",
    ]
    assert result["game"]["setup_step"] == "deck_count"


def test_setup_rejects_duplicate_players():
    game = {
        "status": "setup",
        "setup_step": "players",
        "owner_id": 111,
    }

    result = process_telegram_update(
        make_user_update("Ali, Sara, Ali"),
        game,
    )

    assert result["game"]["setup_step"] == "players"


def test_setup_creates_normal_game():
    game = {
        "status": "setup",
        "setup_step": "max_repeats",
        "owner_id": 111,
        "players": ["Ali", "Sara", "Reza"],
        "deck_count": 1,
        "difficulty": "normal",
        "joker_count": 0,
    }

    result = process_telegram_update(
        make_user_update("2"),
        game,
    )

    assert result["game"]["status"] == "active"
    assert result["game"]["difficulty"] == "normal"
    assert result["game"]["joker_count"] == 0
    assert result["game"]["owner_id"] == 111
    assert "با موفقیت ساخته شد" in result["text"]


def test_newgame_requires_user_id():
    update = {
        "message": {
            "chat": {"id": 12345},
            "text": "/newgame",
        }
    }

    result = process_telegram_update(update)

    assert result is not None
    assert result["game"] is None
    assert "شناسهٔ کاربری" in result["text"]
