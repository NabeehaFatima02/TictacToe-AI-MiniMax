"""
game.py — Board logic and win detection for Tic-Tac-Toe AI.
"""

# Every winning line as (row, col) triples
WIN_LINES = [
    ((0,0),(0,1),(0,2)),  # rows
    ((1,0),(1,1),(1,2)),
    ((2,0),(2,1),(2,2)),
    ((0,0),(1,0),(2,0)),  # columns
    ((0,1),(1,1),(2,1)),
    ((0,2),(1,2),(2,2)),
    ((0,0),(1,1),(2,2)),  # diagonals
    ((0,2),(1,1),(2,0)),
]


def check_winner(board):
    """
    Return the winning symbol ('X' or 'O'), 'Draw', or None if the game
    is still in progress.  Also returns the winning line as a second value
    so the UI can highlight it.

    Returns: (result, winning_line)
        result       — 'X' | 'O' | 'Draw' | None
        winning_line — tuple of (row,col) tuples (from WIN_LINES), or ()
                       Returned directly without copying — zero allocation
                       on the hot Minimax path.
    """
    for line in WIN_LINES:
        a, b, c = line
        if (board[a[0]][a[1]] != "" and
                board[a[0]][a[1]] == board[b[0]][b[1]] == board[c[0]][c[1]]):
            return board[a[0]][a[1]], line  # line is already a tuple — no allocation needed

    if all(board[r][c] != "" for r in range(3) for c in range(3)):
        return "Draw", ()

    return None, ()


def available_moves(board):
    """Return list of (row, col) for every empty cell."""
    return [(r, c) for r in range(3) for c in range(3) if board[r][c] == ""]
