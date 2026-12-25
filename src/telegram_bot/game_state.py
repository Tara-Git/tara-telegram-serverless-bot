from src.telegram_bot.game import (
    calculate_max_cards,
    generate_rounds,
    get_forbidden_governor_bid,
    validate_bid,
)
import random

from src.telegram_bot.game import (
    calculate_max_cards,
    generate_rounds,
    get_forbidden_governor_bid,
    validate_bid,
    calculate_round_results,
)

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
        "bids": {},
        "bidding_order": (
           players[players.index(governor) + 1:]
           + players[:players.index(governor)]
           + [governor]
        ),
        "bidding_complete": False,
    }

def get_next_bidder(game: dict) -> dict:
    """
    Return the next player who must submit a bid.

    Also return the forbidden bid when it is the governor's turn.
    """
    if game["bidding_complete"]:
        return {
            "player": None,
            "forbidden_bid": None,
        }

    order = game["bidding_order"]
    bids = game["bids"]

    if len(bids) >= len(order):
        raise ValueError("Invalid bidding state.")

    player = order[len(bids)]
    forbidden_bid = None

    if player == game["governor"]:
        previous_bids = [
            bids[name]
            for name in order[:-1]
        ]

        forbidden_bid = get_forbidden_governor_bid(
            game["current_round"],
            previous_bids,
        )

    return {
        "player": player,
        "forbidden_bid": forbidden_bid,
    }

def submit_bid(
    game: dict,
    player: str,
    bid: int,
) -> dict:
    """
    Validate and save a player's bid.
    """
    if game["bidding_complete"]:
        raise ValueError("Bidding is already complete.")

    next_turn = get_next_bidder(game)

    if player != next_turn["player"]:
        raise ValueError("It is not this player's turn.")

    if (
        not isinstance(bid, int)
        or isinstance(bid, bool)
        or bid < 0
        or bid > game["current_round"]
    ):
        raise ValueError("Invalid bid.")

    previous_bids = [
        game["bids"][name]
        for name in game["bidding_order"]
        if name in game["bids"]
    ]

    is_governor = player == game["governor"]

    if not validate_bid(
        bid=bid,
        cards_per_player=game["current_round"],
        previous_bids=previous_bids,
        is_governor=is_governor,
    ):
        forbidden = next_turn["forbidden_bid"]

        if is_governor and forbidden is not None:
            raise ValueError(
                f"Governor cannot bid {forbidden}."
            )

        raise ValueError("Invalid bid.")

    game["bids"][player] = bid

    if len(game["bids"]) == len(game["players"]):
        game["bidding_complete"] = True

    return game

def get_next_bidder(game: dict) -> dict:
    if game["bidding_complete"]:
        return {"player": None, "forbidden_bid": None}

    order = game["bidding_order"]
    bids = game["bids"]

    if len(bids) >= len(order):
        raise ValueError("Invalid bidding state.")

    player = order[len(bids)]
    forbidden_bid = None

    if player == game["governor"]:
        previous_bids = [
            bids[name] for name in order[:-1]
        ]

        forbidden_bid = get_forbidden_governor_bid(
            game["current_round"],
            previous_bids,
        )

    return {
        "player": player,
        "forbidden_bid": forbidden_bid,
    }


def submit_bid(game: dict, player: str, bid: int) -> dict:
    if game["bidding_complete"]:
        raise ValueError("Bidding is already complete.")

    next_turn = get_next_bidder(game)

    if player != next_turn["player"]:
        raise ValueError("It is not this player's turn.")

    if (
        not isinstance(bid, int)
        or isinstance(bid, bool)
        or bid < 0
        or bid > game["current_round"]
    ):
        raise ValueError("Invalid bid.")

    previous_bids = [
        game["bids"][name]
        for name in game["bidding_order"]
        if name in game["bids"]
    ]

    is_governor = player == game["governor"]

    if not validate_bid(
        bid=bid,
        cards_per_player=game["current_round"],
        previous_bids=previous_bids,
        is_governor=is_governor,
    ):
        raise ValueError("Invalid bid.")

    game["bids"][player] = bid

    if len(game["bids"]) == len(game["players"]):
        game["bidding_complete"] = True

    return game


def complete_round(game: dict, tricks_won: dict[str, int]) -> dict:
    if game["status"] != "active":
        raise ValueError("Game is not active.")

    if not game["bidding_complete"]:
        raise ValueError("Bidding is not complete.")

    results = calculate_round_results(
        players=game["players"],
        bids=game["bids"],
        tricks_won=tricks_won,
        cards_per_player=game["current_round"],
        governor=game["governor"],
        bidding_order=game["bidding_order"],
    )

    round_record = {
        "round_number": game["current_round_index"] + 1,
        "cards_per_player": game["current_round"],
        "governor": game["governor"],
        "bids": game["bids"].copy(),
        "tricks_won": tricks_won.copy(),
        "results": results,
    }

    game["round_history"].append(round_record)

    for player in game["players"]:
        game["scores"][player] += results[player]["score"]

    if game["current_round_index"] + 1 >= len(game["rounds"]):
        game["status"] = "completed"
        return game

    game["current_round_index"] += 1
    game["current_round"] = game["rounds"][game["current_round_index"]]

    game["governor"] = get_next_governor(
        game["players"],
        game["governor"],
    )

    governor_index = game["players"].index(game["governor"])

    game["bidding_order"] = (
        game["players"][governor_index + 1:]
        + game["players"][:governor_index]
        + [game["governor"]]
    )

    game["bids"] = {}
    game["bidding_complete"] = False

    return game

def get_game_standings(game: dict) -> list[dict]:
    standings = []

    for player in game["players"]:
        standings.append({
            "player": player,
            "score": game["scores"][player],
        })

    standings.sort(
        key=lambda item: item["score"],
        reverse=True,
    )

    rank = 0
    previous_score = None

    for index, item in enumerate(standings):
        if item["score"] != previous_score:
            rank = index + 1
            previous_score = item["score"]

        item["rank"] = rank

    return standings

def stop_game(game: dict) -> dict:
    if game["status"] != "active":
        raise ValueError("Game is not active.")

    game["status"] = "stopped"

    game["final_standings"] = get_game_standings(game)

    return game
