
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
