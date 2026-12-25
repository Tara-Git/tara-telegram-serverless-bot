from src.telegram_bot.game import (
    calculate_score,
    calculate_max_cards,
    generate_rounds,
    validate_bid,
    calculate_round_results,
    get_forbidden_governor_bid,
)


def test_correct_prediction():
    assert calculate_score(2, 2) == 12


def test_wrong_prediction_with_zero_tricks():
    assert calculate_score(2, 0) == 0


def test_wrong_prediction_with_one_trick():
    assert calculate_score(2, 1) == 1


def test_correct_zero_prediction():
    assert calculate_score(0, 0) == 10


def test_correct_three_prediction():
    assert calculate_score(3, 3) == 13

def test_max_cards_for_six_players_one_deck():
    assert calculate_max_cards(6, 1) == 8


def test_max_cards_for_four_players_one_deck():
    assert calculate_max_cards(4, 1) == 13


def test_max_cards_for_six_players_two_decks():
    assert calculate_max_cards(6, 2) == 17


def test_max_cards_with_jokers():
    assert calculate_max_cards(6, 1, 2) == 9


def test_invalid_player_count():
    import pytest

    with pytest.raises(ValueError):
        calculate_max_cards(1, 1)


def test_invalid_deck_count():
    import pytest

    with pytest.raises(ValueError):
        calculate_max_cards(6, 0)

def test_rounds_with_maximum_repeated_twice():
    assert generate_rounds(3, 2) == [1, 2, 3, 3, 2, 1]


def test_rounds_with_maximum_once():
    assert generate_rounds(3, 1) == [1, 2, 3, 2, 1]


def test_rounds_with_one_card():
    assert generate_rounds(1, 2) == [1, 1]


def test_invalid_max_cards():
    import pytest

    with pytest.raises(ValueError):
        generate_rounds(0)


def test_invalid_max_repeats():
    import pytest

    with pytest.raises(ValueError):
        generate_rounds(3, 3)

def test_valid_normal_bid():
    assert validate_bid(2, 3, [1]) is True


def test_governor_cannot_make_total_equal_cards():
    assert validate_bid(1, 3, [1, 1], True) is False


def test_governor_can_make_different_total():
    assert validate_bid(2, 3, [1, 1], True) is True


def test_bid_cannot_exceed_cards():
    assert validate_bid(4, 3, []) is False


def test_negative_bid_is_invalid():
    assert validate_bid(-1, 3, []) is False


def test_invalid_previous_bid_is_rejected():
    assert validate_bid(1, 3, [4]) is False


def test_zero_bid_is_valid():
    assert validate_bid(0, 3, []) is True

import pytest


def test_forbidden_governor_bid():
    assert get_forbidden_governor_bid(3, [1, 1]) == 1


def test_forbidden_governor_bid_can_be_zero():
    assert get_forbidden_governor_bid(3, [3, 0]) == 0


def test_forbidden_governor_bid_can_be_maximum():
    assert get_forbidden_governor_bid(3, [0, 0]) == 3


def test_no_forbidden_governor_bid():
    assert get_forbidden_governor_bid(3, [2, 2]) is None


def test_forbidden_governor_bid_rejects_invalid_input():
    with pytest.raises(ValueError):
        get_forbidden_governor_bid(3, [1, -1])


def test_round_results():
    players = ["Ali", "Sara", "Reza"]
    bids = {"Ali": 2, "Sara": 1, "Reza": 1}
    tricks = {"Ali": 2, "Sara": 0, "Reza": 1}

    results = calculate_round_results(
        players, bids, tricks, 3,
        governor="Reza",
        bidding_order=["Ali", "Sara", "Reza"],
    )

    assert results["Ali"]["score"] == 12
    assert results["Sara"]["score"] == 0
    assert results["Reza"]["score"] == 11


