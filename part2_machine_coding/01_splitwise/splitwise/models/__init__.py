"""
Models for the payment tracking app.

STATE-FIRST objects: the
series finds the objects by asking what STATE the system keeps - almost like
designing tables: users, groups, expenses, balances.

    User        id, names, bio, image
    Group       name, description, image, member user ids
    Expense     a BalanceMap (who is +/- how much) + metadata (title, image,
                description, group id)       <- COMPOSITION: expense = balances + info
    Amount      currency + value (Decimal, never float, for money)
    BalanceMap  user id -> Amount (immutable)
    PaymentGraph  payer -> (payee -> Amount): who should pay whom

Sign convention (same as this series' tests):
    positive amount  = the user is OWED money (gets money back)
    negative amount  = the user OWES money
A balanced expense sums to zero.
"""
from .currency import Currency
from .amount import Amount
from .balance_map import BalanceMap
from .user import User
from .group import Group
from .expense import Expense
from .payment_graph import PaymentGraph

__all__ = ["Currency", "Amount", "BalanceMap", "User", "Group", "Expense", "PaymentGraph"]
