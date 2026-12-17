"""
Rule and RuleSet.

Chapter 6:
The rule engine held  Dict[str, List[Rule[TicTacToeBoard]]] - a map of lists
of generic rules. Very deep nesting like this is a red flag: such nested objects are hard to access. And the nesting HIDES MEANING: a "list of rules" is really a
*rule set*.

So the nested structure is extracted into a named object, RuleSet:
  * it is iterable (the engine loops over it),
  * it can grow behaviour later (find a rule by name, enable/disable...),
    without callers changing.

The second change: WHO provides the rules? The board itself
(TicTacToeBoard.get_rules()). See board.py for why this is a Liskov
Substitution decision.
"""
from dataclasses import dataclass, field
from typing import Callable, Iterator, List

from .board import Board
from .game_state import GameState


@dataclass(frozen=True)
class Rule:
    name: str
    condition: Callable[[Board], GameState]

    def check(self, board: Board) -> GameState:
        return self.condition(board)


@dataclass
class RuleSet:
    rules: List[Rule] = field(default_factory=list)

    def add(self, rule: Rule) -> "RuleSet":
        self.rules.append(rule)
        return self

    def add_first(self, rule: Rule) -> "RuleSet":
        self.rules.insert(0, rule)
        return self

    def __iter__(self) -> Iterator[Rule]:
        return iter(self.rules)

    def __len__(self) -> int:
        return len(self.rules)
