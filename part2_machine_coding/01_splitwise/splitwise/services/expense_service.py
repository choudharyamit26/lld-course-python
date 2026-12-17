"""
ExpenseService - stores expenses and holds THE algorithm.

Storage is mocked with an in-memory dict ("You're not expected to code all
this out. So you can just mock this."). The comment above the dict shows the
SQL it stands for, like this series' code.

THE ALGORITHM: simplified settlement with two heaps

    Goal: settle everyone with as FEW transactions (graph edges) as possible.

    1. Split users into two pools: positive balances (owed) and negative
       balances (owe).
    2. Repeatedly take the LARGEST positive and the LARGEST negative.
       The debtor pays min(|neg|, pos) to the creditor -> one edge.
    3. Whoever has money left (if anyone) goes back into its heap.
    4. Stop when the heaps are empty. Because every expense sums to zero,
       BOTH heaps empty at the same time .

    Data structure: a heap (Java PriorityQueue, Python heapq). Quiz: why a
    heap and not a balanced BST? Getting the top element is O(1) in a heap
    vs O(log n) in a BST; both insert in O(log n).

    Greedy, NOT optimal. Example from this chapter: +80 +25 vs -25 -20 -20 -20
    -20. Optimal pairs 25 with -25 and 80 with the four -20s: 5 edges. Greedy
    matches 80 with 25 first and needs 6. Finding the true minimum means
    finding sub-groups that sum to zero - a subset-sum / knapsack style
    problem (NP-hard). The greedy version is simple to code, simple to reason about, and fast. tests/test_algorithm.py shows this example.

    Running time: O(n log n) for n users.
"""
import heapq
from decimal import Decimal
from itertools import count
from typing import Dict, List, Tuple

from splitwise.models import Amount, BalanceMap, Currency, Expense, PaymentGraph


class ExpenseService:
    def __init__(self) -> None:
        # select * from expenses where group_id = :group_id
        self._group_expenses: Dict[str, Tuple[Expense, ...]] = {}

    def add_expense(self, expense: Expense) -> None:
        if expense.group_id is None:
            return
        # Copy-on-write: build a new tuple and swap the reference (immutability).
        current = self._group_expenses.get(expense.group_id, ())
        self._group_expenses[expense.group_id] = current + (expense,)

    def get_group_expenses(self, group_id: str) -> Tuple[Expense, ...]:
        return self._group_expenses.get(group_id, ())

    # ------------------------------------------------------------ algorithm
    def get_payment_graph(self, balances: BalanceMap) -> PaymentGraph:
        tie = count()   # tie-breaker so heapq never compares user ids/amounts oddly
        # heapq is a MIN-heap: store -value to pop the largest first.
        positives: List[Tuple[Decimal, int, str]] = []
        negatives: List[Tuple[Decimal, int, str]] = []
        currency = Currency.USD
        for user, amount in balances.items():
            currency = amount.currency
            if amount.amount > 0:
                heapq.heappush(positives, (-amount.amount, next(tie), user))
            elif amount.amount < 0:
                heapq.heappush(negatives, (amount.amount, next(tie), user))   # most negative first
            # zero balances need no transaction

        graph: Dict[str, Dict[str, Amount]] = {}
        while positives and negatives:
            neg_pos_value, _, creditor = heapq.heappop(positives)
            neg_value, _, debtor = heapq.heappop(negatives)
            owed = -neg_pos_value           # how much the creditor should get
            owes = -neg_value               # how much the debtor must pay
            paid = min(owed, owes)
            graph.setdefault(creditor, {})[debtor] = Amount(currency, paid)

            remaining = owed - owes
            if remaining > 0:               # creditor still owed money
                heapq.heappush(positives, (-remaining, next(tie), creditor))
            elif remaining < 0:             # debtor still owes money
                heapq.heappush(negatives, (remaining, next(tie), debtor))

        if positives or negatives:
            raise ValueError("balances do not sum to zero")
        return PaymentGraph({k: BalanceMap(v) for k, v in graph.items()})
