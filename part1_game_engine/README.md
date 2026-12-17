# Part 1 — The game engine series (principles and patterns)

One codebase — a turn-based game AI engine, played on tic-tac-toe — written first with **no design**, then changed by a stream of product requests. Each request exposes a problem; each fix teaches a principle or pattern.

Every chapter folder is a **complete, runnable snapshot** of the code at the end of that chapter. Diff neighbouring chapters to see exactly what changed:

```bash
diff -ru ch04_dont_repeat_yourself/gameengine ch05_open_closed_rule_engine_builder/gameengine
```

| Ch | Folder | Product request / problem | Principles & patterns |
|---|---|---|---|
| 1 | `ch01_building_a_game_engine` | Build the engine | API-first design, readability/extensibility/correctness, null-check debugging |
| 2 | `ch02_single_responsibility` | GameEngine does everything | **SRP**, abstract classes, unit tests named by behaviour |
| 3 | `ch03_exploring_moves_prototype` | Smarter AI | **Prototype**, stateless exploration (copy vs undo), no magic numbers |
| 4 | `ch04_dont_repeat_yourself` | 4 copy-pasted loops | **DRY**, traversal functions (lambdas), **Iterator** |
| 5 | `ch05_open_closed_rule_engine_builder` | Report forks | **Open-Closed**, **rule engine**, **Builder**, onion wrappers |
| 6 | `ch06_liskov_substitution_timers` | Timed games | **Liskov Substitution**, composition over inheritance, `RuleSet`, extracting nested objects |
| 7 | `ch07_isp_dip_chain_of_responsibility` | AI personalities | **Interface Segregation**, **Dependency Inversion**, **Chain of Responsibility**, **Singleton**, Null Object |
| 8 | `ch08_memento_proxy_flyweight` | Undo + memory | **Memento**, **Proxy**, **Flyweight**, de-nesting the five-loop labyrinth |
| 9 | `ch09_test_driven_state_factory` | Hard-to-test Game | **State** (tried and rejected), **Factory**, tests first |
| 10 | `ch10_strategy_pattern_object_pool` | Timed bugs, AI if/else | **Strategy** + StrategyFactory, **Object pool**, static init, five bug fixes |
| 11 | `ch11_command_pubsub_notifications` | Email/SMS notifications | **Command**, composition vs inheritance, **Publisher/Subscriber** |

## How to study a chapter

1. Read the chapter's `README.md` (concept + why).
2. Read the code — every file has a header comment explaining its role and the decision behind it.
3. Run the tests: `cd chXX_... && python -m unittest -v`.
4. Play: `python main.py` (or `python main.py --demo`).
5. Do the "Try it yourself" exercises.

## Final package layout (chapter 11)

```
gameengine/
├── api/          game_engine.py, rule_engine.py, ai_engine.py, game_events.py
├── game/         board.py (Board, CellBoard), cell.py, move.py, player.py, game.py,
│                 game_config.py, game_state.py, game_info.py, fork.py, rule.py,
│                 history.py, board_proxy.py
├── boards/       tic_tac_toe_board.py
├── placements/   chain of responsibility tactics
├── strategies/   Strategy, Basic/Smart/Optimal, StrategyFactory
├── factories/    GameFactory
├── utils/        board helpers
├── user/ events/ commands/ services/   notifications
```
