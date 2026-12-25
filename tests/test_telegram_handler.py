from src.telegram_bot.telegram_handler import process_telegram_update


def test_process_start_update():
    update = {
        "message": {
            "chat": {"id": 12345},
            "text": "/start",
        }
    }

    result = process_telegram_update(update)

    assert result["chat_id"] == 12345
    assert "خوش آمدید" in result["text"]


def test_process_help_update():
    update = {
        "message": {
            "chat": {"id": 12345},
            "text": "/help",
        }
    }

    result = process_telegram_update(update)

    assert "/score" in result["text"]


def test_process_command_with_bot_username():
    update = {
        "message": {
            "chat": {"id": 12345},
            "text": "/help@MyGameBot",
        }
    }

    result = process_telegram_update(update)

    assert result is not None
    assert "/stop" in result["text"]


def test_ignore_normal_text():
    update = {
        "message": {
            "chat": {"id": 12345},
            "text": "Hello",
        }
    }

    assert process_telegram_update(update) is None


def test_ignore_non_text_message():
    update = {
        "message": {
            "chat": {"id": 12345},
            "photo": [],
        }
    }

    assert process_telegram_update(update) is None


def test_ignore_invalid_update():
    assert process_telegram_update(None) is None
    assert process_telegram_update({}) is None
    assert process_telegram_update([]) is None


def test_ignore_invalid_chat_id():
    update = {
        "message": {
            "chat": {"id": "12345"},
            "text": "/start",
        }
    }

    assert process_telegram_update(update) is None


def test_ignore_update_without_message():
    update = {
        "update_id": 100,
        "callback_query": {},
    }

    assert process_telegram_update(update) is None
