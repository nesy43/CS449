import random
from copy import deepcopy

from board import PEG, EMPTY, BLOCK, count_pegs


def randomize_existing_board(board, board_type=None, seed=None):
    """Randomly rearrange the existing pegs without changing their count."""

    if not isinstance(board, list) or not board:
        raise ValueError("Invalid board.")

    size = len(board)

    if any(not isinstance(row, list) or len(row) != size for row in board):
        raise ValueError("Board must be a square matrix.")

    if any(cell not in (PEG, EMPTY, BLOCK) for row in board for cell in row):
        raise ValueError("Board contains an invalid cell.")

    peg_total = count_pegs(board)

    playable_positions = [
        (row, col)
        for row in range(size)
        for col in range(size)
        if board[row][col] != BLOCK
    ]

    if peg_total > len(playable_positions):
        raise ValueError("There are more pegs than playable positions.")

    rng = random.Random(seed)

    randomized = [
        [BLOCK if cell == BLOCK else EMPTY for cell in row]
        for row in board
    ]

    selected_positions = rng.sample(playable_positions, peg_total)

    for row, col in selected_positions:
        randomized[row][col] = PEG

    return randomized
