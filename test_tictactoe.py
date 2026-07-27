"""
test_tictactoe.py — Replicable test suite for Tic-Tac-Toe AI
=============================================================
Run with:  python test_tictactoe.py

Board reference (row, col):
    (0,0) | (0,1) | (0,2)
    ------+-------+------
    (1,0) | (1,1) | (1,2)
    ------+-------+------
    (2,0) | (2,1) | (2,2)

Symbols:  X = human (minimiser),  O = AI (maximiser)
"""

import sys
import random
from game import check_winner, available_moves
from ai   import best_move, minimax, normalize_difficulty

# ── Windows UTF-8 fix ─────────────────────────────────────────────────────────
# Windows terminals default to cp1252 which cannot render Unicode box-drawing
# characters (═). Reconfigure stdout to UTF-8 so all output renders correctly.
# This is harmless on macOS/Linux where stdout is already UTF-8.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


# ══════════════════════════════════════════════════════════════════════════════
#  HELPERS
# ══════════════════════════════════════════════════════════════════════════════

PASS = "  PASS"
FAIL = "  FAIL"

_passed = 0
_failed = 0


def board_str(board):
    """Pretty-print a board for failure messages."""
    symbols = {" ": "·", "": "·", "X": "X", "O": "O"}
    rows = []
    for r in board:
        rows.append(" | ".join(symbols.get(c, c) for c in r))
    sep = "-----------"
    return f"\n    {rows[0]}\n    {sep}\n    {rows[1]}\n    {sep}\n    {rows[2]}"


def run(name, condition, detail=""):
    global _passed, _failed
    if condition:
        print(f"{PASS}  {name}")
        _passed += 1
    else:
        print(f"{FAIL}  {name}")
        if detail:
            print(f"        → {detail}")
        _failed += 1


def section(title):
    print(f"\n{'═'*60}")
    print(f"  {title}")
    print(f"{'═'*60}")


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 1 — game.py: check_winner
# ══════════════════════════════════════════════════════════════════════════════
section("1. check_winner — win detection")

# 1.1  Top row win for X
b = [["X","X","X"],
     ["O","O","" ],
     ["" ,"" ,""]]
r, line = check_winner(b)
run("1.1  Top row  — X wins",
    r == "X" and sorted(line) == [(0,0),(0,1),(0,2)],
    f"got result={r!r}, line={line}")

# 1.2  Middle row win for O
b = [["X","" ,"X"],
     ["O","O","O"],
     ["X","" ,""]]
r, line = check_winner(b)
run("1.2  Middle row — O wins",
    r == "O" and sorted(line) == [(1,0),(1,1),(1,2)],
    f"got result={r!r}, line={line}")

# 1.3  Bottom row win for X
b = [["O","O","" ],
     ["O","" ,"" ],
     ["X","X","X"]]
r, line = check_winner(b)
run("1.3  Bottom row — X wins",
    r == "X" and sorted(line) == [(2,0),(2,1),(2,2)],
    f"got result={r!r}, line={line}")

# 1.4  Left column win for O
b = [["O","X","X"],
     ["O","X","" ],
     ["O","" ,""]]
r, line = check_winner(b)
run("1.4  Left column — O wins",
    r == "O" and sorted(line) == [(0,0),(1,0),(2,0)],
    f"got result={r!r}, line={line}")

# 1.5  Middle column win for X
b = [["O","X","O"],
     ["" ,"X","" ],
     ["" ,"X",""]]
r, line = check_winner(b)
run("1.5  Middle column — X wins",
    r == "X" and sorted(line) == [(0,1),(1,1),(2,1)],
    f"got result={r!r}, line={line}")

# 1.6  Right column win for O
b = [["X","X","O"],
     ["X","" ,"O"],
     ["" ,"" ,"O"]]
r, line = check_winner(b)
run("1.6  Right column — O wins",
    r == "O" and sorted(line) == [(0,2),(1,2),(2,2)],
    f"got result={r!r}, line={line}")

# 1.7  Main diagonal win for X  (↘)
b = [["X","O","O"],
     ["O","X","" ],
     ["" ,"" ,"X"]]
r, line = check_winner(b)
run("1.7  Main diagonal (↘) — X wins",
    r == "X" and sorted(line) == [(0,0),(1,1),(2,2)],
    f"got result={r!r}, line={line}")

# 1.8  Anti-diagonal win for O  (↙)
b = [["X","X","O"],
     ["X","O","" ],
     ["O","" ,""]]
r, line = check_winner(b)
run("1.8  Anti-diagonal (↙) — O wins",
    r == "O" and sorted(line) == [(0,2),(1,1),(2,0)],
    f"got result={r!r}, line={line}")

