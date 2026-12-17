# Chapter 11 — Command pattern, composition over inheritance, publisher/subscriber


## 1. The new requirement

To keep players engaged:

1. Email the player who **wins**.
2. Email a player who **comes back after 10 days**: "We are glad you are back".

The first version called `email_service.send_email(user, message)` straight from game code. Fine for two emails — not for hundreds with links, images, templates and deferred sends. A generic `send_email(...)` with every possible parameter means one small change to that function ripples through the whole code base.

## 2. Command pattern

Wrap the parameters into **one object** and give the service **one** method:

```python
email_service.execute(EmailCommand(...))
```

| Concern | Who |
|---|---|
| *invoking* the action | where the event happens (game code / event bus) |
| *how* to do it (what, to whom, which link) | the **command** |
| *doing* it | the **service** |

Business logic such as "users in the US get a US link" goes into **command creation** — not into game code (duplicated everywhere) and not into the email service (it should just send). This series links this to **CQRS** and to why commands are often called *messages* or *events* today.

At first the command had many fields, so it got a **builder**.

## 3. Inheritance vs composition

Adding SMS, this series made `NotificationCommand` the base of `EmailCommand`/`SMSCommand`, with a base builder. It breaks (`experiments/inheritance_attempt.py`):

* the base builder's `build()` can only return the **base** type, but `EmailService` needs an `EmailCommand`;
* "fixes": an unchecked **typecast** (LSP smell; nothing warns you when it's wrong) or `build_email()/build_sms()` on the base (edit the base per channel).

> A generic class should not hand out specific types of objects.

**Composition:** common state goes into `NotificationDetails`, which each command **has**. Each command keeps only its own fields (email has `link`, SMS doesn't) and the type system knows exactly what each service receives.

Rule of thumb from this series' quiz: *inheritance for "is-a", composition for "has-a"*, and prefer composition when behaviour varies with state/configuration.

## 4. Publisher / subscriber

Each win now triggered email **and** SMS from game code — and in-app notifications would mean copy-paste again. Many parties care about one event → separate **producing** events from **consuming** them.

1. Shared list + consumers polling with `sleep(1)` → rejected: *when* to consume and *what* to do are different concerns.
2. **EventBus** with `publish(event)` and `subscribe(callback, event_type)`.

```python
bus.subscribe(email_service.on_event)               # every event
bus.subscribe(sms_service.on_event, EventType.WIN)  # wins only
bus.publish(Event(user, "Congratulations on the win!", link, EventType.WIN))
```

* Publisher doesn't know its consumers; a new consumer is **one line**.
* `Event` became concrete with a `type` field (it started as abstract `WinEvent`/`ActivityEvent`).

## 5. Two final clean-ups

* **Single-argument builder = anti-pattern.** Once commands are built from one `Event`, the builders have one input and one way to build → deleted; plain constructors `EmailCommand(event)`.
* **No surprising nested calls.** `command.receiver`, not `command.details.receiver` — the command encapsulates its internals.

## 6. Code tour

```
gameengine/
├── user/user.py                  # User + is_inactive_for()
├── events/event.py, event_bus.py # Event, EventType, EventBus
├── commands/commands.py          # NotificationDetails, EmailCommand, SMSCommand
├── services/                     # EmailService, SMSService (+ on_event adapters)
└── api/game_events.py            # the invoking side
experiments/inheritance_attempt.py  # why inheritance failed
tests/test_notifications.py
```

```bash
python -m unittest -v
python main.py --demo
```

## 7. Where next?

The bus here is synchronous and in-memory. **Part 2 → Event Bus** builds the real one: topics, push/pull subscribers, ordering with keyed executors, retries and a dead letter queue.
