"""
main.py — Tic-Tac-Toe AI  |  Tkinter GUI
Dark arcade aesthetic: charcoal background, teal AI, amber player, neon accents.
"""

import tkinter as tk
from tkinter import font as tkfont
import threading
import queue
from game import check_winner
from ai import best_move

# ══════════════════════════════════════════════════════════════════════════════
#  COLOUR PALETTE
# ══════════════════════════════════════════════════════════════════════════════
BG          = "#0f1117"   # deep charcoal
GRID_BG     = "#181c26"   # slightly lighter cell background
GRID_BORDER = "#2a2f3d"   # subtle grid line colour
CELL_HOVER  = "#1e2333"   # hover highlight

X_COLOR     = "#f5a623"   # warm amber  — player
O_COLOR     = "#00d4b1"   # electric teal — AI
WIN_BG      = "#1a2a1f"   # dark green tint on winning cells
WIN_BORDER  = "#00ff88"   # neon green win highlight

ACCENT      = "#00d4b1"   # teal accent for headings / active elements
TEXT_MAIN   = "#e8eaf0"   # near-white body text
TEXT_DIM    = "#5a6070"   # muted labels
SCORE_BG    = "#141720"   # scoreboard panel

BTN_NORMAL  = "#1e2333"
BTN_HOVER   = "#252b3b"

DIFF_COLORS = {
    "EASY":   "#4caf50",
    "MEDIUM": "#ff9800",
    "HARD":   "#f44336",
}


