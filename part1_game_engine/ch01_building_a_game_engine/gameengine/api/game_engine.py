"""
Chapter 1 - GameEngine written with NO design.

This file is intentionally "bad but working" code. This series writes it this
way so that later chapters can feel the pain and fix it one principle at a
time. Read it and try to list everything that is wrong before reading the
chapter README.

Public API (the first thing this series designs):

    start(type)                 -> Board       start a new game
    move(board, player, move)   -> None        a player makes a move
    is_complete(board)          -> GameResult  is the game over? who won?
    suggest_move(player, board) -> Move        the computer's move (AI)

Problems we will fix later (with the chapter that fixes them):

1. ONE class does everything: starting games, applying moves, checking the
   rules AND playing as the AI  -> Single Responsibility (ch 2).
2. is_complete() repeats almost the same loop 4 times (rows, columns,
   diagonal, reverse diagonal)  -> DRY (ch 4).
3. Every new rule (forks, timers...) means editing is_complete() again
   -> Open-Closed (ch 5).
4. `isinstance(board, TicTacToeBoard)` checks: each new game type means a new
   if-branch here  -> Dependency inversion / polymorphism (ch 7).
"""

from __future__ import annotations

from gameengine.boards.tic_tac_toe_board import TicTacToeBoard
from gameengine.game.models import Board, Cell, GameResult, Move, Player


class GameEngine:

    # ------------------------------------------------------------------ start
    def start(self, game_type: str) -> Board:
        """Create a fresh board for the requested game type."""
        if game_type == "TicTacToe":
            return TicTacToeBoard()
        raise ValueError(f"unknown game type {game_type!r}")

    # ------------------------------------------------------------------- move
    def move(self, board: Board, player: Player, move: Move) -> None:
        """Apply a move. Note the type check - a smell that grows per game."""
        if isinstance(board, TicTacToeBoard):
            board.move(move, player)
        else:
            raise ValueError("unsupported board")

    # ------------------------------------------------------------ is_complete
    def is_complete(self, board: Board) -> GameResult:
        """
        The famous "bunch of if-else conditions" from this chapter.

        A player wins when all cells of a row, a column, the diagonal or the
        reverse diagonal hold the same symbol. A full board with no winner is
        a draw.

        Debugging note (end of chapter 1): the first version compared the
        *first character* of a row with the others without checking for None.
        An empty row (None, None, None) then looked "complete" and the game
        ended immediately with winner None. The fix is the `first is not None`
        check you see in every block below.
        """
        if not isinstance(board, TicTacToeBoard):
            return GameResult(False, None)

        # --- rows ---------------------------------------------------------
        for i in range(3):
            first = board.get_cell(i, 0)
            row_complete = first is not None          # bug fix: null check
            for j in range(1, 3):
                if board.get_cell(i, j) != first:
                    row_complete = False
                    break                             # optimisation: stop early
            if row_complete:
                return GameResult(True, first)

        # --- columns (same loop, i and j swapped: DUPLICATION) -------------
        for i in range(3):
            first = board.get_cell(0, i)
            col_complete = first is not None
            for j in range(1, 3):
                if board.get_cell(j, i) != first:
                    col_complete = False
                    break
            if col_complete:
                return GameResult(True, first)

        # --- diagonal: the line row == col --------------------------------
        first = board.get_cell(0, 0)
        diag_complete = first is not None
        for i in range(1, 3):
            if board.get_cell(i, i) != first:
                diag_complete = False
                break
        if diag_complete:
            return GameResult(True, first)

        # --- reverse diagonal: the line row + col == 2 --------------------
        first = board.get_cell(0, 2)
        rev_diag_complete = first is not None
        for i in range(1, 3):
            if board.get_cell(i, 2 - i) != first:
                rev_diag_complete = False
                break
        if rev_diag_complete:
            return GameResult(True, first)

        # --- draw: count the filled cells ---------------------------------
        count_of_filled_cells = 0
        for i in range(3):
            for j in range(3):
                if board.get_cell(i, j) is not None:
                    count_of_filled_cells += 1
        if count_of_filled_cells == 9:                # MAGIC NUMBER (3*3)
            return GameResult(True, "-")

        return GameResult(False, None)

    # ----------------------------------------------------------- suggest_move
    def suggest_move(self, player: Player, board: Board) -> Move:
        """
        The computer's move. The simplest possible AI: play the first empty
        cell. It lives inside GameEngine, which is exactly the
        responsibility-mixing the next chapter removes.
        """
        if isinstance(board, TicTacToeBoard):
            for i in range(3):
                for j in range(3):
                    if board.get_cell(i, j) is None:
                        return Move(Cell(i, j))
            raise ValueError("no empty cell left")
        raise ValueError("unsupported board")
