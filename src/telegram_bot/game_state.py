
import random


def select_first_governor(players: list[str]) -> str:
    """
    Randomly select the first governor.
    """
    if not players:
        raise ValueError("At least one player is required.")

    if len(set(players)) != len(players):
        raise ValueError("Player names must be unique.")

    return random.choice(players)


def get_next_governor(
    players: list[str],
    current_governor: str,
) -> str:
    """
    Select the next governor in the players' original order.
    """
    if not players:
        raise ValueError("At least one player is required.")

    if len(set(players)) != len(players):
        raise ValueError("Player names must be unique.")

    if current_governor not in players:
        raise ValueError("Current governor must be a player.")

    current_index = players.index(current_governor)
    next_index = (current_index + 1) % len(players)

    return players[next_index]


from src.telegram_bot.game import (
    calculate_max_cards,
    generate_rounds,
)

def create_game(
    players: list[str],
    deck_count: int,
    difficulty: str,
    max_repeats: int,
    joker_count: int = 0,
) -> dict:
    """
    Create a new game and initialize its state.
    """

    if not isinstance(players, list) or len(players) < 2:
        raise ValueError("At least two players are required.")

    if any(not isinstance(player, str) or not player.strip() for player in players):
        raise ValueError("Player names must be non-empty strings.")

    if len(set(players)) != len(players):
        raise ValueError("Player names must be unique.")

    if difficulty not in ("normal", "hard"):
        raise ValueError("Difficulty must be normal or hard.")

    if difficulty == "normal" and joker_count != 0:
        raise ValueError("Normal difficulty does not allow jokers.")

    if difficulty == "hard":
        if (
            not isinstance(joker_count, int)
            or isinstance(joker_count, bool)
            or joker_count < 0
        ):
            raise ValueError("Joker count must be a non-negative integer.")

    max_cards = calculate_max_cards(
        player_count=len(players),
        deck_count=deck_count,
        joker_count=joker_count,
    )

    rounds = generate_rounds(
        max_cards=max_cards,
        max_repeats=max_repeats,
    )

    governor = select_first_governor(players)

    return {
        "players": players.copy(),
        "deck_count": deck_count,
        "difficulty": difficulty,
        "joker_count": joker_count,
        "max_repeats": max_repeats,
        "max_cards": max_cards,
        "rounds": rounds,
        "current_round_index": 0,
        "current_round": rounds[0],
        "governor": governor,
        "scores": {player: 0 for player in players},
        "round_history": [],
        "status": "active",
    }
