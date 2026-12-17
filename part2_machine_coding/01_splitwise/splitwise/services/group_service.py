"""
GroupService - the entry point for group APIs.

Flow:
  get_group_payment_graph(group_id, user_id)
    1. GroupService checks the caller belongs to the group (authorisation).
       (FAQ: what stops a user sending someone else's id? Authentication -
       the id is verified with a token/password by an auth service.)
    2. ExpenseService.get_group_expenses(group_id)
    3. sum every expense's balances per user  -> one BalanceMap
    4. ExpenseService.get_payment_graph(balances)

Why sum in code and not SQL "group by"? The number of
users per expense varies, so a single row per expense can't hold balances.
You could denormalise into balances(expense_id, user_id, balance) and run
    select user_id, sum(balance) from balances
    where expense_id in (select id from expense where group_id = ?)
    group by user_id
but the nested query may perform poorly for groups (it is great for "my
balance across everything"). Choose by what you optimise for.

CACHING: get_group_expenses and
get_group_payment_graph are read by every group member, so they are worth
caching. Because results are IMMUTABLE they can be cached safely; a new
expense simply invalidates the group's entries.

CONCURRENCY: writers build new objects and swap references; readers never
block and see either the old or the new snapshot, never a half-written one.
A lock is used only to serialise WRITERS with cache invalidation.
"""
import threading
from typing import Dict, Mapping, Tuple

from splitwise.models import Amount, BalanceMap, Currency, Expense, Group, PaymentGraph

from .expense_service import ExpenseService

NIL = Amount.of(Currency.USD, 0)


class GroupService:
    def __init__(self, expense_service: ExpenseService, groups: Mapping[str, Group]) -> None:
        self.expense_service = expense_service
        self.groups = dict(groups)
        self._cache: Dict[Tuple[str, str], object] = {}
        self._write_lock = threading.Lock()

    # -------------------------------------------------------------- writes
    def add_expense(self, expense: Expense) -> None:
        with self._write_lock:
            self.expense_service.add_expense(expense)
            # Invalidate this group's cached results (they are immutable, so
            # anyone already holding one keeps a consistent, if stale, view).
            self._cache = {k: v for k, v in self._cache.items() if k[1] != expense.group_id}

    # --------------------------------------------------------------- reads
    def get_balances(self, group_id: str, user_id: str) -> BalanceMap:
        self._authorise(group_id, user_id)
        key = ("balances", group_id)
        cached = self._cache.get(key)
        if cached is None:
            cached = self._sum_expenses(self.expense_service.get_group_expenses(group_id))
            self._cache[key] = cached
        return cached

    def get_group_payment_graph(self, group_id: str, user_id: str) -> PaymentGraph:
        self._authorise(group_id, user_id)
        key = ("graph", group_id)
        cached = self._cache.get(key)
        if cached is None:
            cached = self.expense_service.get_payment_graph(self.get_balances(group_id, user_id))
            self._cache[key] = cached
        return cached

    # ------------------------------------------------------------- helpers
    def _authorise(self, group_id: str, user_id: str) -> None:
        group = self.groups.get(group_id)
        if group is None or not group.has_member(user_id):
            raise PermissionError(f"user {user_id} is not in group {group_id}")

    @staticmethod
    def _sum_expenses(expenses: Tuple[Expense, ...]) -> BalanceMap:
        result: Dict[str, Amount] = {}
        for expense in expenses:
            for user, amount in expense.user_balances.items():
                result[user] = result.get(user, NIL).add(amount)
        return BalanceMap(result)
