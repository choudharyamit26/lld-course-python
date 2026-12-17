"""
PaymentGraph - the settlement plan.

Nodes are users; each edge is a call for money. graph[a][b] = amount means
a should receive `amount` from b (a is owed, b owes) - the same orientation
as this series' tests: graph.get("A").get("E") == 90  ->  E pays A 90.
"""
from types import MappingProxyType
from typing import Dict, List, Mapping, Tuple

from .amount import Amount
from .balance_map import BalanceMap


class PaymentGraph:
    def __init__(self, graph: Dict[str, BalanceMap]) -> None:
        self._graph: Mapping[str, BalanceMap] = MappingProxyType(dict(graph))

    @property
    def graph(self) -> Mapping[str, BalanceMap]:
        return self._graph

    def transactions(self) -> List[Tuple[str, str, Amount]]:
        """Flat list of (payer, payee, amount) - handy for printing."""
        return [(payer, payee, amount)
                for payee, owed_by in self._graph.items()
                for payer, amount in owed_by.items()]

    def edge_count(self) -> int:
        return len(self.transactions())

    def __repr__(self) -> str:
        return "PaymentGraph(" + "; ".join(f"{p} pays {q} {a}" for p, q, a in self.transactions()) + ")"