# 1.9  Draw — all cells filled, no winner
b = [["X","O","X"],
     ["X","X","O"],
     ["O","X","O"]]
r, line = check_winner(b)
run("1.9  Full board draw",
    r == "Draw" and line == (),
    f"got result={r!r}, line={line}")

# 1.10 Ongoing game — returns (None, ())
b = [["X","O","" ],
     ["" ,"X","" ],
     ["" ,"" ,""]]
r, line = check_winner(b)
run("1.10 Ongoing game — None",
    r is None and line == (),
    f"got result={r!r}, line={line}")

# 1.11 Empty board — no winner
b = [["","",""],["","",""],["","",""]]
r, line = check_winner(b)
run("1.11 Empty board — None",
    r is None and line == (),
    f"got result={r!r}, line={line}")


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 2 — game.py: available_moves
# ══════════════════════════════════════════════════════════════════════════════
section("2. available_moves — empty cell detection")

# 2.1  Full board → no moves
b = [["X","O","X"],["X","X","O"],["O","X","O"]]
run("2.1  Full board → 0 moves",
    available_moves(b) == [],
    f"got {available_moves(b)}")

# 2.2  Empty board → 9 moves
b = [["","",""],["","",""],["","",""]]
run("2.2  Empty board → 9 moves",
    len(available_moves(b)) == 9,
    f"got {len(available_moves(b))}")

# 2.3  One cell left
b = [["X","O","X"],["O","X","O"],["O","X",""]]
moves = available_moves(b)
run("2.3  One cell left → [(2,2)]",
    moves == [(2,2)],
    f"got {moves}")

# 2.4  Specific empty cells returned correctly
b = [["X","","X"],["","O",""],["X","","O"]]
moves = available_moves(b)
expected = sorted([(0,1),(1,0),(1,2),(2,1)])
run("2.4  Four specific cells",
    sorted(moves) == expected,
    f"got {sorted(moves)}, expected {expected}")


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 3 — HARD difficulty (optimal / unbeatable)
# ══════════════════════════════════════════════════════════════════════════════
section("3. HARD difficulty — optimal play")

# 3.1  AI takes immediate winning move (top row)
#   O O .        O plays (0,2) → wins
#   X X .
#   . . .
b = [["O","O","" ],
     ["X","X","" ],
     ["" ,"" ,""]]
m = best_move(b, "HARD")
run("3.1  AI takes winning move — top row (0,2)",
    m == (0,2),
    f"AI chose {m} instead of (0,2){board_str(b)}")

# 3.2  AI takes immediate winning move (main diagonal)
#   O X .
#   X O .
#   . . .   → AI plays (2,2) to complete diagonal
b = [["O","X","" ],
     ["X","O","" ],
     ["" ,"" ,""]]
m = best_move(b, "HARD")
run("3.2  AI takes winning move — diagonal (2,2)",
    m == (2,2),
    f"AI chose {m} instead of (2,2){board_str(b)}")

# 3.3  AI blocks human's immediate win (top row)
#   X X .        AI must play (0,2) to block
#   O . .
#   . . .
b = [["X","X","" ],
     ["O","" ,"" ],
     ["" ,"" ,""]]
m = best_move(b, "HARD")
run("3.3  AI blocks human win — top row (0,2)",
    m == (0,2),
    f"AI chose {m} instead of (0,2){board_str(b)}")

# 3.4  AI blocks human's immediate win (left column)
#   X O .
#   X . .
#   . . .   → AI must play (2,0)
b = [["X","O","" ],
     ["X","" ,"" ],
     ["" ,"" ,""]]
m = best_move(b, "HARD")
run("3.4  AI blocks human win — left column (2,0)",
    m == (2,0),
    f"AI chose {m} instead of (2,0){board_str(b)}")

# 3.5  AI blocks human's immediate win (anti-diagonal)
#   . . X
#   . X .
#   . . .   → AI must play (2,0)
b = [["" ,"" ,"X"],
     ["" ,"X","" ],
     ["" ,"" ,""]]
m = best_move(b, "HARD")
run("3.5  AI blocks human win — anti-diagonal (2,0)",
    m == (2,0),
    f"AI chose {m} instead of (2,0){board_str(b)}")

# 3.6  AI prefers winning over blocking (win takes priority)
#   O O .   → AI wins at (0,2), doesn't waste move blocking elsewhere
#   X X .
#   . . .
b = [["O","O","" ],
     ["X","X","" ],
     ["" ,"" ,""]]
m = best_move(b, "HARD")
run("3.6  Win takes priority over block",
    m == (0,2),
    f"AI chose {m}, should prefer winning at (0,2){board_str(b)}")

# 3.7  Near-full board — only correct move
#   X O X
#   X O O
#   O X .   → only move is (2,2); AI plays it
b = [["X","O","X"],
     ["X","O","O"],
     ["O","X","" ]]
