
from unittest.mock import patch

import pytest

from src.telegram_bot.game_state import (
    create_game,
    get_next_governor,
    select_first_governor,
    get_next_bidder,
    submit_bid,
)

from src.telegram_bot.game_state import complete_round

from src.telegram_bot.game_state import get_game_standings

from src.telegram_bot.game_state import stop_game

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

def make_test_game():
    with patch(
        "src.telegram_bot.game_state.random.choice",
        return_value="Sara",
    ):
        game = create_game(
            players=["Ali", "Sara", "Reza"],
            deck_count=1,
            difficulty="normal",
            max_repeats=1,
        )

    game["current_round"] = 3
    return game


def test_get_next_bidder_order():
    game = make_test_game()

    assert game["bidding_order"] == ["Reza", "Ali", "Sara"]
    assert get_next_bidder(game)["player"] == "Reza"


def test_get_next_bidder_shows_forbidden_bid():
    game = make_test_game()

    game["bids"] = {
        "Reza": 1,
        "Ali": 1,
    }

    result = get_next_bidder(game)

    assert result["player"] == "Sara"
    assert result["forbidden_bid"] == 1


def test_submit_valid_bid():
    game = make_test_game()

    submit_bid(game, "Reza", 1)

    assert game["bids"]["Reza"] == 1


def test_submit_bid_rejects_wrong_player():
    game = make_test_game()

    with pytest.raises(ValueError):
        submit_bid(game, "Ali", 1)

    assert game["bids"] == {}


def test_submit_bid_rejects_forbidden_governor_bid():
    game = make_test_game()

    game["bids"] = {
        "Reza": 1,
        "Ali": 1,
    }

    with pytest.raises(ValueError):
        submit_bid(game, "Sara", 1)

    assert "Sara" not in game["bids"]


def test_submit_bid_accepts_governor_bid_above_forbidden_sum():
    game = make_test_game()

    submit_bid(game, "Reza", 3)
    submit_bid(game, "Ali", 3)
    submit_bid(game, "Sara", 3)

    assert game["bidding_complete"] is True


def test_get_next_bidder_after_bidding_complete():
    game = make_test_game()

    submit_bid(game, "Reza", 0)
    submit_bid(game, "Ali", 0)
    submit_bid(game, "Sara", 0)

    result = get_next_bidder(game)

    assert result["player"] is None
    assert result["forbidden_bid"] is None

def test_complete_round_updates_scores():
    game = make_test_game()

    game["current_round_index"] = game["rounds"].index(3)
    game["current_round"] = 3

    submit_bid(game, "Reza", 1)
    submit_bid(game, "Ali", 1)
    submit_bid(game, "Sara", 0)

    tricks_won = {
        "Reza": 1,
        "Ali": 0,
        "Sara": 2,
    }

    complete_round(game, tricks_won)

    assert game["scores"] == {
        "Ali": 0,
        "Sara": 2,
        "Reza": 11,
    }


def test_complete_round_saves_history():
    game = make_test_game()

    game["current_round_index"] = game["rounds"].index(3)
    game["current_round"] = 3

    submit_bid(game, "Reza", 1)
    submit_bid(game, "Ali", 1)
    submit_bid(game, "Sara", 0)

    tricks_won = {
        "Reza": 1,
        "Ali": 0,
        "Sara": 2,
    }

    complete_round(game, tricks_won)

    assert len(game["round_history"]) == 1
    assert game["round_history"][0]["governor"] == "Sara"
    assert game["round_history"][0]["tricks_won"] == tricks_won


def test_complete_round_advances_to_next_round():
    game = make_test_game()

    game["current_round_index"] = game["rounds"].index(3)
    game["current_round"] = 3

    submit_bid(game, "Reza", 1)
    submit_bid(game, "Ali", 1)
    submit_bid(game, "Sara", 0)

    complete_round(
        game,
        {"Reza": 1, "Ali": 0, "Sara": 2},
    )

    assert game["current_round_index"] == game["rounds"].index(3) + 1
    assert game["bids"] == {}
    assert game["bidding_complete"] is False


def test_complete_round_rejects_incomplete_bidding():
    game = make_test_game()

    with pytest.raises(ValueError):
        complete_round(
            game,
            {"Reza": 1, "Ali": 1, "Sara": 1},
        )


def test_complete_round_rejects_invalid_tricks():
    game = make_test_game()

    game["current_round_index"] = game["rounds"].index(3)
    game["current_round"] = 3

    submit_bid(game, "Reza", 1)
    submit_bid(game, "Ali", 1)
    submit_bid(game, "Sara", 0)

    with pytest.raises(ValueError):
        complete_round(
            game,
            {"Reza": 1, "Ali": 1, "Sara": 0},
        )

def test_game_standings_orders_players_by_score():
    game = make_test_game()

    game["scores"] = {
        "Ali": 20,
        "Sara": 35,
        "Reza": 15,
    }

    standings = get_game_standings(game)

    assert standings == [
        {"player": "Sara", "score": 35, "rank": 1},
        {"player": "Ali", "score": 20, "rank": 2},
        {"player": "Reza", "score": 15, "rank": 3},
    ]


def test_game_standings_supports_tied_ranks():
    game = make_test_game()

    game["scores"] = {
        "Ali": 20,
        "Sara": 35,
        "Reza": 35,
    }

    standings = get_game_standings(game)

    assert standings == [
        {"player": "Sara", "score": 35, "rank": 1},
        {"player": "Reza", "score": 35, "rank": 1},
        {"player": "Ali", "score": 20, "rank": 3},
    ]


def test_game_standings_does_not_change_game_scores():
    game = make_test_game()

    original_scores = game["scores"].copy()

    get_game_standings(game)

    assert game["scores"] == original_scores

def test_stop_game_changes_status():
    game = make_test_game()

    stop_game(game)

    assert game["status"] == "stopped"


def test_stop_game_preserves_scores():
    game = make_test_game()

    game["scores"] = {
        "Ali": 20,
        "Sara": 35,
        "Reza": 15,
    }

    stop_game(game)

    assert game["scores"] == {
        "Ali": 20,
        "Sara": 35,
        "Reza": 15,
    }


def test_stop_game_saves_final_standings():
    game = make_test_game()

    game["scores"] = {
        "Ali": 20,
        "Sara": 35,
        "Reza": 15,
    }

    stop_game(game)

    assert game["final_standings"][0] == {
        "player": "Sara",
        "score": 35,
        "rank": 1,
    }


def test_stop_game_rejects_already_stopped_game():
    game = make_test_game()

    stop_game(game)

    with pytest.raises(ValueError):
        stop_game(game)


def test_stop_game_preserves_round_history():
    game = make_test_game()

    game["round_history"] = [
        {"round_number": 1, "cards_per_player": 1}
    ]

    stop_game(game)

    assert len(game["round_history"]) == 1
