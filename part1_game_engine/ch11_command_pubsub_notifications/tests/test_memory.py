"""
Chapter 8 tests: memento (history + undo), compact representation, flyweight,
proxy (lazy loading) and the refactored fork finder.
"""
import unittest

from gameengine.api.rule_engine import RuleEngine
from gameengine.boards.tic_tac_toe_board import TicTacToeBoard
from gameengine.game import BoardProxy, Cell, Fork, Game, GameConfig, History, Move, Player
from tests.test_rule_engine import board_from

X, O = Player("X"), Player("O")


class MementoTest(unittest.TestCase):
    def test_history_records_every_move(self):
        game = Game(TicTacToeBoard(), GameConfig())
        game.move(Move(Cell(0, 0), X), 1)
        game.move(Move(Cell(1, 1), O), 2)
        self.assertEqual(len(game.history), 3)                  # start + 2 moves
        self.assertEqual(game.history.get(1).representation(), "X........")

    def test_undo_restores_previous_state(self):
        game = Game(TicTacToeBoard(), GameConfig())
        game.move(Move(Cell(0, 0), X), 1)
        game.move(Move(Cell(1, 1), O), 2)
        game.undo()
        self.assertEqual(game.board.representation(), "X........")
        game.undo()
        self.assertEqual(game.board.representation(), ".........")
        with self.assertRaises(ValueError):
            game.undo()

    def test_play_continues_after_undo(self):
        game = Game(TicTacToeBoard(), GameConfig())
        game.move(Move(Cell(0, 0), X), 1)
        game.undo()
        game.move(Move(Cell(0, 0), O), 2)                       # cell is free again
        self.assertEqual(game.board.get_symbol(0, 0), "O")


class RepresentationTest(unittest.TestCase):
    def test_round_trip(self):
        board = board_from(["XO.", ".X.", "..O"])
        rep = board.representation()
        self.assertEqual(rep, "XO..X...O")
        self.assertEqual(TicTacToeBoard.from_representation(rep).cells, board.cells)

    def test_flyweight_shares_identical_snapshots(self):
        h1 = History(TicTacToeBoard.from_representation)
        h2 = History(TicTacToeBoard.from_representation)
        h1.add(board_from(["X..", "...", "..."]))
        h2.add(board_from(["X..", "...", "..."]))
        self.assertIs(h1._snapshots[0], h2._snapshots[0])       # same object in memory


class ProxyTest(unittest.TestCase):
    def test_proxy_is_lazy_and_behaves_like_a_board(self):
        proxy = BoardProxy("X...O....", TicTacToeBoard.from_representation)
        self.assertFalse(proxy.is_loaded)
        self.assertEqual(proxy.representation(), "X...O....")
        self.assertFalse(proxy.is_loaded, "representation() must not load the board")
        self.assertEqual(proxy.get_symbol(1, 1), "O")           # now it loads
        self.assertTrue(proxy.is_loaded)
        self.assertFalse(RuleEngine().get_state(proxy).is_over)  # usable as a Board


class LabyrinthTest(unittest.TestCase):
    def test_fork_finder_still_correct(self):
        self.assertEqual(RuleEngine().find_fork(board_from(["X..", ".O.", "..X"])),
                         Fork(X, Cell(0, 2)))

    def test_symbols_come_from_the_board(self):
        self.assertEqual([s.marker for s in TicTacToeBoard.Symbol], ["X", "O"])
        with self.assertRaises(ValueError):
            TicTacToeBoard().move(Move(Cell(0, 0), Player("Z")))


if __name__ == "__main__":
    unittest.main()