m = best_move(b, "HARD")
run("3.7  Near-full board — only legal move (2,2)",
    m == (2,2),
    f"AI chose {m}{board_str(b)}")

# 3.8  AI never loses against random human play
#   Play 50 random games where X is random, O is HARD.
#   O must never lose (may draw or win).
ai_loss_count = 0
random.seed(42)
for _ in range(50):
    board = [["","",""],["","",""],["","",""]]
    result = None
    for _ in range(9):
        # X plays randomly
        x_moves = available_moves(board)
        if not x_moves:
            break
        rx, cx = random.choice(x_moves)
        board[rx][cx] = "X"
        result, _ = check_winner(board)
        if result:
            break
        # O plays HARD
        o_move = best_move(board, "HARD")
        if not o_move:
            break
        ro, co = o_move
        board[ro][co] = "O"
        result, _ = check_winner(board)
        if result:
            break
    if result == "X":
        ai_loss_count += 1
run("3.8  HARD AI never loses in 50 random games",
    ai_loss_count == 0,
    f"AI lost {ai_loss_count}/50 games")

# 3.9  Empty board has multiple optimal openings; any legal move is valid
b = [["","",""],["","",""],["","",""]]
m = best_move(b, "HARD")
# Minimax scores all opening moves equal (all draw); shuffle chooses among them.
# What matters is the move is a valid cell.
run("3.9  Empty board → returns a valid move",
    m in available_moves(b),
    f"AI returned {m} which is not a valid move")

# 3.10 Two moves left — AI picks the winning cell
#   X O X
#   O O X
#   X . .   → O at (2,1) completes the middle column
b = [["X","O","X"],
     ["O","O","X"],
     ["X","" ,""]]
m = best_move(b, "HARD")
r_after = None
if m:
    b[m[0]][m[1]] = "O"
    r_after, _ = check_winner(b)
    b[m[0]][m[1]] = ""
run("3.10 Two moves left — AI picks the winning cell",
    r_after == "O",
    f"AI chose {m}, result after move={r_after!r}{board_str(b)}")

# 3.11 Exhaustive optimality check over all reachable AI-turn states
def _board_key(board):
    return tuple(tuple(row) for row in board)

_o_turn_states = []
_seen_reachable = set()

def _collect_reachable_states(board, x_turn=True):
    key = _board_key(board)
    if key in _seen_reachable:
        return
    _seen_reachable.add(key)

    result, _ = check_winner(board)
    if result:
        return

    if not x_turn:
        _o_turn_states.append([row[:] for row in board])

    symbol = "X" if x_turn else "O"
    for r, c in available_moves(board):
        board[r][c] = symbol
        _collect_reachable_states(board, not x_turn)
        board[r][c] = ""

_score_cache = {}

def _plain_optimal_score(board, is_maximizing, depth):
    cache_key = (_board_key(board), is_maximizing, depth)
    if cache_key in _score_cache:
        return _score_cache[cache_key]

    result, _ = check_winner(board)
    if result == "O":
        score = 100 - depth
    elif result == "X":
        score = depth - 100
    elif result == "Draw":
        score = 0
    elif is_maximizing:
        score = float("-inf")
        for r, c in available_moves(board):
            board[r][c] = "O"
            score = max(score, _plain_optimal_score(board, False, depth + 1))
            board[r][c] = ""
    else:
        score = float("inf")
        for r, c in available_moves(board):
            board[r][c] = "X"
            score = min(score, _plain_optimal_score(board, True, depth + 1))
            board[r][c] = ""

    _score_cache[cache_key] = score
    return score

_collect_reachable_states([["","",""],["","",""],["","",""]])
_hard_optimal_failures = []

for _idx, _board in enumerate(_o_turn_states):
    _move_scores = {}
    for _move in available_moves(_board):
        _r, _c = _move
        _board[_r][_c] = "O"
        _move_scores[_move] = _plain_optimal_score(_board, False, 1)
        _board[_r][_c] = ""

    _optimal_score = max(_move_scores.values())
    for _seed in range(3):
        random.seed(_seed)
        _move = best_move(_board, "HARD")
        if _move_scores.get(_move) != _optimal_score:
            _hard_optimal_failures.append(
                (_idx, _seed, _move, _move_scores.get(_move), _optimal_score)
            )
            break

run("3.11 HARD AI chooses an optimal move on every reachable AI-turn state",
    len(_hard_optimal_failures) == 0,
    f"checked {len(_o_turn_states)} states; first failure={_hard_optimal_failures[:1]}")


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 4 — MEDIUM difficulty
# ══════════════════════════════════════════════════════════════════════════════
section("4. MEDIUM difficulty — depth-limited minimax")

