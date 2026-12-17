# Machine coding 1 — Payment tracking app like Splitwise


## 1. Problem statement

Features of the app:

1. Adding expenses
2. Editing expenses
3. Settling expenses
4. Group expenses, settled in a **simplified** way
5. Comments on expenses
6. Activity log of all state changes

The first four are the **core**; this series implements those.

## 2. How this series approaches a machine-coding round

1. **Clarify requirements** (don't rush to code).
2. **Find the core** — the algorithmically complex or concurrent part. Here: the simplified payment graph.
3. **Define objects** (state first), then the **APIs**, **caching**, **concurrency**, then **tests**.
4. Simple CRUD (`get_user`, `get_group`) is *not* coded — focus on the algorithmically complex parts.

Time budget for a 1-hour round: ~35 min to discuss and design, ~25 min on the critical code.

## 3. Objects (state-based approach)

Think of the state like tables:

| Object | State |
|---|---|
| `User` | id, names, bio, image |
| `Group` | name, description, image, member ids |
| `Expense` | `BalanceMap` + metadata (title, image, description, group) — **composition** |
| `Amount` | currency + `Decimal` value |
| `BalanceMap` | user → `Amount` (immutable) |
| `PaymentGraph` | creditor → (debtor → amount) |

Sign convention: **positive = is owed**, **negative = owes**. Every expense sums to zero.

![class diagram](class_diagram.jpeg)

### Why not `GROUP BY` in SQL? 

Users per expense vary, so balances don't fit in one row. Denormalising into `balances(expense_id, user_id, balance)` allows:

```sql
select user_id, sum(balance) from balances
where expense_id in (select id from expense where group_id = '123')
group by user_id;
```

— a nested query that may be slow for groups, but great for one user's balances. **Denormalise depending on what you optimise.**

## 4. The core algorithm — simplified balances (two heaps)

Goal: settle everyone with the **fewest transactions** (graph edges).

```
positives = max-heap of creditors; negatives = max-heap (by |amount|) of debtors
while heaps not empty:
    c = pop largest creditor; d = pop largest debtor
    d pays c  min(c, |d|)                       → one edge
    push back whoever has money left
```

Worked example from this chapter (`python demo.py`):

| A | B | C | D | E | F |
|---|---|---|---|---|---|
| +90 | −70 | −40 | +80 | −100 | +40 |

→ E pays A 90 · B pays D 70 · C pays F 40 · E pays D 10 (4 edges).

* **Why a heap?** Top element in O(1) vs O(log n) for a balanced BST (quiz).
* **Do both heaps empty together?** Yes — total paid = total owed (quiz).
* **Not optimal:** `+80 +25` vs `−25 −20 −20 −20 −20` → optimal 5 edges, greedy 6. The true minimum is a subset-sum/knapsack-style search (NP-hard). Greedy is simple, fast (O(n log n)) and good enough. `tests/…::test_greedy_is_not_optimal` proves it.

## 5. APIs, caching, concurrency

* Main APIs: `get_group_expenses`, `get_group_payment_graph(group_id, user_id)` (`user_id` authorises the caller).
* **Cache** the group APIs — many members read them.
* **Concurrency problem:** editing an expense updates two balances; a reader in between sees `A=10, B=-5` — they don't sum to zero, which is an illegal, meaningless response.

| Option | How | Trade-off |
|---|---|---|
| Read-write lock | writers block readers | always fresh; readers wait |
| **Immutability** (chosen) | build a new map, swap the reference | readers never block; may read **stale but consistent** data (eventual consistency) |

> The API may return a stale value, but never an inconsistent one.

In code: `BalanceMap` is a read-only view, `Amount.add()` returns a new object, `ExpenseService` stores tuples and swaps them, `GroupService` caches immutable results and invalidates per group on writes.

**Money:** `Decimal`, never `float` (Java's `BigDecimal` equivalent).

## 6. Architecture

```
client ──get_group_payment_graph(group, user)──▶ GroupService
                                                  ├─ authorise user in group
                                                  ├─ ExpenseService.get_group_expenses(group)
                                                  ├─ sum balances per user
                                                  └─ ExpenseService.get_payment_graph(balances)
```

UserService is mocked (plain CRUD).

## 7. FAQs (from this series)

* **Could simplification make strangers pay each other?** Yes (B, C pay D whom they don't know). So *simplify payments* should be optional; the alternative is **transitive (pairwise) settlement** — `services/settlement.py`, tested in `FaqTest`.
* **Does the expense service's payment graph work for one expense?** Yes — pass that expense's balances.
* **Read-write lock benefit (quiz)?** No stale reads; no extra objects created.

## 8. Tips from the conclusion

1. Don't jump into coding — clarify what the interviewer wants to see (algorithm? concurrency?).
2. **Attack the main problem first**; don't start with user registration or model boilerplate. Code the behaviours you need, and the state follows.
3. Know your IDE's shortcuts; **formatting matters** — people like reading clean code.

## 9. Run

```bash
python -m unittest -v
python demo.py
```