# ══════════════════════════════════════════════════════════════════════════════
#  GAME CLASS
# ══════════════════════════════════════════════════════════════════════════════
class TicTacToeApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Tic-Tac-Toe AI")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)


        # ── Fonts (monospaced display for arcade feel) ────────────────────
        self.font_title   = tkfont.Font(family="Courier New", size=22, weight="bold")
        self.font_cell    = tkfont.Font(family="Courier New", size=38, weight="bold")
        self.font_status  = tkfont.Font(family="Courier New", size=13, weight="bold")
        self.font_score   = tkfont.Font(family="Courier New", size=11)
        self.font_label   = tkfont.Font(family="Courier New", size=9)
        self.font_btn     = tkfont.Font(family="Courier New", size=10, weight="bold")
        self.font_diff    = tkfont.Font(family="Courier New", size=9,  weight="bold")

        # ── Game state ────────────────────────────────────────────────────
        self.board        = self._empty_board()
        self.game_over    = False
        self.ai_thinking  = False
        self.player_first = True          # True → human (X) goes first
        self.difficulty   = tk.StringVar(value="HARD")

        self.scores = {"Player": 0, "AI": 0, "Draws": 0}

        # ── Thread safety ─────────────────────────────────────────────────
        # _destroyed:     set True in _on_close so queued AI results are ignored.
        # _ai_generation: incremented on every restart/close to discard stale results.
        # _ai_after_id:   stores the pending root.after() ID so it can be cancelled
        #                 on restart/close — prevents accumulated thread spawning from
        #                 rapid restarts queuing multiple _ai_turn() callbacks.
        # _ai_poll_after_id: stores the main-thread polling callback used to collect
        #                    background AI results without calling Tkinter from a worker.
        self._destroyed     = False
        self._ai_generation = 0
        self._ai_after_id   = None
        self._ai_poll_after_id = None
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        # ── Build UI ──────────────────────────────────────────────────────
        self._build_ui()

        # If AI goes first on start, block the grid immediately before the
        # 400ms delay — without this, the human can place during the window.
        if not self.player_first:
            self.ai_thinking  = True
            self._ai_after_id = self.root.after(400, self._ai_turn)

    # ── Board factory ─────────────────────────────────────────────────────
    def _empty_board(self):
        return [["", "", ""], ["", "", ""], ["", "", ""]]

    # ── UI construction ───────────────────────────────────────────────────
    def _build_ui(self):
        OUTER_PAD = 24

        # Title bar
        title_frame = tk.Frame(self.root, bg=BG)
        title_frame.pack(pady=(OUTER_PAD, 4), padx=OUTER_PAD, fill="x")

        tk.Label(
            title_frame, text="TIC-TAC-TOE", font=self.font_title,
            bg=BG, fg=ACCENT
        ).pack(side="left")

        tk.Label(
            title_frame, text="AI", font=self.font_title,
            bg=BG, fg=TEXT_MAIN
        ).pack(side="left", padx=(6, 0))

        # Thin accent line under title
        tk.Frame(self.root, bg=ACCENT, height=2).pack(
            fill="x", padx=OUTER_PAD, pady=(0, 12)
        )

        # ── Top controls: difficulty + first-mover ─────────────────────
        ctrl_frame = tk.Frame(self.root, bg=BG)
        ctrl_frame.pack(padx=OUTER_PAD, fill="x")

        # Difficulty selector
        diff_left = tk.Frame(ctrl_frame, bg=BG)
        diff_left.pack(side="left")
        tk.Label(diff_left, text="DIFFICULTY", font=self.font_label,
                 bg=BG, fg=TEXT_DIM).pack(anchor="w")
        diff_row = tk.Frame(diff_left, bg=BG)
        diff_row.pack(anchor="w")
        for lvl in ("EASY", "MEDIUM", "HARD"):
            rb = tk.Radiobutton(
                diff_row, text=lvl, variable=self.difficulty, value=lvl,
                font=self.font_diff, bg=BG,
                fg=DIFF_COLORS[lvl],
                selectcolor=BG,
                activebackground=BG,
                activeforeground=DIFF_COLORS[lvl],
                indicatoron=True,
                command=self._on_difficulty_change
            )
            rb.pack(side="left", padx=(0, 10))

        # First-mover toggle
        fm_right = tk.Frame(ctrl_frame, bg=BG)
        fm_right.pack(side="right")
        tk.Label(fm_right, text="FIRST MOVE", font=self.font_label,
                 bg=BG, fg=TEXT_DIM).pack(anchor="e")
        fm_row = tk.Frame(fm_right, bg=BG)
        fm_row.pack()
        self._btn_you_first = self._toggle_btn(fm_row, "YOU",  self._set_player_first)
        self._btn_ai_first  = self._toggle_btn(fm_row, "AI",   self._set_ai_first)
        self._btn_you_first.pack(side="left", padx=(0, 4))
        self._btn_ai_first.pack(side="left")
        self._update_first_mover_buttons()

        # ── Status label ───────────────────────────────────────────────
        self.status_var = tk.StringVar(value="YOUR TURN")
        self.status_label = tk.Label(
            self.root,
            textvariable=self.status_var,
            font=self.font_status,
            bg=BG, fg=TEXT_MAIN,
            pady=10
        )
        self.status_label.pack(pady=(14, 4))

        # ── Game board ─────────────────────────────────────────────────
        board_outer = tk.Frame(self.root, bg=GRID_BORDER, padx=3, pady=3)
        board_outer.pack(padx=OUTER_PAD)

        board_frame = tk.Frame(board_outer, bg=GRID_BORDER)
        board_frame.pack()

        self.cells = []
        for r in range(3):
            row_cells = []
            for c in range(3):
                cell = tk.Label(
                    board_frame,
                    text="",
                    font=self.font_cell,
                    width=4, height=2,
                    bg=GRID_BG,
                    fg=TEXT_MAIN,
                    cursor="hand2",
                    relief="flat"
                )
                cell.grid(row=r, column=c, padx=2, pady=2)
                cell.bind("<Button-1>", lambda e, rr=r, cc=c: self._on_cell_click(rr, cc))
                cell.bind("<Enter>",    lambda e, w=cell: self._on_cell_enter(w))
                cell.bind("<Leave>",    lambda e, w=cell: self._on_cell_leave(w))
                row_cells.append(cell)
            self.cells.append(row_cells)

        # ── Scoreboard ─────────────────────────────────────────────────
        score_frame = tk.Frame(self.root, bg=SCORE_BG, pady=10)
        score_frame.pack(fill="x", padx=OUTER_PAD, pady=(14, 0))

        self.score_vars = {}
        score_cols = [
            ("YOU",   "Player", X_COLOR),
            ("AI",    "AI",     O_COLOR),
            ("DRAWS", "Draws",  TEXT_DIM),
        ]
        for i, (label, key, color) in enumerate(score_cols):
            col = tk.Frame(score_frame, bg=SCORE_BG)
            col.pack(side="left", expand=True)
            tk.Label(col, text=label, font=self.font_label,
                     bg=SCORE_BG, fg=TEXT_DIM).pack()
            var = tk.StringVar(value="0")
            self.score_vars[key] = var
            tk.Label(col, textvariable=var, font=self.font_score,
                     bg=SCORE_BG, fg=color).pack()

        # ── Bottom buttons ─────────────────────────────────────────────
        btn_frame = tk.Frame(self.root, bg=BG)
        btn_frame.pack(pady=16)

        self._make_btn(btn_frame, "NEW GAME",    self._restart,    ACCENT).pack(
            side="left", padx=6)
        self._make_btn(btn_frame, "RESET SCORE", self._reset_score, TEXT_DIM).pack(
            side="left", padx=6)

        # Bottom padding
        tk.Frame(self.root, bg=BG, height=8).pack()

    # ── Widget helpers ────────────────────────────────────────────────────
    def _make_btn(self, parent, text, cmd, fg_color):
        btn = tk.Button(
            parent, text=text, font=self.font_btn,
            bg=BTN_NORMAL, fg=fg_color,
            activebackground=BTN_HOVER, activeforeground=fg_color,
            relief="flat", bd=0, padx=16, pady=6,
            cursor="hand2", command=cmd
        )
        btn.bind("<Enter>", lambda e: btn.config(bg=BTN_HOVER))
        btn.bind("<Leave>", lambda e: btn.config(bg=BTN_NORMAL))
        return btn

    def _toggle_btn(self, parent, text, cmd):
        btn = tk.Button(
            parent, text=text, font=self.font_diff,
            bg=BTN_NORMAL, fg=TEXT_DIM,
            activebackground=BTN_HOVER, activeforeground=ACCENT,
            relief="flat", bd=0, padx=10, pady=3,
            cursor="hand2", command=cmd
        )
        return btn

    def _update_first_mover_buttons(self):
        if self.player_first:
            self._btn_you_first.config(bg=ACCENT,     fg=BG)
            self._btn_ai_first.config( bg=BTN_NORMAL, fg=TEXT_DIM)
        else:
            self._btn_you_first.config(bg=BTN_NORMAL, fg=TEXT_DIM)
            self._btn_ai_first.config( bg=ACCENT,     fg=BG)

    def _cancel_after_callback(self, attr_name):
        after_id = getattr(self, attr_name)
        if after_id is None:
            return
        try:
            self.root.after_cancel(after_id)
        except tk.TclError:
            pass   # handle expired or already-fired callback ID
        setattr(self, attr_name, None)

    def _cancel_pending_ai_callbacks(self):
        self._cancel_after_callback("_ai_after_id")
        self._cancel_after_callback("_ai_poll_after_id")

    # ── Event handlers ────────────────────────────────────────────────────
    def _on_cell_enter(self, widget):
        if widget["text"] == "" and not self.game_over and not self.ai_thinking:
            widget.config(bg=CELL_HOVER)

    def _on_cell_leave(self, widget):
        if widget["bg"] == CELL_HOVER:
            widget.config(bg=GRID_BG)

    def _on_cell_click(self, r, c):
        if self.game_over:
            return
        if self.ai_thinking:
            return
        if self.board[r][c] != "":
            return

        self.ai_thinking = True
        self._place("X", r, c)

        if not self.game_over:
            self.status_var.set("AI THINKING...")
            self.root.update_idletasks()
            self._ai_after_id = self.root.after(500, self._ai_turn)
        else:
            self.ai_thinking = False


    def _ai_turn(self):
        """
        Run Minimax on a background thread so the UI stays responsive.

        Thread safety:
          - _ai_after_id cleared at entry: the callback has fired, cancellation
            no longer possible or needed.
          - ai_thinking claimed here (not only in _on_cell_click) so AI-first
            mode and click-triggered mode both set the flag before spawning.
          - _compute never calls Tkinter APIs directly. It writes one result into
            a Queue, and the Tk main thread polls that Queue using root.after().
          - generation captured pre-thread: stale results are detected in
            _apply_ai_move and discarded without touching UI state.
        """
        self._ai_after_id = None      # callback has fired — clear stored ID

        if self.game_over:
            self.ai_thinking = False
            return

        self.ai_thinking = True       # claim before spawning (covers AI-first mode)

        # ── Extract all values before the thread starts ───────────────────
        # _compute() must not access self.root or self.difficulty — Tkinter stays
        # on the main thread and stale results are discarded by generation.
        board_snapshot = [row[:] for row in self.board]
        difficulty     = self.difficulty.get()
        generation     = self._ai_generation
        result_queue   = queue.Queue(maxsize=1)

        def _compute():
            try:
                result_queue.put(("move", best_move(board_snapshot, difficulty)))
            except Exception as exc:
                result_queue.put(("error", exc))

        threading.Thread(target=_compute, daemon=True).start()
        self._poll_ai_result(result_queue, generation)

    def _poll_ai_result(self, result_queue, generation):
        """
        Poll for a completed AI result on the Tk main thread.
        Cancelled or stale polls are ignored after restart/close.
        """
        self._ai_poll_after_id = None

        if self._destroyed or generation != self._ai_generation:
            return

        try:
            kind, payload = result_queue.get_nowait()
        except queue.Empty:
            self._ai_poll_after_id = self.root.after(
                20, lambda: self._poll_ai_result(result_queue, generation)
            )
            return

        if kind == "move":
            self._apply_ai_move(payload, generation)
        else:
            self._on_ai_error(payload, generation)

    def _on_ai_error(self, exc, generation):
        """
        Called on the main thread when the AI background thread raises.
        Ignored if generation is stale (game was reset while thread ran).
        """
        if generation != self._ai_generation:
            return   # error from a superseded computation — discard
        self.ai_thinking = False
        self.status_var.set("AI ERROR — New Game")
        self.status_label.config(fg=DIFF_COLORS["HARD"])
        print(f"[AI thread error] {type(exc).__name__}: {exc}")

    def _apply_ai_move(self, move, generation):
        """
        Called on the main thread once the background computation finishes.
        Discards the result silently if the game was reset after the thread
        started — generation mismatch means ai_thinking was already cleared
        by _restart(), so no UI state needs correcting here.
        """
        if generation != self._ai_generation:
            return   # stale result from a superseded game — discard

        if self.game_over:
            self.ai_thinking = False
            return

        if move:
            self._place("O", *move)

        self.ai_thinking = False

        if not self.game_over:
            self.status_var.set("YOUR TURN")

    def _on_close(self):
        """
        WM_DELETE_WINDOW handler.
        Cancel delayed AI-turn and queue-poll callbacks first. Then set
        _destroyed and advance _ai_generation before calling destroy() so any
        thread already running produces only a stale queued result.
        """
        self._cancel_pending_ai_callbacks()
        self._destroyed     = True
        self._ai_generation += 1
        self.root.destroy()

    def _on_difficulty_change(self):
        self._restart()

    def _set_player_first(self):
        self.player_first = True
        self._update_first_mover_buttons()
        self._restart()

    def _set_ai_first(self):
        self.player_first = False
        self._update_first_mover_buttons()
        self._restart()

    # ── Core move logic ───────────────────────────────────────────────────
    def _place(self, symbol, r, c):
        """Place symbol on board, update cell, check for game end."""
        self.board[r][c] = symbol
        color = X_COLOR if symbol == "X" else O_COLOR
        self.cells[r][c].config(text=symbol, fg=color, bg=GRID_BG, cursor="")

        result, line = check_winner(self.board)

        if result in ("X", "O"):
            self._on_win(result, line)
        elif result == "Draw":
            self._on_draw()

    def _on_win(self, winner, line):
        self.game_over = True

        # Highlight winning line
        for r, c in line:
            self.cells[r][c].config(bg=WIN_BG, fg=WIN_BORDER)

        # Dim all other cells
        for r in range(3):
            for c in range(3):
                if (r, c) not in line:
                    self.cells[r][c].config(fg=TEXT_DIM, cursor="")

        if winner == "X":
            self.scores["Player"] += 1
            self.status_var.set("YOU WIN! ◆")
            self.status_label.config(fg=X_COLOR)
        else:
            self.scores["AI"] += 1
            self.status_var.set("AI WINS!")
            self.status_label.config(fg=O_COLOR)

        self._refresh_scores()

    def _on_draw(self):
        self.game_over = True
        self.scores["Draws"] += 1
        self.status_var.set("DRAW")
        self.status_label.config(fg=TEXT_DIM)
        self._refresh_scores()

    def _refresh_scores(self):
        self.score_vars["Player"].set(str(self.scores["Player"]))
        self.score_vars["AI"].set(str(self.scores["AI"]))
        self.score_vars["Draws"].set(str(self.scores["Draws"]))

    # ── Controls ──────────────────────────────────────────────────────────
    def _restart(self):
        # Cancel delayed AI-turn and result-poll callbacks from the previous game.
        # Without this, rapid restarts can accumulate stale scheduled work.
        self._cancel_pending_ai_callbacks()

        # Advance generation before resetting ai_thinking so any in-flight
        # worker result arriving after this point is discarded.
        self._ai_generation += 1
        self.board       = self._empty_board()
        self.game_over   = False
        self.ai_thinking = False
        self.status_var.set("YOUR TURN" if self.player_first else "AI THINKING...")
        self.status_label.config(fg=TEXT_MAIN)

        for r in range(3):
            for c in range(3):
                self.cells[r][c].config(
                    text="", bg=GRID_BG, fg=TEXT_MAIN, cursor="hand2"
                )

        if not self.player_first:
            # Block grid input immediately — without this the 400ms delay
            # leaves ai_thinking=False and the human can place during the window.
            self.ai_thinking  = True
            self._ai_after_id = self.root.after(400, self._ai_turn)

    def _reset_score(self):
        self.scores = {"Player": 0, "AI": 0, "Draws": 0}
        self._refresh_scores()
        self._restart()


# ══════════════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    root = tk.Tk()
    app = TicTacToeApp(root)
    root.mainloop()
