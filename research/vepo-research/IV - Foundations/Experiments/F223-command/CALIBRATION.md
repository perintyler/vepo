# Replaying a repeated investigation

Use the same ordered tuple of 2–512 distinct saved Python source IDs at a controller and an executor. Only the controller receives the counts and estimates which source has elevated positive sign probability. Supply panel width from 1 to the source count, total command budget from 0 to 4096 logical bits and integer inverse gap d from 2 to 128. Inspect the plan before committing to external work. One callback aggregates many trials.

```python
from calibration import run, replay
from reads import Source

pool = tuple(Source("b" * 64, f"unit/{i}.py") for i in range(90))
calls = []

def fixture(panel, repetitions):
    calls.append((panel, repetitions))
    return tuple(repetitions if x == pool[13] else 0 for x in panel)

r = run(pool, 9, 32, 2, fixture)
assert r.estimate == pool[13] and len(r.commands) == 30
assert replay(pool, 9, 32, 2, r.commands) == tuple(calls)
assert r.plan.trials == 2848 and r.plan.observations == 24768
```

This deterministic example checks scheduling. Names are format checked only. Resolve them against the trusted repository and pin the ordered list externally. Supply a tuple of positive counts aligned with each panel and use fresh independent measurements. Repeating a saved syntax read provides no new statistical evidence. The command stream has no integrity checks for valid substitutions or mismatched inputs. Both sides must agree on parameters, ordering and protocol version. The string represents logical bits. Returned statistics, setup, storage and transport overhead are outside this budget.

For the statistical guarantee assume signs in {−1,+1}, independent across candidates and repetitions. Exactly one candidate has mean at least 1/d and all others have mean zero. Stage j starting at zero retains v of s candidates by positive count, breaking ties by original order. At threshold 1/(2d), Hoeffding bounds each wrong side probability by exp(−q/(8d²)) after q repetitions. Dropping the distinguished candidate requires its own low mean or at least v ordinary high means. Markov and a union bound give conditional loss at most (1+s/v) exp(−q/(8d²)). The integer repetition rule bounds this by 1/(8(j+1)(j+2)), so total loss is at most 1/8. Without the measurement assumptions the output is only a ranking heuristic.

Plans try every first survivor count, then halve rounding up until one panel suffices and select a winner there. Each nonterminal selection sends the fixed-width binary rank of the survivor subset in colexicographic order. Lists stay in original order and packet boundaries follow from the plan. Replay can recreate all calls, while the controller keeps the final answer private. Planning minimizes panel trials within this family, then command length and individual observations. A fixed scan always fits. No claim of global optimality or measured speedup.
