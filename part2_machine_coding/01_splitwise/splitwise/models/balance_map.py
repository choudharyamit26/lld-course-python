"""
BalanceMap - user id -> Amount, IMMUTABLE.

Why immutable?
Editing an expense changes two balances: A goes 10 -> 5 and B goes -10 -> -5.
If a reader sees the map halfway through (A=10, B=-5) the balances no longer
sum to zero - an illegal, meaningless response.

Two fixes:
  1. a read-write lock - writers block readers until they finish;
  2. IMMUTABILITY - never update in place. Build a NEW map, then swap the
     reference in one step. A reader during the update sees the OLD map:
     The API may return a stale value, but never an inconsistent one.

We expose the data through a read-only view (MappingProxyType) so nobody
can modify a BalanceMap after it is built.
"""
from types import MappingProxyType
from typing import Dict, Iterator, Mapping, Optional, Tuple

from .amount import Amount


class BalanceMap:
    __slots__ = ("_balances",)

    def __init__(self, balances: Optional[Mapping[str, Amount]] = None) -> None:
        self._balances: Mapping[str, Amount] = MappingProxyType(dict(balances or {}))

    @property
    def balances(self) -> Mapping[str, Amount]:
        """Read-only view. balance_map.balances["A"] = ... raises TypeError."""
        return self._balances

    def get(self, user_id: str) -> Optional[Amount]:
        return self._balances.get(user_id)

    def items(self) -> Iterator[Tuple[str, Amount]]:
        return iter(self._balances.items())

    def with_balance(self, user_id: str, amount: Amount) -> "BalanceMap":
        """Copy-on-write: a NEW map with one entry changed."""
        new: Dict[str, Amount] = dict(self._balances)
        new[user_id] = amount
        return BalanceMap(new)

    def total(self):
        return sum((a.amount for a in self._balances.values()), start=0)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, BalanceMap) and dict(self._balances) == dict(other._balances)

    def __repr__(self) -> str:
        return "BalanceMap(" + ", ".join(f"{u}: {a}" for u, a in self._balances.items()) + ")"
