import unittest
from decimal import Decimal as D

from coupons import (Cart, Coupon, CouponEngine, CouponIndex, Discount, RuleFactory, Scope)


def setup_engine():
    index = CouponIndex()
    index.add(Coupon("WELCOME50", Scope.PLATFORM, "", Discount(percent=D(50), cap=D(100)),
                     (RuleFactory.create({"type": "first_order"}),)))
    index.add(Coupon("PIZZA75", Scope.RESTAURANT, "r1", Discount(flat=D(75)),
                     (RuleFactory.create({"type": "min_cart_value", "amount": 300}),),
                     clubbable=True))
    index.add(Coupon("UPI20", Scope.PLATFORM, "", Discount(flat=D(20)),
                     (RuleFactory.create({"type": "payment_method", "methods": ["UPI"]}),
                      RuleFactory.create({"type": "valid_till", "expiry": 1000})),
                     clubbable=True))
    index.add(Coupon("ASHA10", Scope.USER, "asha", Discount(percent=D(10))))
    return CouponEngine(index)


def cart(**kw):
    base = dict(user_id="asha", restaurant_id="r1", total=D(400), payment_method="UPI", now=500)
    base.update(kw)
    return Cart(**base)


class CouponTest(unittest.TestCase):
    def setUp(self):
        self.engine = setup_engine()

    def test_index_only_returns_candidates(self):
        self.assertEqual(set(self.engine.list_for(cart(restaurant_id="r2", user_id="bob"))),
                         {"WELCOME50", "UPI20"})

    def test_reasons_are_shown(self):
        listing = self.engine.list_for(cart(total=D(250), payment_method="CARD"))
        self.assertEqual(listing["PIZZA75"], ["cart must be at least Rs 300"])
        self.assertEqual(listing["UPI20"], ["pay with UPI"])
        self.assertEqual(listing["ASHA10"], [])

    def test_percent_with_cap(self):
        result = self.engine.apply(cart(is_first_order=True, total=D(400)), ["WELCOME50"])
        self.assertEqual(result.discount, D(100))             # 50% of 400 capped at 100

    def test_clubbing_allowed(self):
        result = self.engine.apply(cart(), ["PIZZA75", "UPI20"])
        self.assertEqual((result.applied, result.discount), (["PIZZA75", "UPI20"], D(95)))

    def test_clubbing_refused(self):
        result = self.engine.apply(cart(), ["PIZZA75", "ASHA10"])
        self.assertEqual(result.applied, [])
        self.assertIn("cannot be combined", result.errors["ASHA10"][0])

    def test_expired_and_foreign_coupons(self):
        self.assertIn("UPI20", self.engine.apply(cart(now=2000), ["UPI20"]).errors)
        self.assertIn("ASHA10", self.engine.apply(cart(user_id="bob"), ["ASHA10"]).errors)


if __name__ == "__main__":
    unittest.main()
