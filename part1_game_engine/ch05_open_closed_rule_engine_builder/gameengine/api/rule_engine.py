"""
Chapter 5 - the Open-Closed Principle: RuleEngine becomes a real rule engine.

Software entities should be open for extension but closed for modification: add new functionality with minimal changes to existing code.

BEFORE: get_state() contained every rule. A new rule = edit get_state().
AFTER:  get_state() just runs a LIST of Rule objects:

        for rule in self.rule_map[board_type]:
            state = rule.check(board)
            if state.is_over:
                return state

        A new rule = append to the list. get_state() never changes again.

The rule_map is keyed by a game type string, like this series (which keys by
class name and admits "string is not a very good idea"). Chapter 6 removes
this map: the board will declare its own rules.

FORKS live in get_info(), not get_state(): a fork is information about the
game, not an end state. A fork for player P exists when, whatever the
opponent plays next, P can still win immediately. This needs board copies
(Prototype from ch 3) and nested loops - the "labyrinth" that chapter 8
refactors.
"""
from typing import Dict, List, Optional

from gameengine.boards.tic_tac_toe_board import TicTacToeBoard
from gameengine.game import (Board, Cell, GameInfo, GameInfoBuilder, GameState,
                             Move, Player, Rule)


def _find_streak(traversal, lines: int, length: int) -> GameState:
    """The DRY streak finder from chapter 4, unchanged."""
    for i in range(lines):
        start_of_streak = traversal(i, 0)
        possible_streak = start_of_streak is not None
        for j in range(1, length):
            if traversal(i, j) != start_of_streak:
                possible_streak = False
                break
        if possible_streak:
            return GameState(True, start_of_streak)
    return GameState(False, None)


def _tic_tac_toe_rules() -> List[Rule]:
    """The five rules this series lists: row, column, diagonal, reverse
    diagonal, full board. Each is a small independent object."""
    n = TicTacToeBoard.SIZE

    def full_board(board: TicTacToeBoard) -> GameState:
        return GameState(True, "-") if board.move_count() == n * n else GameState(False, None)

    return [
        Rule("row win", lambda b: _find_streak(lambda i, j: b.get_symbol(i, j), n, n)),
        Rule("column win", lambda b: _find_streak(lambda i, j: b.get_symbol(j, i), n, n)),
        Rule("diagonal win", lambda b: _find_streak(lambda _, j: b.get_symbol(j, j), 1, n)),
        Rule("reverse diagonal win",
             lambda b: _find_streak(lambda _, j: b.get_symbol(j, n - 1 - j), 1, n)),
        Rule("full board draw", full_board),   # must stay LAST: a win on the
                                               # final move beats a draw
    ]


class RuleEngine:
    def __init__(self) -> None:
        self.rule_map: Dict[str, List[Rule]] = {"TicTacToe": _tic_tac_toe_rules()}

    def add_rule(self, game_type: str, rule: Rule) -> None:
        """Extension point: new behaviour WITHOUT modifying get_state()."""
        self.rule_map.setdefault(game_type, []).insert(0, rule)

    # ------------------------------------------------------------ state
    def get_state(self, board: Board) -> GameState:
        if not isinstance(board, TicTacToeBoard):
            raise ValueError("unsupported board")
        for rule in self.rule_map["TicTacToe"]:
            state = rule.check(board)
            if state.is_over:
                return state
        return GameState(False, None)

    # ------------------------------------------------------------- info
    def get_info(self, board: Board) -> GameInfo:
        if not isinstance(board, TicTacToeBoard):
            raise ValueError("unsupported board")
        state = self.get_state(board)
        builder = (GameInfoBuilder()
                   .is_over(state.is_over)
                   .winner(state.winner)
                   .number_of_moves(board.move_count()))
        if not state.is_over:
            fork_player = self._find_fork(board)
            if fork_player is not None:
                builder.has_fork(True).player(fork_player)
        return builder.build()

    def _find_fork(self, board: TicTacToeBoard) -> Optional[Player]:
        """
        For each player P: try EVERY opponent reply; if after every reply P
        still has a winning move, P has a fork (a win that cannot be stopped).
        """
        for player in (Player("X"), Player("O")):
            opponent = player.flip()
            always_wins = True
            for reply in board.empty_cells():
                after_reply = board.copy()
                after_reply.move(Move(reply, opponent))
                if self.get_state(after_reply).winner == opponent.symbol:
                    always_wins = False          # opponent wins first
                    break
                if not self._can_win_in_one(player, after_reply):
                    always_wins = False
                    break
            if always_wins and board.move_count() > 0:
                return player
        return None

    def _can_win_in_one(self, player: Player, board: TicTacToeBoard) -> bool:
        for cell in board.empty_cells():
            trial = board.copy()
            trial.move(Move(cell, player))
            if self.get_state(trial).winner == player.symbol:
                return True
        return False
