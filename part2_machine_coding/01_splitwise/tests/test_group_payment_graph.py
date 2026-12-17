"""
Python port of the original Java GroupPaymentGraphTest (same numbers), plus
tests for the FAQ cases, immutability, caching and authorisation.

"Test on a worked example: the examples keep you grounded."
"""
import unittest
from decimal import Decimal

from splitwise.models import Amount, BalanceMap, Currency, Expense, Group
from splitwise.services import ExpenseService, GroupService, transitive_settlement


def usd(n):
    return Amount.of(Currency.USD, n)


def expense(title, group="123", **balances):
    return Expense(BalanceMap({u: usd(v) for u, v in balances.items()}), title,
                   "example.com", title, group)


def groups():
    return {"123": Group("Europe", "Euro trip", "example.com", ("A", "B", "C"))}


class GroupPaymentGraphTest(unittest.TestCase):
    def test_default(self):                          # defaultTest()
        es = ExpenseService()
        es.add_expense(expense("outing1", A=10, B=20, C=-30))
        es.add_expense(expense("outing2", A=-50, B=10, C=40))
        es.add_expense(expense("outing3", A=90, C=-90))
        balances = GroupService(es, groups()).get_balances("123", "A")
        self.assertEqual(balances.get("A"), usd(50))
        self.assertEqual(balances.get("B"), usd(30))
        self.assertEqual(balances.get("C"), usd(-80))

    def test_payment_graph(self):                    # paymentGraphTest()
        es = ExpenseService()
        es.add_expense(expense("outing1", A=90, B=-70, C=-40, D=80, E=-100, F=40))
        graph = GroupService(es, groups()).get_group_payment_graph("123", "A").graph
        self.assertEqual(graph["A"].get("E"), usd(90))   # E pays A 90
        self.assertEqual(graph["D"].get("B"), usd(70))
        self.assertEqual(graph["F"].get("C"), usd(40))
        self.assertEqual(graph["D"].get("E"), usd(10))


class AlgorithmTest(unittest.TestCase):
    def test_greedy_is_not_optimal(self):
        # Example: optimal = 5 edges (25-25, and 80 with four 20s).
        es = ExpenseService()
        graph = es.get_payment_graph(BalanceMap({
            "P1": usd(80), "P2": usd(25),
            "N1": usd(-25), "N2": usd(-20), "N3": usd(-20), "N4": usd(-20), "N5": usd(-20)}))
        self.assertEqual(graph.edge_count(), 6)      # greedy pays one extra edge

    def test_settles_everyone(self):
        es = ExpenseService()
        balances = BalanceMap({"A": usd(30), "B": usd(-10), "C": usd(-20)})
        net = {u: Decimal(0) for u in "ABC"}
        for payer, payee, amount in es.get_payment_graph(balances).transactions():
            net[payer] += amount.amount
            net[payee] -= amount.amount
        self.assertEqual(net, {"A": -30, "B": 10, "C": 20})   # exactly cancels balances

    def test_decimal_has_no_float_error(self):
        self.assertEqual(usd("0.1").add(usd("0.2")), usd("0.3"))   # 0.1+0.2 != 0.3 as floats
        with self.assertRaises(TypeError):
            usd(0.1)


class FaqTest(unittest.TestCase):
    def test_simplified_vs_transitive(self):
        es = ExpenseService()
        es.add_expense(expense("e1", A=10, B=-10))
        es.add_expense(expense("e2", A=10, C=-10))
        es.add_expense(expense("e3", A=-20, D=20))
        g = {"123": Group("g", "", "", ("A", "B", "C", "D"))}
        simplified = GroupService(es, g).get_group_payment_graph("123", "A")
        self.assertEqual(simplified.edge_count(), 2)               # B and C pay D (strangers!)
        self.assertEqual(set(simplified.graph["D"].balances), {"B", "C"})
        transitive = transitive_settlement(es.get_group_expenses("123"), es)
        self.assertEqual(transitive.edge_count(), 3)               # friends pay friends


class SafetyTest(unittest.TestCase):
    def test_only_members_can_read(self):
        with self.assertRaises(PermissionError):
            GroupService(ExpenseService(), groups()).get_balances("123", "Z")

    def test_unbalanced_expense_rejected(self):
        with self.assertRaises(ValueError):
            expense("bad", A=10, B=-5)

    def test_balance_maps_are_immutable(self):
        bm = BalanceMap({"A": usd(1), "B": usd(-1)})
        with self.assertRaises(TypeError):
            bm.balances["A"] = usd(5)
        self.assertEqual(bm.with_balance("A", usd(5)).get("A"), usd(5))
        self.assertEqual(bm.get("A"), usd(1))                       # original unchanged

    def test_cache_is_invalidated_by_new_expense(self):
        es = ExpenseService()
        gs = GroupService(es, groups())
        gs.add_expense(expense("e1", A=10, B=-10))
        old = gs.get_balances("123", "A")
        self.assertIs(old, gs.get_balances("123", "A"))             # cached
        gs.add_expense(expense("e2", A=-10, B=10))
        new = gs.get_balances("123", "A")
        self.assertEqual(new.get("A"), usd(0))
        self.assertEqual(old.get("A"), usd(10))      # an old reader still sees a consistent snapshot


if __name__ == "__main__":
    unittest.main()