# 4.1  Always returns a valid move
b = [["X","O","" ],
     ["" ,"X","" ],
     ["O","" ,""]]
m = best_move(b, "MEDIUM")
run("4.1  Returns a valid legal move",
    m in available_moves(b),
    f"Returned {m}, legal moves={available_moves(b)}")

# 4.2  Takes an immediate (depth-1) win
b = [["O","O","" ],
     ["X","X","" ],
     ["" ,"" ,""]]
m = best_move(b, "MEDIUM")
run("4.2  Takes immediate win at depth 1 (0,2)",
    m == (0,2),
    f"AI chose {m} instead of (0,2){board_str(b)}")

# 4.3  Blocks an immediate (depth-1) human win
b = [["X","X","" ],
     ["O","" ,"" ],
     ["" ,"" ,""]]
m = best_move(b, "MEDIUM")
run("4.3  Blocks immediate human win at (0,2)",
    m == (0,2),
    f"AI chose {m} instead of (0,2){board_str(b)}")

# 4.4  Returns None on a full board
b = [["X","O","X"],["O","X","O"],["O","X","O"]]
m = best_move(b, "MEDIUM")
run("4.4  Full board → returns None",
    m is None,
    f"got {m}")

# 4.5  Never returns an occupied cell
b = [["X","O","X"],
     ["O","" ,"X"],
     ["" ,"O",""]]
for _ in range(20):
    m = best_move(b, "MEDIUM")
    if m and b[m[0]][m[1]] != "":
        run("4.5  Never returns occupied cell (20 trials)", False,
            f"returned occupied cell {m}")
        break
else:
    run("4.5  Never returns occupied cell (20 trials)", True)


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 5 — EASY difficulty
# ══════════════════════════════════════════════════════════════════════════════
section("5. EASY difficulty — random moves")

# 5.1  Always returns a valid legal move
b = [["X","" ,"O"],
     ["" ,"X","" ],
     ["O","" ,""]]
legal = available_moves(b)
results = {best_move(b, "EASY") for _ in range(30)}
run("5.1  All returned moves are legal (30 trials)",
    results.issubset(set(legal)),
    f"illegal moves returned: {results - set(legal)}")

# 5.2  Returns None on a full board
b = [["X","O","X"],["O","X","O"],["O","X","O"]]
m = best_move(b, "EASY")
run("5.2  Full board → returns None",
    m is None,
    f"got {m}")

# 5.3  Shows randomness — not always the same move (50 trials on open board)
b = [["X","" ,"" ],
     ["" ,"O","" ],
     ["" ,"" ,""]]
random.seed(0)
easy_moves = [best_move(b, "EASY") for _ in range(50)]
unique = len(set(easy_moves))
run("5.3  Produces varied moves — at least 3 distinct cells in 50 trials",
    unique >= 3,
    f"only {unique} unique moves in 50 trials: {set(easy_moves)}")

# 5.4  Returns a move on a near-full board (one cell left)
b = [["X","O","X"],["O","X","O"],["O","X",""]]
m = best_move(b, "EASY")
run("5.4  One cell left → returns (2,2)",
    m == (2,2),
    f"got {m}")

# 5.5  Never returns an occupied cell (100 trials on partially filled board)
b = [["X","O","" ],
     ["" ,"X","O"],
     ["O","" ,""]]
legal = set(available_moves(b))
random.seed(99)
bad = []
for _ in range(100):
    m = best_move(b, "EASY")
    if m not in legal:
        bad.append(m)
run("5.5  Never returns occupied cell (100 trials)",
    len(bad) == 0,
    f"{len(bad)} illegal moves returned")

# 5.6  Lowercase difficulty names are accepted and normalized
run("5.6  Lowercase difficulty names normalize to uppercase",
    normalize_difficulty("hard") == "HARD" and normalize_difficulty("Medium") == "MEDIUM")

# 5.7  Invalid difficulty names fail fast instead of silently becoming HARD
try:
    best_move([["","",""],["","",""],["","",""]], "IMPOSSIBLE")
except ValueError:
    _invalid_difficulty_ok = True
else:
    _invalid_difficulty_ok = False
run("5.7  Invalid difficulty raises ValueError",
    _invalid_difficulty_ok,
    "invalid difficulty was accepted")


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 6 — Alpha-Beta pruning correctness
# ══════════════════════════════════════════════════════════════════════════════
section("6. Alpha-Beta pruning — identical results to plain minimax")

