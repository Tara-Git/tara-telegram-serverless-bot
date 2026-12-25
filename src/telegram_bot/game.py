def calculate_score(bid: int, tricks_won: int) -> int:
    """
    Calculate a player's score for one round.

    Correct prediction: 10 + tricks won.
    Incorrect prediction: tricks won only.
    """
    if bid == tricks_won:
        return 10 + tricks_won

    return tricks_won
    
def calculate_max_cards(
    player_count: int,
    deck_count: int,
    joker_count: int = 0,
) -> int:
    if player_count < 2:
        raise ValueError("At least 2 players are required.")

    if deck_count < 1:
        raise ValueError("At least 1 deck is required.")

    if joker_count < 0:
        raise ValueError("Joker count cannot be negative.")

    total_cards = (deck_count * 52) + joker_count

    return total_cards // player_count

def generate_rounds(
    max_cards: int,
    max_repeats: int = 2,
) -> list[int]:
    if max_cards < 1:
        raise ValueError("Maximum cards must be at least 1.")

    if max_repeats not in (1, 2):
        raise ValueError("Maximum repeats must be 1 or 2.")

    rounds = list(range(1, max_cards + 1))

    if max_repeats == 2:
        rounds.append(max_cards)

    rounds.extend(range(max_cards - 1, 0, -1))

    return rounds
    
def validate_bid(
    bid: int,
    cards_per_player: int,
    previous_bids: list[int],
    is_governor: bool = False,
) -> bool:
    if bid < 0:
        return False

    if bid > cards_per_player:
        return False

    if any(previous_bid < 0 or previous_bid > cards_per_player
           for previous_bid in previous_bids):
        return False

    if is_governor:
        if sum(previous_bids) + bid == cards_per_player:
            return False

    return True
