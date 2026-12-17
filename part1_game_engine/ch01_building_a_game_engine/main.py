"""
Chapter 1 - "Setting the main method".

A loop where the human and the computer take turns until the engine says the
game is complete.

Run interactively:   python main.py
Run a demo (computer vs computer, no input needed):   python main.py --demo
"""

import sys

from gameengine.api.game_engine import GameEngine
from gameengine.game.models import Cell, Move, Player


def read_human_move() -> Move:
    raw = input("Your move as 'row col' (0-2 each): ")
    row, col = (int(x) for x in raw.split())
    return Move(Cell(row, col))


def main(demo: bool = False) -> None:
    engine = GameEngine()
    board = engine.start("TicTacToe")
    human, computer = Player("X"), Player("O")

    # The loop from this chapter: while the game is not complete, alternate.
    current = human
    while not engine.is_complete(board).is_over:
        if current is human and not demo:
            print(board, "\n")
            try:
                move = read_human_move()
            except ValueError:
                print("type two numbers 0-2, e.g. 1 2")
                continue
        else:
            move = engine.suggest_move(current, board)
        try:
            engine.move(board, current, move)
        except (ValueError, IndexError) as error:          # e.g. the cell is taken: ask again
            print(error)
            continue
        current = computer if current is human else human

    result = engine.is_complete(board)
    print(board)
    print("Draw!" if result.winner == "-" else f"Winner: {result.winner}")


if __name__ == "__main__":
    main(demo="--demo" in sys.argv)
