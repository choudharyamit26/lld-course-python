import unittest
from decimal import Decimal as D

from trading import Exchange, Limit, Market, Order, Portfolio, PriceFeed, Side, Status


class TradingTest(unittest.TestCase):
    def setUp(self):
        self.feed = PriceFeed()
        self.exchange = Exchange(self.feed)
        self.exchange.portfolios["asha"] = Portfolio(cash=D(10_000))
        self.feed.tick("INFY", D(1500))

    def test_market_order_fills_now_and_observers_hear(self):
        updates = []
        order = Order("asha", "INFY", Side.BUY, 2, Market())
        order.subscribe(lambda o: updates.append(o.status))
        self.exchange.place(order)
        self.assertEqual(updates, [Status.EXECUTED])
        self.assertEqual(self.exchange.portfolios["asha"].holdings, {"INFY": 2})
        self.assertEqual(self.exchange.portfolios["asha"].cash, D(7000))

    def test_limit_order_waits_for_price(self):
        order = self.exchange.place(Order("asha", "INFY", Side.BUY, 1, Limit(D(1400))))
        self.assertEqual(order.status, Status.PLACED)
        self.feed.tick("INFY", D(1450))
        self.assertEqual(order.status, Status.PLACED)
        self.feed.tick("INFY", D(1390))
        self.assertEqual((order.status, order.fill_price), (Status.EXECUTED, D(1390)))

    def test_rejections_and_cancel(self):
        sell = self.exchange.place(Order("asha", "INFY", Side.SELL, 1, Market()))
        self.assertEqual(sell.status, Status.REJECTED)              # holds no shares
        big = self.exchange.place(Order("asha", "INFY", Side.BUY, 100, Market()))
        self.assertEqual(big.status, Status.REJECTED)               # not enough cash
        limit = self.exchange.place(Order("asha", "INFY", Side.BUY, 1, Limit(D(1))))
        limit.cancel()
        self.feed.tick("INFY", D(1))
        self.assertEqual(limit.status, Status.CANCELLED)


if __name__ == "__main__":
    unittest.main()
