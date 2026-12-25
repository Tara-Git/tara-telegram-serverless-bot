
from unittest.mock import patch

import pytest

from src.telegram_bot.game_state import (
    select_first_governor,
    get_next_governor,
)


def test_select_first_governor():
    players = ["Ali", "Sara", "Reza"]

    with patch(
        "src.telegram_bot.game_state.random.choice",
        return_value="Sara",
    ):
        result = select_first_governor(players)

    assert result == "Sara"


def test_select_first_governor_rejects_empty_players():
    with pytest.raises(ValueError):
        select_first_governor([])


def test_select_first_governor_rejects_duplicate_players():
    with pytest.raises(ValueError):
        select_first_governor(["Ali", "Sara", "Ali"])


def test_get_next_governor():
    players = ["Ali", "Sara", "Reza"]

    assert get_next_governor(players, "Ali") == "Sara"
    assert get_next_governor(players, "Sara") == "Reza"
    assert get_next_governor(players, "Reza") == "Ali"


def test_get_next_governor_rejects_unknown_player():
    with pytest.raises(ValueError):
        get_next_governor(["Ali", "Sara"], "Reza")


def test_get_next_governor_rejects_empty_players():
    with pytest.raises(ValueError):
        get_next_governor([], "Ali")


from src.telegram_bot.game_state import create_game


def test_create_game():
    players = ["Ali", "Sara", "Reza"]

    with patch(
        "src.telegram_bot.game_state.random.choice",
        return_value="Sara",
    ):
        game = create_game(
            players=players,
            deck_count=1,
            difficulty="normal",
            max_repeats=2,
        )

    assert game["players"] == players
    assert game["governor"] == "Sara"
    assert game["max_cards"] == 17
    assert game["rounds"] == list(range(1, 18)) + list(range(17, 0, -1))
    assert game["current_round"] == 1
    assert game["scores"] == {
        "Ali": 0,
        "Sara": 0,
        "Reza": 0,
    }
    assert game["status"] == "active"


def test_create_hard_game_with_jokers():
    with patch(
        "src.telegram_bot.game_state.random.choice",
        return_value="Ali",
    ):
        game = create_game(
            players=["Ali", "Sara", "Reza"],
            deck_count=1,
            difficulty="hard",
            max_repeats=1,
            joker_count=4,
        )

    assert game["joker_count"] == 4
    assert game["max_cards"] == 18


def test_create_game_rejects_duplicate_players():
    with pytest.raises(ValueError):
        create_game(
            ["Ali", "Sara", "Ali"],
            1,
            "normal",
            2,
        )


def test_create_game_rejects_normal_game_with_jokers():
    with pytest.raises(ValueError):
        create_game(
            ["Ali", "Sara"],
            1,
            "normal",
            2,
            joker_count=2,
        )


def test_create_game_rejects_invalid_difficulty():
    with pytest.raises(ValueError):
        create_game(
            ["Ali", "Sara"],
            1,
            "easy",
            2,
        )
