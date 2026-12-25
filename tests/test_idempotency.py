
from src.telegram_bot.idempotency import (
    is_valid_update_id,
    is_update_processed,
    mark_update_processed,
)


def test_valid_update_id():
    assert is_valid_update_id(123)


def test_zero_is_valid_update_id():
    assert is_valid_update_id(0)


def test_negative_update_id_is_invalid():
    assert not is_valid_update_id(-1)


def test_string_update_id_is_invalid():
    assert not is_valid_update_id("123")


def test_boolean_update_id_is_invalid():
    assert not is_valid_update_id(True)


def test_update_is_not_processed_initially():
    processed = set()

    assert not is_update_processed(123, processed)


def test_mark_update_processed():
    processed = set()

    mark_update_processed(123, processed)

    assert is_update_processed(123, processed)


def test_marking_same_update_twice_keeps_one_id():
    processed = set()

    mark_update_processed(123, processed)
    mark_update_processed(123, processed)

    assert len(processed) == 1
