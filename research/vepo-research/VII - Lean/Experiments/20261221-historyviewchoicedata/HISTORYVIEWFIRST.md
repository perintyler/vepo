# Choose preview once from the old corpus

```lean
import ViewFirstCases
open Cache Cache.ViewFirst
#check ViewFirst.choose
#check ViewFirst.firstLaw
#check ViewFirst.families
#check ViewFirst.law
#eval chooseDepth [ViewFirst.pair] id ViewFirst.pair SingletonTrace.enough
#eval testAny [ViewFirst.pair] [extra 0] id ViewFirst.pair SingletonTrace.enough
#eval testAny [ViewFirst.pair] [extra 1] id ViewFirst.pair SingletonTrace.enough
#eval testAny [ViewFirst.pair] [extra 0,extra 1] id ViewFirst.pair SingletonTrace.enough
```

Use full encoded views as in HISTORYVIEWINTERVAL.md. Fix an old witness trace w and capacity. Select the least depth admitting a policy on the old corpus alone. If there is none, every extension fails and the executable selector defaults to zero. Use testAny to decide acceptance.

The same depth works for **every addition that admits any depth**. A feasible extension restricts to an old policy, so the chosen depth cannot exceed its depth. If strictly smaller, each added hit source matched an old observation with at least one upcoming event. Truncating that match reveals an old transition with the same encoded hit. Thus even at depth zero any old policy will cover those hits. At equal depths, keep the extension policy.

At a positive old minimum the hit-source check alone decides acceptance. Any old policy at the selected depth works unchanged on every accepted extension. A union of arbitrary added families works exactly when each family works against the same old corpus.

At zero there may be no common policy. Acquire 0 and 1, with space for one entry. Extend the trace with a final hit on 0 or a final hit on 1. Each separate case succeeds at zero, while their union fails at every depth. The evaluations give 0, true, true, false. See HISTORYVIEWBATCH.md for the general bound.

```sh
python3.13 -B research/lean/library.py check Cache.ViewFirst.fails
python3.13 -B research/lean/historyviewfirst_controls.py
```
