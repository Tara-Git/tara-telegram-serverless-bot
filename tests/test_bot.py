from src.bot import main


def test_main_exists():
    assert callable(main)


def test_main_returns_none():
    assert main() is None
