# Choosing a syntax policy

From research/foundations, plan before paying for any CLI calls.

```python
from policy import plan

legal = [m for m in range(64) if not (m & 7 and m & 56)]
prior = [1] * 7
p = plan(legal, 3, prior, one_fault=True)
assert p.expected_calls * 7 == 107
assert plan(legal, 3, prior).expected_calls == 18
print(p)
```

Use a fresh [Session](README.md) in a disposable private Vepo store. Supply six immutable (revision, path) pairs in mask order for this example.

```python
from portfolio import Session
from policy import execute

session = Session(repo, pairs, legal)
answer = execute(session, 3, prior)  # full coverage by default
assert answer.observed == 63 and not answer.inferred_clean
```

Use `one_fault=True` in execute only with an external promise of at most one faulty proposal and stable, path-local labels. The first positive ends the search. The remaining bits appear in inferred_clean and have no syntax receipt. A second fault outside the observed set is undetectable. A visible violation raises Refused. A failed command or invalid receipt never licenses reuse. Retain session.trace and counts. Discard a failed session.

The integer weights give clean mass first, then mass per singleton in bit order. Zero weights never exclude cases from correctness. Full coverage supports arbitrary fault sets and ignores relative weights. Supply valid iterable inputs. The budget caps serial syntax targets. Expected calls include one initial read per proposal and one syntax call plus one read per member of each probe. A multi-member probe adds compose and op log. File labels have no separate CLI charge. Startup, planner work, storage, cleanup, failures, concurrency, runtime and unknown inference cost lie outside this objective.

For each set U remaining and b slots, minimize over its legal nonempty subsets S. Charge the calls for S times the remaining mass including clean, then add the optimal cost for U minus S with one fewer slot. Full coverage charges total mass throughout. Empty U costs zero. Nonempty U with no slots is impossible. The all-negative path orders disjoint blocks since labels are stable and legality hereditary. The solver enumerates at most b times 3^n subset choices plus polynomial overhead. Use small portfolios. No claim of merge safety follows from parser success.