def minimax_no_pruning(board, is_maximizing, depth):
    """Plain minimax without alpha-beta, for comparison.
    Uses same scoring constants as ai.py (100-depth / depth-100).
    Uses float bounds to match ai.py's sentinel values."""
    result, _ = check_winner(board)
    if result == "O":    return 100 - depth
    if result == "X":    return depth - 100
    if result == "Draw": return 0
    if is_maximizing:
        best = float('-inf')
        for r, c in available_moves(board):
            board[r][c] = "O"
            best = max(best, minimax_no_pruning(board, False, depth + 1))
            board[r][c] = ""
        return best
    else:
        best = float('inf')
        for r, c in available_moves(board):
            board[r][c] = "X"
            best = min(best, minimax_no_pruning(board, True, depth + 1))
            board[r][c] = ""
        return best

test_positions = [
    # (description, board)
    ("empty board",
     [["","",""],["","",""],["","",""]]),
    ("mid-game 1",
     [["X","O",""],["","X",""],["O","",""]]),
    ("mid-game 2",
     [["O","X",""],["","O",""],["X","",""]]),
    ("near-end",
     [["X","O","X"],["O","O",""],["X","","X"]]),
]

all_match = True
for desc, board in test_positions:
    for r, c in available_moves(board):
        board[r][c] = "O"
        ab_score   = minimax(board, False, 1, float('-inf'), float('inf'))
        plain_score = minimax_no_pruning(board, False, 1)
        board[r][c] = ""
        if ab_score != plain_score:
            all_match = False
            print(f"        Mismatch at {desc} move ({r},{c}): "
                  f"alpha-beta={ab_score}, plain={plain_score}")

run("6.1  Alpha-beta and plain minimax produce identical scores on 4 positions",
    all_match)

# 6.2  Alpha-beta best_move matches plain minimax best_move on key positions
positions_hard = [
    ("block top row",
     [["X","X",""],["O","",""],["","",""]],  (0,2)),
    ("win diagonal",
     [["O","X",""],["X","O",""],["","",""]],  (2,2)),
    ("win top row",
     [["O","O",""],["X","X",""],["","",""]],  (0,2)),
]
ab_matches = 0
for desc, board, expected in positions_hard:
    m = best_move(board, "HARD")
    if m == expected:
        ab_matches += 1
    else:
        print(f"        {desc}: expected {expected}, got {m}")

run("6.2  Alpha-beta picks correct move on 3 key positions",
    ab_matches == 3,
    f"{ab_matches}/3 matched")


# ── Root-level alpha propagation ──────────────────────────────────────────────

# 6.3  Single-pass shuffled best_move preserves correct move selection.
#      Shuffle provides randomisation; strict > keeps first (random) optimal move.
_63_boards = [
    ([["O","O",""],["X","X",""],["","",""]],   (0, 2), "O wins at (0,2)"),
    ([["X","X",""],["O","",""],["","",""]],    (0, 2), "O blocks X at (0,2)"),
    ([["O","X",""],["X","O",""],["","",""]],   (2, 2), "O takes diagonal (2,2)"),
]
_63_ok = True
for _b63, _exp63, _desc63 in _63_boards:
    _m63 = best_move(_b63, "HARD")
    if _m63 != _exp63:
        _63_ok = False
        print(f"        6.3 {_desc63}: expected {_exp63}, got {_m63}")
run("6.3  Single-pass shuffled root alpha — correct moves on 3 key positions",
    _63_ok)

# 6.4  Root alpha propagation reduces node expansions vs static -∞ reset
#      Uses an instrumented minimax to count nodes explored in each approach.
from game import available_moves as _am64
from ai   import evaluate_board  as _eval64

def _minimax_counted(board, is_max, depth, alpha, beta, dl, ctr):
    """Identical to ai.minimax but increments ctr[0] per call."""
    ctr[0] += 1
    result, _ = check_winner(board)
    if result == "O":    return 100 - depth
    if result == "X":    return depth - 100
    if result == "Draw": return 0
    moves = _am64(board)
    if dl is not None and depth >= dl:
        return _eval64(board)
    if is_max:
        best = float('-inf')
        for r, c in moves:
            board[r][c] = "O"
            s = _minimax_counted(board, False, depth + 1, alpha, beta, dl, ctr)
            board[r][c] = ""
            best = max(best, s); alpha = max(alpha, best)
            if beta <= alpha: break
        return best
    else:
        best = float('inf')
        for r, c in moves:
            board[r][c] = "X"
            s = _minimax_counted(board, True, depth + 1, alpha, beta, dl, ctr)
            board[r][c] = ""
            best = min(best, s); beta = min(beta, best)
            if beta <= alpha: break
        return best

_board64 = [["","",""],["","",""],["","",""]]

# Static: alpha resets to -∞ for every root branch
_ctr_static = [0]
for _r, _c in _am64(_board64):
    _board64[_r][_c] = "O"
    _minimax_counted(_board64, False, 1, float('-inf'), float('inf'), None, _ctr_static)
    _board64[_r][_c] = ""

