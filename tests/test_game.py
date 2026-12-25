from src.telegram_bot.game import calculate_score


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
