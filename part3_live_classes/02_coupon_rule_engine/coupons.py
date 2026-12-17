"""
Coupon rule engine for a food delivery app (live class, Nov 2023).

REQUIREMENTS (from the class)
* Many coupons: "50% off up to Rs 100", "Rs 75 off above Rs 300 at this
  restaurant", "only with UPI / this bank's card", "only for new users",
  "valid till Sunday"...
* A coupon can be valid for a USER, a RESTAURANT or the whole PLATFORM.
* Show which coupons apply to the current cart (and why the others don't).
* ONE apply API. Clubbing: some coupons can be combined, most can't.
* Admins create coupons with flexible rules from a dashboard -> the rules
  arrive as DATA and must be mapped to objects.

DESIGN
* Rule (Strategy / rule-engine idea from part 1, ch 5): each condition is an
  object with is_satisfied(cart) and a human reason. A coupon HAS a list of
  rules; it is valid when all of them pass. New kinds of condition = new
  Rule class, nothing else changes (open-closed).
* RuleFactory maps admin JSON ({"type": "min_cart_value", "amount": 300})
  to Rule objects - which maps flexible admin-defined rules to objects.
* Discount is separate from validity (percent with cap, or flat).
* CouponIndex: don't evaluate every coupon in the system for every cart.
  Index by scope -> only CANDIDATE coupons (this user's, this restaurant's,
  platform-wide) are checked. 
* Money in Decimal.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from collections import defaultdict
from dataclasses import dataclass, field
from decimal import Decimal
from enum import Enum
from typing import Dict, Iterable, List, Optional, Tuple


# --------------------------------------------------------------- the cart
@dataclass(frozen=True)
class Cart:
    user_id: str
    restaurant_id: str
    total: Decimal
    payment_method: str
    now: int                      # injected time (epoch seconds)
    is_first_order: bool = False


# ------------------------------------------------------------------ rules
class Rule(ABC):
    @abstractmethod
    def is_satisfied(self, cart: Cart) -> bool: ...

    @abstractmethod
    def reason(self) -> str:
        """Shown to the user when the rule fails ("add Rs 30 more")."""


@dataclass(frozen=True)
class MinCartValue(Rule):
    amount: Decimal

    def is_satisfied(self, cart: Cart) -> bool:
        return cart.total >= self.amount

    def reason(self) -> str:
        return f"cart must be at least Rs {self.amount}"


@dataclass(frozen=True)
class PaymentMethodIs(Rule):
    methods: Tuple[str, ...]

    def is_satisfied(self, cart: Cart) -> bool:
        return cart.payment_method in self.methods

    def reason(self) -> str:
        return "pay with " + " or ".join(self.methods)


@dataclass(frozen=True)
class ValidTill(Rule):
    expiry: int

    def is_satisfied(self, cart: Cart) -> bool:
        return cart.now <= self.expiry

    def reason(self) -> str:
        return "coupon has expired"


@dataclass(frozen=True)
class FirstOrderOnly(Rule):
    def is_satisfied(self, cart: Cart) -> bool:
        return cart.is_first_order

    def reason(self) -> str:
        return "only on your first order"


class RuleFactory:
    """Admin dashboard JSON -> Rule objects (Factory pattern)."""

    @staticmethod
    def create(spec: dict) -> Rule:
        kind = spec["type"]
        if kind == "min_cart_value":
            return MinCartValue(Decimal(str(spec["amount"])))
        if kind == "payment_method":
            return PaymentMethodIs(tuple(spec["methods"]))
        if kind == "valid_till":
            return ValidTill(int(spec["expiry"]))
        if kind == "first_order":
            return FirstOrderOnly()
        raise ValueError(f"unknown rule type {kind!r}")


# --------------------------------------------------------------- discounts
@dataclass(frozen=True)
class Discount:
    percent: Decimal = Decimal(0)
    cap: Optional[Decimal] = None
    flat: Decimal = Decimal(0)

    def amount_off(self, total: Decimal) -> Decimal:
        off = total * self.percent / 100 + self.flat
        if self.cap is not None:
            off = min(off, self.cap)
        return min(off, total)


# ---------------------------------------------------------------- coupons
class Scope(Enum):
    USER = "USER"
    RESTAURANT = "RESTAURANT"
    PLATFORM = "PLATFORM"


@dataclass(frozen=True)
class Coupon:
    code: str
    scope: Scope
    scope_id: str                  # user id / restaurant id / "" for platform
    discount: Discount
    rules: Tuple[Rule, ...] = ()
    clubbable: bool = False

    def failed_rules(self, cart: Cart) -> List[Rule]:
        return [r for r in self.rules if not r.is_satisfied(cart)]


class CouponIndex:
    def __init__(self) -> None:
        self._by_scope: Dict[Tuple[Scope, str], List[Coupon]] = defaultdict(list)
        self._by_code: Dict[str, Coupon] = {}

    def add(self, coupon: Coupon) -> None:
        self._by_scope[(coupon.scope, coupon.scope_id)].append(coupon)
        self._by_code[coupon.code] = coupon

    def candidates(self, cart: Cart) -> Iterable[Coupon]:
        yield from self._by_scope[(Scope.USER, cart.user_id)]
        yield from self._by_scope[(Scope.RESTAURANT, cart.restaurant_id)]
        yield from self._by_scope[(Scope.PLATFORM, "")]

    def get(self, code: str) -> Optional[Coupon]:
        return self._by_code.get(code)


@dataclass
class ApplyResult:
    applied: List[str] = field(default_factory=list)
    discount: Decimal = Decimal(0)
    errors: Dict[str, List[str]] = field(default_factory=dict)


class CouponEngine:
    def __init__(self, index: CouponIndex) -> None:
        self.index = index

    def list_for(self, cart: Cart) -> Dict[str, List[str]]:
        """Every candidate coupon with the reasons it doesn't apply ([] = applies)."""
        return {c.code: [r.reason() for r in c.failed_rules(cart)]
                for c in self.index.candidates(cart)}

    def apply(self, cart: Cart, codes: List[str]) -> ApplyResult:
        """The single apply API: validates scope, rules and clubbing."""
        result = ApplyResult()
        candidates = {c.code for c in self.index.candidates(cart)}
        chosen: List[Coupon] = []
        for code in codes:
            coupon = self.index.get(code)
            if coupon is None or code not in candidates:
                result.errors[code] = ["not available for this order"]
                continue
            failed = coupon.failed_rules(cart)
            if failed:
                result.errors[code] = [r.reason() for r in failed]
                continue
            chosen.append(coupon)
        if len(chosen) > 1 and not all(c.clubbable for c in chosen):
            for c in chosen:
                result.errors[c.code] = ["cannot be combined with other coupons"]
            return result
        remaining = cart.total
        for coupon in chosen:
            off = coupon.discount.amount_off(remaining)
            remaining -= off
            result.discount += off
            result.applied.append(coupon.code)
        return result
