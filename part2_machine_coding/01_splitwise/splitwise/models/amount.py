"""
Amount - money as an immutable value object.

Note: "Using a BigDecimal
instead of a double value would be preferred in a financial application. The
double may have precision errors."  (0.1 + 0.2 != 0.3 in floating point.)
Python's equivalent of BigDecimal is decimal.Decimal.

add() returns a NEW Amount instead of changing this one - immutability is
the concurrency strategy of this design (see services/group_service.py).
Adding two currencies is refused rather than silently mixing them.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Union

from .currency import Currency

Number = Union[int, str, Decimal]


@dataclass(frozen=True)
class Amount:
    currency: Currency
    amount: Decimal

    @staticmethod
    def of(currency: Currency, value: Number) -> "Amount":
        # Build Decimals from int/str, never from float (floats are already imprecise).
        if isinstance(value, float):
            raise TypeError("pass money as int, str or Decimal - not float")
        return Amount(currency, Decimal(value))

    def add(self, other: "Amount") -> "Amount":
        if other.currency != self.currency:
            raise ValueError(f"cannot add {other.currency} to {self.currency}")
        return Amount(self.currency, self.amount + other.amount)

    def negate(self) -> "Amount":
        return Amount(self.currency, -self.amount)

    def __str__(self) -> str:
        return f"{self.amount} {self.currency.value}"
