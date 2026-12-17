"""
Chapter 7 tests: the placement chain, singletons, ISP.
"""
import unittest

from gameengine.api.ai_engine import AIEngine
from gameengine.boards.tic_tac_toe_board import TicTacToeBoard
from gameengine.game import Board, Cell, CellBoard, Player
from gameengine.placements import (CenterPlacement, CornerPlacement, DefensivePlacement,
                                   OffensivePlacement)
from tests.test_rule_engine import board_from

X, O = Player("X"), Player("O")


class ChainOfResponsibilityTest(unittest.TestCase):
    def setUp(self):
        self.ai = AIEngine()

    def best(self, layout, player):
        return self.ai.get_optimal_move(player, board_from(layout)).cell

    def test_offence_first(self):
        self.assertEqual(self.best(["OO.", "XX.", "X.."], O), Cell(0, 2))

    def test_then_defence(self):
        self.assertEqual(self.best(["XX.", ".O.", "..."], O), Cell(0, 2))

    def test_then_fork(self):
        # X to move; X can fork at (0,2) (see ForkTest).
        self.assertEqual(self.best(["X..", ".O.", "..X"], X), Cell(0, 2))

    def test_then_centre(self):
        self.assertEqual(self.best(["...", "...", "..."], O), Cell(1, 1))

    def test_then_corner(self):
        self.assertEqual(self.best(["...", ".X.", "..."], O), Cell(0, 0))

    def test_chain_order(self):
        chain, p = [], OffensivePlacement.get()
        while p is not None:
            chain.append(type(p).__name__)
            p = p.next()
        self.assertEqual(chain, ["OffensivePlacement", "DefensivePlacement", "ForkPlacement",
                                 "CenterPlacement", "CornerPlacement"])


class SingletonTest(unittest.TestCase):
    def test_get_returns_the_same_object(self):
        self.assertIs(OffensivePlacement.get(), OffensivePlacement.get())
        self.assertIs(OffensivePlacement.get().next(), DefensivePlacement.get())


class InterfaceSegregationTest(unittest.TestCase):
    def test_tic_tac_toe_is_a_cell_board(self):
        self.assertIsInstance(TicTacToeBoard(), CellBoard)

    def test_base_board_does_not_force_cells(self):
        # A board without cells only implements the small Board interface.
        class CircularBoard(Board):
            def move(self, move): ...
            def copy(self): return CircularBoard()
            def get_rules(self): return []
        CircularBoard()                         # instantiable => contract complete
        self.assertFalse(hasattr(CircularBoard(), "get_symbol"))


class FullGameTest(unittest.TestCase):
    def test_smart_ai_never_loses_to_itself(self):
        from gameengine.api.rule_engine import RuleEngine
        ai, rules, board, current = AIEngine(), RuleEngine(), TicTacToeBoard(), X
        while not rules.get_state(board).is_over:
            board.move(ai.get_optimal_move(current, board))
            current = current.flip()
        self.assertEqual(rules.get_state(board).winner, "-")


if __name__ == "__main__":
    unittest.main()
