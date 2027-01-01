# One resident policy across preview depths

```lean
import ViewSharedCases
open Cache Cache.ViewShared
#check ViewShared.common
#check ViewShared.exactSwitch
#check ViewShared.adaptive
#check ViewShared.fixed
#check ViewShared.scheduled
#check ViewShared.impossible
#eval sample gradual
#eval sample cutOff
```

Use HISTORYVIEWINTERVAL.md with full encoded views. Take the least feasible depth i. Compile a resident policy there and apply it to any label after taking only the first i events of its preview. Keep the reset test at the actual depth. This single function works at every feasible fixed depth for the same two corpora, encoder, capacity and old witness trace. The finite function joint defaults to depth zero when none works. In that case it succeeds nowhere.

Now let a schedule choose a depth at each cut. Suppose all chosen depths are at least i. For this lifted policy there are exactly two checks.

1. Every marked source has an old view at its chosen depth.
2. Whenever an unseen view leads to a seen one, the destination list can be obtained from empty on that event alone.

Other transitions either reuse the original policy at i or discard all keys. The first check follows when each chosen depth is globally feasible as a fixed depth. The second follows if the depth drops by at most one per event. In that case a seen target determines a seen source by restoring the event just taken. The schedule may increase by any amount. These are sufficient conditions. A particular faster drop can still work. The theorem does not implement a causal mechanism for choosing depths.

For the old trace acquire 0, error, hit 0, add the same trace stopping after the error. Every fixed depth succeeds at capacity one. Preview depths 2, 1, 0 keep the key on the shorter trace. Depths 2, 2, 0 reset to an old start after the acquisition. The error cannot restore a lost key, yet the next label also occurs just before the old hit. No policy at any capacity works for that abrupt schedule. The two evaluations return [[0],[0]] and [[],[0]].

```sh
python3.13 -B research/lean/library.py check Cache.ViewShared.switchCases
python3.13 -B research/lean/historyviewshared_controls.py
```

All hit flags, schedules and capacities here are part of the model. The disposable CLI tests supply ordered IDs.
