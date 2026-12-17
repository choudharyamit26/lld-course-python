"""
Transitive (pairwise) settlement - from this series FAQ.

Simplified settlement can make strangers pay each other:
    A, B, C are friends; A and D are friends; D knows neither B nor C.
    B owes A 10, C owes A 10, A owes D 20.
    Simplified: B pays D 10, C pays D 10  -> D chases two strangers.

So "simplify payments" should be OPTIONAL per group. The alternative sums
balances per PAIR of users across expenses and keeps those pair debts:
    (A <- B) 10, (A <- C) 10, (D <- A) 20   -> 3 transactions instead of 2.

Each expense's own payment graph says who pays whom inside it; summing those
edges per pair (netting opposite directions) gives the transitive plan.
"""
from typing import Dict, Iterable, Tuple

from splitwise.models import Amount, BalanceMap, Currency, Expense, PaymentGraph

from .expense_service import ExpenseService


def transitive_settlement(expenses: Iterable[Expense], service: ExpenseService) -> PaymentGraph:
    pair: Dict[Tuple[str, str], Amount] = {}            # (creditor, debtor) -> amount
    currency = Currency.USD
    for expense in expenses:
        for debtor, creditor, amount in service.get_payment_graph(expense.user_balances).transactions():
            currency = amount.currency
            reverse = (debtor, creditor)
            if reverse in pair:                          # net opposite debts
                net = pair.pop(reverse).amount - amount.amount
                if net > 0:
                    pair[reverse] = Amount(currency, net)
                elif net < 0:
                    pair[(creditor, debtor)] = Amount(currency, -net)
            else:
                key = (creditor, debtor)
                pair[key] = pair.get(key, Amount(currency, 0)).add(amount)
    graph: Dict[str, Dict[str, Amount]] = {}
    for (creditor, debtor), amount in pair.items():
        graph.setdefault(creditor, {})[debtor] = amount
    return PaymentGraph({k: BalanceMap(v) for k, v in graph.items()})
