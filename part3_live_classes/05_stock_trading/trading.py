"""
Stock trading app like Zerodha (live class, May 2023).

CLASS DIAGRAM (from the class): User, Order, order types, Stock, Portfolio;
where prices come from; status updates with the OBSERVER pattern.

* Order types: MARKET (fill at the current price) and LIMIT (buy only at or
  below the limit / sell at or above). New types plug in by subclassing
  OrderType (Strategy).
* Prices come from an exchange feed: PriceFeed is a SUBJECT; the exchange
  pushes ticks, and anything interested subscribes.
* OBSERVER pattern: an order's status (PLACED -> EXECUTED / CANCELLED /
  REJECTED) changes over time; the app, notifications and the portfolio
  observe it instead of polling. Subject keeps a list of observers and
  calls them on every change - the same idea as the publisher/subscriber
  bus in part 1, chapter 11, but in-process and per object.
"""
from __future__ import annotations

import itertools
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from decimal import Decimal
from enum import Enum
from typing import Callable, Dict, List, Optional


class Side(Enum):
    BUY = "BUY"
    SELL = "SELL"


class Status(Enum):
    PLACED = "PLACED"
    EXECUTED = "EXECUTED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"


class Subject:
    """Observer pattern: keep observers, notify them on change."""

    def __init__(self) -> None:
        self._observers: List[Callable] = []

    def subscribe(self, observer: Callable) -> None:
        self._observers.append(observer)

    def _notify(self, *args) -> None:
        for observer in list(self._observers):
            observer(*args)


# --------------------------------------------------------------- order types
class OrderType(ABC):
    @abstractmethod
    def can_fill(self, side: Side, price: Decimal) -> bool: ...


class Market(OrderType):
    def can_fill(self, side: Side, price: Decimal) -> bool:
        return True


@dataclass(frozen=True)
class Limit(OrderType):
    limit: Decimal

    def can_fill(self, side: Side, price: Decimal) -> bool:
        return price <= self.limit if side is Side.BUY else price >= self.limit


# -------------------------------------------------------------------- orders
_ids = itertools.count(1)


class Order(Subject):
    def __init__(self, user: str, symbol: str, side: Side, quantity: int, type: OrderType) -> None:
        super().__init__()
        self.id = next(_ids)
        self.user, self.symbol, self.side = user, symbol, side
        self.quantity, self.type = quantity, type
        self.status = Status.PLACED
        self.fill_price: Optional[Decimal] = None

    def _set(self, status: Status, price: Optional[Decimal] = None) -> None:
        self.status, self.fill_price = status, price
        self._notify(self)                     # observers hear about every change

    def cancel(self) -> None:
        if self.status is Status.PLACED:
            self._set(Status.CANCELLED)


class PriceFeed(Subject):
    """Prices come from the exchange; observers get (symbol, price)."""

    def __init__(self) -> None:
        super().__init__()
        self.prices: Dict[str, Decimal] = {}

    def tick(self, symbol: str, price: Decimal) -> None:
        self.prices[symbol] = price
        self._notify(symbol, price)


@dataclass
class Portfolio:
    cash: Decimal
    holdings: Dict[str, int] = field(default_factory=dict)

    def on_order_update(self, order: Order) -> None:      # an observer
        if order.status is not Status.EXECUTED:
            return
        cost = order.fill_price * order.quantity
        if order.side is Side.BUY:
            self.cash -= cost
            self.holdings[order.symbol] = self.holdings.get(order.symbol, 0) + order.quantity
        else:
            self.cash += cost
            self.holdings[order.symbol] -= order.quantity


class Exchange:
    """Matches open orders against price ticks (simplified: unlimited liquidity)."""

    def __init__(self, feed: PriceFeed) -> None:
        self.open: List[Order] = []
        self.portfolios: Dict[str, Portfolio] = {}
        feed.subscribe(self._on_price)
        self.feed = feed

    def place(self, order: Order) -> Order:
        portfolio = self.portfolios[order.user]
        order.subscribe(portfolio.on_order_update)
        price = self.feed.prices.get(order.symbol)
        if order.side is Side.SELL and portfolio.holdings.get(order.symbol, 0) < order.quantity:
            order._set(Status.REJECTED)
            return order
        self.open.append(order)
        if price is not None:
            self._try_fill(order, price)
        return order

    def _on_price(self, symbol: str, price: Decimal) -> None:
        for order in [o for o in self.open if o.symbol == symbol]:
            self._try_fill(order, price)

    def _try_fill(self, order: Order, price: Decimal) -> None:
        if order.status is not Status.PLACED:
            self.open.remove(order)
            return
        if order.type.can_fill(order.side, price):
            if order.side is Side.BUY and self.portfolios[order.user].cash < price * order.quantity:
                order._set(Status.REJECTED)
            else:
                order._set(Status.EXECUTED, price)
            self.open.remove(order)