def test_round_results_include_bids_and_tricks():
    players = ["Ali", "Sara"]
    bids = {"Ali": 1, "Sara": 2}
    tricks = {"Ali": 1, "Sara": 1}

    results = calculate_round_results(
        players, bids, tricks, 2,
        governor="Sara",
        bidding_order=["Ali", "Sara"],
    )

    assert results["Ali"]["bid"] == 1
    assert results["Ali"]["tricks_won"] == 1
    assert results["Sara"]["bid"] == 2
    assert results["Sara"]["tricks_won"] == 1


def test_round_results_reject_duplicate_players():
    with pytest.raises(ValueError):
        calculate_round_results(
            ["Ali", "Ali"], {"Ali": 1}, {"Ali": 1}, 1,
            "Ali", ["Ali"],
        )


def test_round_results_require_all_players():
    with pytest.raises(ValueError):
        calculate_round_results(
            ["Ali", "Sara"],
            {"Ali": 1},
            {"Ali": 1, "Sara": 0},
            1,
            "Sara",
            ["Ali", "Sara"],
        )


def test_round_results_require_valid_total_tricks():
    with pytest.raises(ValueError):
        calculate_round_results(
            ["Ali", "Sara"],
            {"Ali": 0, "Sara": 2},
            {"Ali": 0, "Sara": 0},
            2,
            "Sara",
            ["Ali", "Sara"],
        )


def test_round_results_reject_invalid_bid():
    with pytest.raises(ValueError):
        calculate_round_results(
            ["Ali", "Sara"],
            {"Ali": -1, "Sara": 2},
            {"Ali": 1, "Sara": 1},
            2,
            "Sara",
            ["Ali", "Sara"],
        )


def test_round_results_reject_invalid_tricks():
    with pytest.raises(ValueError):
        calculate_round_results(
            ["Ali", "Sara"],
            {"Ali": 1, "Sara": 2},
            {"Ali": -1, "Sara": 3},
            2,
            "Sara",
            ["Ali", "Sara"],
        )


def test_round_results_reject_governor_not_bidding_last():
    with pytest.raises(ValueError):
        calculate_round_results(
            ["Ali", "Sara", "Reza"],
            {"Ali": 1, "Sara": 1, "Reza": 2},
            {"Ali": 1, "Sara": 1, "Reza": 1},
            3,
            "Reza",
            ["Ali", "Reza", "Sara"],
        )


def test_round_results_reject_forbidden_governor_bid():
    with pytest.raises(ValueError):
        calculate_round_results(
            ["Ali", "Sara", "Reza"],
            {"Ali": 1, "Sara": 1, "Reza": 1},
            {"Ali": 1, "Sara": 1, "Reza": 1},
            3,
            "Reza",
            ["Ali", "Sara", "Reza"],
        )

def test_all_players_can_bid_maximum():
    players = ["Ali", "Sara", "Reza"]

    bids = {
        "Ali": 3,
        "Sara": 3,
        "Reza": 3,
    }

    tricks = {
        "Ali": 1,
        "Sara": 1,
        "Reza": 1,
    }

    results = calculate_round_results(
        players,
        bids,
        tricks,
        3,
        governor="Reza",
        bidding_order=["Ali", "Sara", "Reza"],
    )

    assert results["Ali"]["score"] == 1
    assert results["Sara"]["score"] == 1
    assert results["Reza"]["score"] == 1


def test_governor_can_bid_when_previous_sum_exceeds_cards():
    assert get_forbidden_governor_bid(3, [3, 3]) is None


def test_governor_can_bid_zero_when_previous_sum_exceeds_cards():
    players = ["Ali", "Sara", "Reza"]

    bids = {
        "Ali": 3,
        "Sara": 3,
        "Reza": 0,
    }

    tricks = {
        "Ali": 1,
        "Sara": 1,
        "Reza": 1,
    }

    results = calculate_round_results(
        players,
        bids,
        tricks,
        3,
        governor="Reza",
        bidding_order=["Ali", "Sara", "Reza"],
    )

    assert results["Reza"]["score"] == 0
