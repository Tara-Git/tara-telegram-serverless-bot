def calculate_score(bid: int, tricks_won: int) -> int:
    """
    Calculate a player's score for one round.

    Correct prediction: 10 + tricks won.
    Incorrect prediction: tricks won only.
    """
    if bid == tricks_won:
        return 10 + tricks_won

    return tricks_won
