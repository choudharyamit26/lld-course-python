"""
Expense = user balances + metadata (composition).

An expense is a composition of user balances and metadata: break an object into small objects so the overall complexity is reduced.

An expense must balance (sum to zero): money paid = money owed. We validate
at the entry point.
"""
from dataclasses import dataclass, field
from typing import Optional

from .balance_map import BalanceMap


@dataclass(frozen=True)
class Expense:
    user_balances: BalanceMap
    title: str
    image_url: str = ""
    description: str = ""
    group_id: Optional[str] = None
    id: str = field(default="")

    def __post_init__(self) -> None:
        if self.user_balances.total() != 0:
            raise ValueError(f"expense '{self.title}' does not balance: "
                             f"sum is {self.user_balances.total()}")
