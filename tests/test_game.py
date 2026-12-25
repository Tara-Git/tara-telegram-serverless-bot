from src.telegram_bot.game import (
    calculate_score,
    calculate_max_cards,
    generate_rounds,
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
