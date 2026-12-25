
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
