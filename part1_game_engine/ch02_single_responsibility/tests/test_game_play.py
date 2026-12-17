"""
Chapter 2 - Unit tests.

Habits taught in this chapter:

1. Name the suite after the BEHAVIOUR, not the class. We are not testing
   "GameEngine"; we are testing *game play*, so: GamePlayTest.
2. Put common setup in setUp() (JUnit's @Before).
3. Replace manual input with a scripted list of moves, and replace printing
   with assertions: let the computer check the result.
4. When two tests look identical, extract a helper (play_game) - DRY applies
   to tests too.

The human always plays X; the computer (AIEngine) answers with O.
"""
import unittest

from gameengine.api.ai_engine import AIEngine
from gameengine.api.game_engine import GameEngine
from gameengine.api.rule_engine import RuleEngine
from gameengine.game import Cell, Move, Player


class GamePlayTest(unittest.TestCase):
    def setUp(self):
        self.game_engine = GameEngine()
        self.ai_engine = AIEngine()
        self.rule_engine = RuleEngine()

    def play_game(self, human_moves):
        """Play the scripted human moves; the computer replies to each."""
        board = self.game_engine.start("TicTacToe")
        human, computer = Player("X"), Player("O")
        next_move = 0
        while not self.rule_engine.get_state(board).is_over:
            r, c = human_moves[next_move]
            next_move += 1
            self.game_engine.move(board, Move(Cell(r, c), human))
            if not self.rule_engine.get_state(board).is_over:
                self.game_engine.move(board, self.ai_engine.suggest_move(computer, board))
        return self.rule_engine.get_state(board)

    def test_row_win(self):
        # The AI fills row 0, so X wins on row 1.
        state = self.play_game([(1, 0), (1, 1), (1, 2)])
        self.assertTrue(state.is_over)
        self.assertEqual(state.winner, "X")

    def test_column_win(self):
        state = self.play_game([(1, 2), (2, 2), (0, 2)])
        self.assertTrue(state.is_over)
        self.assertEqual(state.winner, "X")

    def test_reverse_diagonal_win(self):
        state = self.play_game([(1, 1), (2, 0), (0, 2)])
        self.assertTrue(state.is_over)
        self.assertEqual(state.winner, "X")

    def test_computer_can_win(self):
        # The human plays far away; the computer fills row 0 and wins.
        state = self.play_game([(1, 1), (2, 0), (2, 2)])
        self.assertEqual(state.winner, "O")


if __name__ == "__main__":
    unittest.main()