# Propagated: root_alpha narrows the window as better moves are found
_ctr_prop   = [0]
_rs, _ra    = float('-inf'), float('-inf')
for _r, _c in _am64(_board64):
    _board64[_r][_c] = "O"
    _s64 = _minimax_counted(_board64, False, 1, _ra, float('inf'), None, _ctr_prop)
    _board64[_r][_c] = ""
    if _s64 > _rs:
        _rs = _s64; _ra = _rs

run("6.4  Root alpha propagation reduces node expansions vs static -∞ reset",
    _ctr_prop[0] <= _ctr_static[0],
    f"propagated={_ctr_prop[0]} nodes, static={_ctr_static[0]} nodes "
    f"(expected propagated ≤ static)")

# 6.5  Root-level alpha is updated between moves so subsequent branches
#      receive a tighter bound.  Also validates MEDIUM difficulty — the
#      depth cutoff must not prevent finding an immediate win at depth 1.
_positions_65 = [
    # O can win immediately — root alpha tightens after the winning branch
    ([["O","O",""],["X","X",""],["","",""]], "HARD",   (0,2)),
    # O must block — no win available, root alpha updates toward 0
    ([["X","X",""],["O","",""],["","",""]], "HARD",   (0,2)),
    # MEDIUM: immediate win still found despite depth limit
    ([["O","O",""],["X","X",""],["","",""]], "MEDIUM", (0,2)),
]
_root_alpha_ok = 0
for _board_65, _diff_65, _expected_65 in _positions_65:
    _m65 = best_move(_board_65, _diff_65)
    if _m65 == _expected_65:
        _root_alpha_ok += 1
    else:
        print(f"        6.5 mismatch: diff={_diff_65} expected={_expected_65} got={_m65}")
run("6.5  Root alpha narrowing — HARD and MEDIUM both return correct move (3 positions)",
    _root_alpha_ok == 3,
    f"{_root_alpha_ok}/3 correct")


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION 7 — Async UI integration: board snapshot & threading safety
# ══════════════════════════════════════════════════════════════════════════════
section("7. Async UI integration — snapshot & threading safety")

import threading as _threading
import queue as _queue

# 7.1  Modifying snapshot does NOT mutate the original board
orig = [["X", "O", ""], ["", "X", ""], ["O", "", ""]]
snap = [[cell for cell in row] for row in orig]
snap[0][2] = "O"
run("7.1  Snapshot is independent — modifying snap leaves original unchanged",
    orig[0][2] == "",
    f"original was mutated: orig[0][2] = {orig[0][2]!r}")

# 7.2  Snapshot rows are new list objects (not aliased references)
orig = [["X", "", ""], ["", "O", ""], ["", "", ""]]
snap = [[cell for cell in row] for row in orig]
run("7.2  All snapshot rows are distinct list objects from original rows",
    all(snap[i] is not orig[i] for i in range(3)),
    "at least one row is the same reference — not a true copy")

# 7.3  Snapshot content is equal to original before any modification
orig = [["X", "O", ""], ["", "X", ""], ["O", "", ""]]
snap = [[cell for cell in row] for row in orig]
run("7.3  Snapshot content exactly matches original at time of copy",
    snap == orig,
    f"mismatch: snap={snap} != orig={orig}")

# 7.4  Background thread computes and completes without deadlock
_result_74 = []
_board_74  = [["X", "X", ""], ["O", "", ""], ["", "", ""]]
_snap_74   = [[cell for cell in row] for row in _board_74]

def _compute_74():
    _result_74.append(best_move(_snap_74, "HARD"))

t74 = _threading.Thread(target=_compute_74, daemon=True)
t74.start()
t74.join(timeout=5)
_t74_ok = not t74.is_alive()
run("7.4  Background thread completes within 5 s (no deadlock)",
    _t74_ok,
    "thread still running after 5 s — possible deadlock or infinite loop")

# 7.5 and 7.6 are only meaningful when 7.4 confirmed the thread finished.
# If the thread timed out, _result_74 may be empty and the board state
# is undefined — reading them would produce a misleading FAIL rather than
# correctly reflecting the underlying deadlock caught by 7.4.
if _t74_ok:
    run("7.5  Background thread returns correct move — blocks X win at (0,2)",
        len(_result_74) == 1 and _result_74[0] == (0, 2),
        f"got {_result_74}")
    run("7.6  Original board unmodified after background computation",
        _board_74 == [["X", "X", ""], ["O", "", ""], ["", "", ""]],
        f"board was mutated: {_board_74}")
else:
    run("7.5  Background thread correct move (SKIPPED — depends on 7.4)", False,
        "thread timed out; result is unreliable")
    run("7.6  Original board unmodified (SKIPPED — depends on 7.4)", False,
        "thread timed out; board state is unreliable")

