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

def get_forbidden_governor_bid(
    cards_per_player: int,
    previous_bids: list[int],
) -> int | None:
    """
    Return the only bid forbidden to the governor.
    Return None if no bid is forbidden.
    """
    if (
        not isinstance(cards_per_player, int)
        or isinstance(cards_per_player, bool)
        or cards_per_player < 1
    ):
        raise ValueError("Cards per player must be a positive integer.")

    if not isinstance(previous_bids, list):
        raise ValueError("Previous bids must be a list.")

    for bid in previous_bids:
        if (
            not isinstance(bid, int)
            or isinstance(bid, bool)
            or bid < 0
            or bid > cards_per_player
        ):
            raise ValueError("Previous bids must be valid integers.")

    forbidden_bid = cards_per_player - sum(previous_bids)

    if 0 <= forbidden_bid <= cards_per_player:
        return forbidden_bid

    return None


def calculate_round_results(
    players: list[str],
    bids: dict[str, int],
    tricks_won: dict[str, int],
    cards_per_player: int,
    governor: str,
    bidding_order: list[str],
) -> dict[str, dict[str, int]]:
    """
    Validate a completed round and calculate each player's score.

    The governor must bid last.
    The sum of all bids must not equal cards_per_player.
    """
    if not players:
        raise ValueError("At least one player is required.")

    if len(set(players)) != len(players):
        raise ValueError("Player names must be unique.")

    if (
        not isinstance(cards_per_player, int)
        or isinstance(cards_per_player, bool)
        or cards_per_player < 1
    ):
        raise ValueError("Cards per player must be a positive integer.")

    if governor not in players:
        raise ValueError("Governor must be one of the players.")

    if (
        len(bidding_order) != len(players)
        or set(bidding_order) != set(players)
    ):
        raise ValueError("Bidding order must include every player exactly once.")

    if bidding_order[-1] != governor:
        raise ValueError("The governor must bid last.")

    if set(bids) != set(players):
        raise ValueError("Every player must have exactly one bid.")

    if set(tricks_won) != set(players):
        raise ValueError("Every player must have exactly one tricks result.")

    for player in players:
        bid = bids[player]
        actual = tricks_won[player]

        if not isinstance(bid, int) or isinstance(bid, bool):
            raise ValueError("Bids must be integers.")

        if not isinstance(actual, int) or isinstance(actual, bool):
            raise ValueError("Tricks won must be integers.")

        if bid < 0 or bid > cards_per_player:
            raise ValueError("Invalid bid.")

        if actual < 0 or actual > cards_per_player:
            raise ValueError("Invalid tricks won.")

    if sum(bids.values()) == cards_per_player:
        raise ValueError("Total bids cannot equal cards per player.")

    if sum(tricks_won.values()) != cards_per_player:
        raise ValueError("Total tricks won must equal cards per player.")

    results = {}

    for player in players:
        bid = bids[player]
        actual = tricks_won[player]

        results[player] = {
            "bid": bid,
            "tricks_won": actual,
            "score": calculate_score(bid, actual),
        }

    return results
