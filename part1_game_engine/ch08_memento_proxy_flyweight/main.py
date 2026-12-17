"""
Chapter 2 main loop. Same game as chapter 1, but the caller now talks to
three focused engines instead of one god class.

    python main.py          # play
    python main.py --demo   # computer vs computer
"""
import sys

from gameengine.api.ai_engine import AIEngine
from gameengine.api.game_engine import GameEngine
from gameengine.api.rule_engine import RuleEngine
from gameengine.game import Cell, Move, Player


def main(demo: bool = False) -> None:
    game_engine, ai_engine, rule_engine = GameEngine(), AIEngine(), RuleEngine()
    board = game_engine.start("TicTacToe")
    human, computer = Player("X"), Player("O")
    current = human
    while not rule_engine.get_state(board).is_over:
        if current == human and not demo:
            print(board, "\n")
            try:
                r, c = (int(x) for x in input("Your move 'row col': ").split())
            except ValueError:
                print("type two numbers 0-2, e.g. 1 2")
                continue
            move = Move(Cell(r, c), human)
        else:
            move = ai_engine.suggest_move(current, board)
        try:
            game_engine.move(board, move)
        except (ValueError, IndexError) as error:          # e.g. the cell is taken: ask again
            print(error)
            continue
        current = current.flip()
    print(board)
    print("Result:", rule_engine.get_state(board))


if __name__ == "__main__":
    main(demo="--demo" in sys.argv)
