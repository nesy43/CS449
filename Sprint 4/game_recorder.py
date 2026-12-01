import json
from pathlib import Path
from copy import deepcopy

from board import create_board, count_pegs, PEG, EMPTY, BLOCK
from moves import get_valid_moves, make_move


FORMAT_VERSION = 2


def save_game(filename, board_type, size, events):
    """Save moves and randomization events in chronological order."""

    data = {
        "format": "peg-solitaire-replay",
        "version": FORMAT_VERSION,
        "board_type": board_type,
        "size": size,
        "events": events
    }

    path = Path(filename)

    with path.open("w", encoding="utf-8") as output:
        json.dump(data, output, indent=2)
        output.write("\n")

    return path


def load_game(filename):
    """Load and validate a replay file."""

    with Path(filename).open("r", encoding="utf-8") as source:
        data = json.load(source)

    if not isinstance(data, dict):
        raise ValueError("Invalid replay file.")

    required = {"format", "version", "board_type", "size"}

    if not required.issubset(data):
        raise ValueError("Replay file is missing required fields.")

    if data["format"] != "peg-solitaire-replay":
        raise ValueError("This is not a Peg Solitaire replay file.")

    version = data["version"]

    # Support older replay files that contain only moves.
    if version == 1:
        if not isinstance(data.get("moves"), list):
            raise ValueError("Replay moves must be a list.")

        data["events"] = [
            {"type": "move", "data": move}
            for move in data["moves"]
        ]

    elif version == FORMAT_VERSION:
        if not isinstance(data.get("events"), list):
            raise ValueError("Replay events must be a list.")

    else:
        raise ValueError("Unsupported replay file version.")

    return data


def replay_game(filename, on_move=None):
    """Replay moves and randomization events."""

    data = load_game(filename)
    board = create_board(data["board_type"], data["size"])
    history = []

    for number, event in enumerate(data["events"], start=1):

        if not isinstance(event, dict):
            raise ValueError(f"Invalid event at position {number}.")

        event_type = event.get("type")
        event_data = event.get("data")

        if event_type == "move":
            if not isinstance(event_data, list) or len(event_data) != 4:
                raise ValueError(f"Invalid move format at event {number}.")

            move = tuple(event_data)

            legal_moves = get_valid_moves(board, data["board_type"])

            if move not in legal_moves:
                raise ValueError(
                    f"Recorded move {number} is not legal: {move}"
                )

            if not make_move(board, data["board_type"], move):
                raise ValueError(f"Could not apply move {number}.")

            history.append(move)

        elif event_type == "randomize":
            board = validate_randomized_board(
                event_data, board, data["size"]
            )

        else:
            raise ValueError(f"Unknown event type at event {number}.")

        if on_move is not None:
            on_move(deepcopy(board), event_data, number)

    return board, history


def validate_randomized_board(candidate, current_board, size):
    """Validate and return a recorded randomized board."""

    if not isinstance(candidate, list) or len(candidate) != size:
        raise ValueError("Invalid randomized board dimensions.")

    if any(not isinstance(row, list) or len(row) != size for row in candidate):
        raise ValueError("Invalid randomized board dimensions.")

    allowed_cells = (PEG, EMPTY, BLOCK)

    if any(cell not in allowed_cells for row in candidate for cell in row):
        raise ValueError("Randomized board contains an invalid cell.")

    for row in range(size):
        for col in range(size):
            if candidate[row][col] == BLOCK:
                if current_board[row][col] != BLOCK:
                    raise ValueError("Randomized board has invalid blocked cells.")
            elif current_board[row][col] == BLOCK:
                raise ValueError("Randomized board changed the board shape.")

    if count_pegs(candidate) != count_pegs(current_board):
        raise ValueError("Randomization changed the number of pegs.")

    return deepcopy(candidate)
