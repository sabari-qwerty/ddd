# DDD Roadmap Lab

Hands-on Domain-Driven Design practice in plain Python. Each lab is a small, self-checking exercise. You read a concept, write the code, and run the file until every check passes. A local reader serves all the source material offline.

## What's inside

```
.
├── checker.py                          # tiny test runner used by every lab (don't edit)
├── lab01_ubiquitous_language.py … lab11_bounded_context_canvas.py
├── tmp/mindlab01_parcel.py             # "Mind Lab": gated exercise that trains the modelling process
└── reader/                             # offline reader (index.html + content.json + images)
    └── ddd-crew/                       # assets from the DDD Crew repositories
```

## Requirements

- Python 3.8+
- No third-party packages

## Getting started

### 1. Open the reader

```bash
cd reader
python3 -m http.server 8765
```

Then open <http://localhost:8765>. Each lab's header says which reader page to study first (`READ FIRST: ...`).

### 2. Do the labs in order

```bash
python3 lab01_ubiquitous_language.py
```

- Write code only between the `YOUR CODE START` / `YOUR CODE END` markers.
- Re-run until every check shows ✅ (⏳ = not written yet, ❌ = failing).
- Then answer the **THINK** questions at the bottom of each lab.

## Labs

### Foundations (DDD Roadmap)

| # | Lab | Concept |
|---|-----|---------|
| 01 | `lab01_ubiquitous_language.py` | Ubiquitous Language: rewrite cryptic legacy code as a `Subscription` that uses the domain expert's words |
| 02 | `lab02_value_object.py` | Value Object: an immutable, self-validating `Money` |
| 03 | `lab03_entity.py` | Entity: identity matters more than attributes (`Customer`, `CustomerId`, `EmailAddress`) |
| 04 | `lab04_aggregate.py` | Aggregate: an `Order` that protects its own invariants |
| 05 | `lab05_domain_events.py` | Domain Events: record facts (`OrderPlaced`) and react to them elsewhere |
| 06 | `lab06_repository_app_service.py` | Repository + Application Service: load → domain → save → publish |
| 07 | `lab07_anti_corruption_layer.py` | Anti-Corruption Layer: keep legacy terms out of your model |
| 08 | `lab08_event_sourcing.py` | Event Sourcing: rebuild a `BankAccount` by replaying events |

### Strategic design (DDD Crew)

| # | Lab | Concept |
|---|-----|---------|
| 09 | `lab09_context_map.py` | Context Map: team relationships and context-map patterns |
| 10 | `lab10_aggregate_canvas.py` | Aggregate Design Canvas → code: invariant or corrective policy? |
| 11 | `lab11_bounded_context_canvas.py` | Bounded Context Canvas: build a reviewer that catches weak canvases |

### Mind Lab

`tmp/mindlab01_parcel.py` tests your thinking as well as your code. It has five gates, and each one opens only after the previous one passes:

1. **Rules**: turn the story into rules
2. **Guess**: estimate how many moves are forbidden
3. **Table**: fill in every state × action cell
4. **Code**: write the `Parcel` class (hidden attacks probe every cell)
5. **Attack**: write tests that catch four broken versions of your code

## How checking works

`checker.py` provides a `@check("description")` decorator and a `raises(...)` helper. Each lab registers its checks and calls `report(...)`. The process exits with code `0` when every check passes and `1` otherwise.

## Credits & licenses

- Roadmap content: [masoud-bahrami/domain-driven-design-roadmap](https://github.com/masoud-bahrami/domain-driven-design-roadmap), MIT
- Strategic design material: [DDD Crew](https://github.com/ddd-crew) repositories, CC BY-SA 4.0 / CC BY 4.0
