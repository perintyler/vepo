# Extending a label assignment to new observations

```lean
import ViewResetZero
open Cache Cache.ViewReset
#check ViewReset.original
#check ViewReset.range
#check ViewReset.bypass
#check ViewReset.law
#check ViewReset.knownHit
#check ViewReset.oldOK
#check ViewReset.clash
#eval Compile.test [[a0]] (old id 0 blur) id SingletonTrace.enough
#eval Compile.test [[a0],[a0,a1]] (old id 0 blur) id SingletonTrace.enough
```

Suppose the observer assigns a label to the full encoded prefix and at most d upcoming encoded events. The encoding keeps hit flags and failures. The old language is nonempty. Keep all the old labels on all previously observed views. Select an actual old initial label. Assign it to every unseen view. The assignment uses no extra labels and the same lookahead. It can change the observer's behavior outside the old corpus.

Every old policy remains valid when the new traces have no hits, at any depth. In fact the feasible policy assignments are identical. An observed successor determines its immediate predecessor and the encoded event. A transition to a previously observed view therefore reuses an old transition. At an unseen view the policy has an empty resident list and can discard all keys. The initial label must come from a real old start to guarantee emptiness.

For d ≥ 1 the same policy survives **exactly when** every new hit source is an old view. Its preview already contains the encoded hit, so an old source guarantees the resident key. An unseen source would have an empty list.

At d = 0, take one acquisition of 0 and give all views a single label. Append a new trace acquiring 0 and then hitting it. The prefix before the hit is an old view. The common label is forced empty at the start, so no capacity works. The two evaluations return true and false.

The general result uses a mathematical membership test on an arbitrary language. The direct example uses a constant label, where resetting has no effect.

```sh
python3.13 -B research/lean/library.py check Cache.ViewReset.clash
python3.13 -B research/lean/historycoldreset_controls.py
```