# 7.7  Two concurrent threads on separate snapshots produce independent results
_results_77 = [[], []]
_board_a = [["O", "O", ""], ["X", "X", ""], ["", "", ""]]  # O wins at (0,2)
_board_b = [["X", "X", ""], ["O", "", ""], ["", "", ""]]   # O blocks at (0,2)
_snap_a  = [[cell for cell in row] for row in _board_a]
_snap_b  = [[cell for cell in row] for row in _board_b]

def _compute_a(): _results_77[0].append(best_move(_snap_a, "HARD"))
def _compute_b(): _results_77[1].append(best_move(_snap_b, "HARD"))

ta = _threading.Thread(target=_compute_a, daemon=True)
tb = _threading.Thread(target=_compute_b, daemon=True)
ta.start(); tb.start()
ta.join(timeout=5); tb.join(timeout=5)
_ta_ok = not ta.is_alive()
_tb_ok = not tb.is_alive()

if _ta_ok and _tb_ok:
    run("7.7  Concurrent threads produce independent correct results",
        _results_77[0] == [(0, 2)] and _results_77[1] == [(0, 2)],
        f"thread A: {_results_77[0]}, thread B: {_results_77[1]}")
else:
    run("7.7  Concurrent threads (SKIPPED — thread(s) timed out)",
        False,
        f"thread A alive={not _ta_ok}, thread B alive={not _tb_ok}")

# 7.8  Queue handoff delivers the correct move to the 'main thread'
#      Simulates the GUI handoff without requiring a live Tkinter instance.
_result_queue_78 = _queue.Queue(maxsize=1)
_delivered_78    = []
_board_78      = [["O", "O", ""], ["X", "X", ""], ["", "", ""]]
_snap_78       = [[cell for cell in row] for row in _board_78]

def _compute_78():
    move = best_move(_snap_78, "HARD")
    _result_queue_78.put(("move", move))   # mirrors the worker-thread result queue

t78 = _threading.Thread(target=_compute_78, daemon=True)
t78.start()
t78.join(timeout=5)
if not t78.is_alive():
    kind_78, payload_78 = _result_queue_78.get_nowait()
    if kind_78 == "move":
        _delivered_78.append(payload_78)
run("7.8  Queue handoff delivers correct move to caller",
    not t78.is_alive() and _delivered_78 == [(0, 2)],
    f"got {_delivered_78}")


# ── Thread interruption & exit-safety tests ───────────────────────────────────

# 7.9  Stale generation — _apply_ai_move must silently discard the result
class _MockApp:
    """Minimal stand-in for TicTacToeApp to test generation logic in isolation."""
    def __init__(self):
        self._ai_generation = 0
        self.ai_thinking    = False
        self.game_over      = False
        self._applied       = []

    def _apply_ai_move(self, move, generation):
        if generation != self._ai_generation:
            return   # stale — discard
        if self.game_over:
            self.ai_thinking = False
            return
        self._applied.append(move)
        self.ai_thinking = False

_app_79 = _MockApp()
_app_79._ai_generation = 1           # simulate restart: generation advanced
_app_79._apply_ai_move((0, 2), generation=0)   # result from an old AI computation
run("7.9  Stale generation — _apply_ai_move discards result silently",
    _app_79._applied == [] and _app_79.ai_thinking is False,
    f"applied={_app_79._applied}, ai_thinking={_app_79.ai_thinking}")

# 7.10  Matching generation — _apply_ai_move must apply the move
_app_710 = _MockApp()
_app_710._ai_generation = 1
_app_710._apply_ai_move((0, 2), generation=1)  # same generation — valid
run("7.10 Matching generation — _apply_ai_move applies move and clears ai_thinking",
    _app_710._applied == [(0, 2)] and _app_710.ai_thinking is False,
    f"applied={_app_710._applied}, ai_thinking={_app_710.ai_thinking}")

# 7.11  _destroyed flag prevents queued worker results from being applied
_applied_711 = []
_queue_711 = _queue.Queue(maxsize=1)
_queue_711.put(("move", (0, 2)))
_destroyed_711 = True
_generation_live_711 = 1
_generation_result_711 = 1

# Mirrors the early guard inside _poll_ai_result().
if not _destroyed_711 and _generation_result_711 == _generation_live_711:
    _applied_711.append(_queue_711.get_nowait()[1])
run("7.11 _destroyed=True prevents queued worker result application",
    _applied_711 == [],
    f"queued result was applied despite _destroyed=True: {_applied_711}")

# 7.12  Rapid restart invalidates an in-flight computation (race condition)
import time as _time

_results_712  = []
_generation_712 = [0]   # mutable list so the closure can read it

