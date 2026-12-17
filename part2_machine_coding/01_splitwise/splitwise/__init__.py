"""
Payment tracking app like Splitwise (machine coding problem 1).

Splitwise is a thin facade wiring the services together, like this series'
Splitwise.java. The interesting code is in services/.
"""
from .services import ExpenseService, GroupService


class Splitwise:
    def __init__(self, group_service: GroupService, expense_service: ExpenseService) -> None:
        self.group_service = group_service
        self.expense_service = expense_service
