import pytest

from src.telegram_bot.commands import handle_command


def make_command_test_game():
    return {
        "players": ["Ali", "Sara", "Reza"],
        "scores": {
            "Ali": 20,
            "Sara": 35,
            "Reza": 15,
        },
        "status": "active",
        "round_history": [],
    }


def test_start_command():
    result = handle_command("/start")

    assert "خوش آمدید" in result


def test_help_command():
    result = handle_command("/help")

    assert "/stop" in result
    assert "/score" in result


def test_unknown_command():
    result = handle_command("/unknown")

    assert "Unknown command" in result


def test_score_command():
    game = make_command_test_game()

    result = handle_command("/score", game)

    assert "Sara: 35" in result
    assert "Ali: 20" in result
    assert "Reza: 15" in result


def test_stop_command():
    game = make_command_test_game()

    result = handle_command("/stop", game)

    assert game["status"] == "stopped"
    assert "بازی متوقف شد" in result
    assert "Sara: 35" in result


def test_stop_command_without_game():
    result = handle_command("/stop")

    assert result == "No active game."


def test_score_command_without_game():
    result = handle_command("/score")

    assert result == "No game found."


def test_command_with_bot_username():
    result = handle_command("/help@MyGameBot")

    assert "/score" in result


def test_invalid_command_type():
    result = handle_command(123)

    assert result == "Invalid command."
