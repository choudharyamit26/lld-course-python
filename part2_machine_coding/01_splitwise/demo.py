"""
Run this chapter's six-user example:  python demo.py
"""
from splitwise.models import Amount, BalanceMap, Currency
from splitwise.services import ExpenseService

balances = BalanceMap({u: Amount.of(Currency.USD, v) for u, v in
                       {"A": 90, "B": -70, "C": -40, "D": 80, "E": -100, "F": 40}.items()})
print("Balances:", balances)
for payer, payee, amount in ExpenseService().get_payment_graph(balances).transactions():
    print(f"  {payer} pays {payee} {amount}")