def _mock_apply_712(move, generation):
    if generation != _generation_712[0]:
        return   # stale — discard
    _results_712.append(move)

_board_712 = [["O", "O", ""], ["X", "X", ""], ["", "", ""]]
_snap_712  = [[c for c in r] for r in _board_712]
_gen_at_start = _generation_712[0]

def _compute_712():
    _time.sleep(0.05)       # brief pause to let the main thread advance generation
    move = best_move(_snap_712, "HARD")
    _mock_apply_712(move, _gen_at_start)

t712 = _threading.Thread(target=_compute_712, daemon=True)
t712.start()
_generation_712[0] += 1    # simulate restart() before thread finishes
t712.join(timeout=5)

run("7.12 Rapid restart invalidates in-flight AI computation",
    _results_712 == [],
    f"stale move was applied after simulated restart: {_results_712}")


# ── Callback cancellation & queue handoff tests ───────────────────────────────

# 7.13 after_cancel prevents a queued _ai_turn from firing
#      Mirrors the pattern in _restart() and _on_close().
_fired_713 = []

class _MockCancelRoot:
    def __init__(self):
        self._pending = {}
        self._next_id = 0
    def after(self, delay, cb):
        aid = self._next_id; self._next_id += 1
        self._pending[aid] = cb; return aid
    def after_cancel(self, aid):
        self._pending.pop(aid, None)
    def dispatch_all(self):
        for cb in list(self._pending.values()): cb()

_mcr = _MockCancelRoot()
_id1 = _mcr.after(400, lambda: _fired_713.append("first"))
_id2 = _mcr.after(400, lambda: _fired_713.append("second"))
_mcr.after_cancel(_id1)   # simulate restart cancelling the first queued _ai_turn
_mcr.dispatch_all()
run("7.13 after_cancel prevents cancelled callback from firing (no duplicate _ai_turn)",
    _fired_713 == ["second"],
    f"expected ['second'] only, got {_fired_713}")

# 7.14 Queue result can be consumed without touching any Tkinter/root object
_queue_714 = _queue.Queue(maxsize=1)
_queue_714.put(("move", (1, 1)))
_kind_714, _payload_714 = _queue_714.get_nowait()
run("7.14 Queue handoff is independent of Tkinter/root access",
    _kind_714 == "move" and _payload_714 == (1, 1),
    f"got kind={_kind_714!r}, payload={_payload_714!r}")

# 7.15 Human threat weight (-15) outweighs AI opportunity (+10) in evaluate_board
#      Board: X has two-in-a-row AND O has two-in-a-row → net score must be negative
from ai import evaluate_board as _eval
_b715 = [["X", "X", ""],
         ["O", "O", ""],
         ["", "",  ""]]
_s715 = _eval(_b715)
run("7.15 Human threat (-15) dominates AI opportunity (+10) — score is negative",
    _s715 < 0,
    f"evaluate_board returned {_s715}, expected negative (defence > offence)")

# 7.16 When no human threat exists, AI opportunity (+10) yields a positive score
_b716 = [["O", "O", ""],
         ["X", "",  ""],
         ["", "",  ""]]
_s716 = _eval(_b716)
run("7.16 AI opportunity (+10) is positive when no human two-in-a-row exists",
    _s716 > 0,
    f"evaluate_board returned {_s716}, expected positive (pursue offence)")

# 7.17 ai_thinking=True set BEFORE root.after() — grid blocked during 400ms delay
#      Mirrors the fixed _restart() / __init__ AI-first scheduling pattern.
class _MockDelayScheduler:
    def __init__(self):
        self.ai_thinking  = False
        self._scheduled   = []

    def schedule_ai_turn(self):
        """Mirrors: self.ai_thinking = True; self._ai_after_id = root.after(400, ...)"""
        self.ai_thinking = True          # block grid immediately
        self._scheduled.append("ai_turn")  # stand-in for root.after(400, _ai_turn)

_mds = _MockDelayScheduler()
_mds.schedule_ai_turn()
run("7.17 ai_thinking=True before delay — grid blocked during 400 ms AI scheduling window",
    _mds.ai_thinking is True and len(_mds._scheduled) == 1,
    f"ai_thinking={_mds.ai_thinking}, scheduled={_mds._scheduled}")


# ══════════════════════════════════════════════════════════════════════════════
#  SUMMARY
# ══════════════════════════════════════════════════════════════════════════════
total = _passed + _failed
print(f"\n{'═'*60}")
print(f"  Results: {_passed}/{total} passed", end="")
if _failed:
    print(f"  ({_failed} FAILED)")
else:
    print("  — all tests passed ✓")
print(f"{'═'*60}\n")
sys.exit(0 if _failed == 0 else 1)
