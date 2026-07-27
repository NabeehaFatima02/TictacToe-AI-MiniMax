# Tic-Tac-Toe Decision-Making AI

Artificial Intelligence Lab project implementing a playable Tic-Tac-Toe game where the computer player uses the Minimax algorithm with alpha-beta pruning.

**Course:** Artificial Intelligence Lab, University of Karachi
**Instructor:** Sir Zaeem Rana

**Group Members**
- Hunain Amjad   — B23110006044
- Muhammad Hamza — B23110006095
- Maham Mansoor  — B25110004001
- Nabeeha Fatima — B20102129

## Objective

To develop a Tic-Tac-Toe game in which the AI analyzes possible future moves and selects the best move using game theory. In Hard mode, the AI plays optimally and cannot be beaten by a human player.

## Features

- Human vs AI gameplay.
- Tkinter graphical interface with a dark arcade aesthetic.
- Easy, Medium, and Hard difficulty levels.
- Score tracking for player wins, AI wins, and draws.
- Player-first and AI-first options.
- Win, draw, invalid-move, and restart handling.
- Winning-cell background highlighting.
- Background AI computation so the GUI remains responsive.
- Automated tests covering game logic, AI behavior, alpha-beta pruning, and threading safety.

## Project Files

| File | Purpose |
| ---  |  ---    |
| `main.py` | Tkinter GUI, user interaction, score display, restart/reset controls. |
| `game.py` | Board rules, legal move detection, win/draw detection. |
| `ai.py` | Difficulty handling, heuristic evaluation, Minimax, alpha-beta pruning. |
| `test_tictactoe.py` | Automated test suite for correctness and behavior. |
| `PROJECT_REPORT.pdf` | Full report explaining the design, algorithm, and results. |

## Difficulty Levels

| Level | Behavior |
| ---   | --- |
| Easy  | Fully random legal move — no search, always beatable. |
| Medium | Minimax limited to depth 3, falling back on a positional heuristic (center/corner control, two-in-a-row detection) at the cutoff. Strong but not exhaustive. |
| Hard | Full Minimax with alpha-beta pruning, no depth limit. Optimal — cannot lose. |

## AI Algorithm

The AI plays as `O` and the human plays as `X`.

Hard mode uses full Minimax:

- AI win: positive score (`100 − depth`, preferring faster wins).
- Human win: negative score (`depth − 100`, preferring slower losses).
- Draw: zero.

Alpha-beta pruning reduces unnecessary search by skipping branches that cannot change the final decision — it produces the identical result as plain Minimax, just faster.

## How to Run

### Prerequisites
- Python 3.x
- **Linux Users Only:** 
Tkinter must be installed manually via your package manager:

  ```bash
  sudo apt-get install python3-tk
  ```

### Execution

Run the main gameplay application:

```bash
python main.py
```

Run the tests:

```bash
python test_tictactoe.py
```

Expected result:

```text
Results: 60/60 passed — all tests passed
```

## Testing Evidence

The test suite verifies:

- All rows, columns, and diagonals for win detection.
- Draw and ongoing-game states.
- Legal move detection.
- Easy: legality, randomness, and input validation.
- Medium: immediate wins and blocks at shallow depth.
- Hard: immediate wins, blocks, and optimality across every reachable AI-turn state (exhaustive check).
- Alpha-beta pruning matches plain Minimax scores exactly.
- Background-thread and queue handoff behavior, including stale-result discarding on restart.

## Submission Contents

- Source code (`main.py`, `game.py`, `ai.py`, `test_tictactoe.py`).
- `README.md` (this file).
- `Requirements.txt`
- `PROJECT_REPORT.pdf`
- Demo video
- AI Usage Declaration
