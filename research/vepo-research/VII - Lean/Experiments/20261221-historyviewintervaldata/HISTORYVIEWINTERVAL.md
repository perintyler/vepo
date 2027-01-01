# Which preview depths work?

```lean
import ViewIntervalCases
open Cache Cache.ViewInterval Cache.ViewReset Cache.ViewLoop Cache.ViewIndex
#check ViewInterval.characterization
#check ViewInterval.interval
#check ViewInterval.stabilize
#check ViewInterval.law
#eval depths records longer id [a0,a1] SingletonTrace.enough
#eval depths records [] id [a0,a1] SingletonTrace.enough
#eval depths previous [[a1]] id [a0] SingletonTrace.enough
#eval [0,1,2].map fun d => Compile.test longer (old id d mergeOne) id SingletonTrace.enough
```

Fix an old corpus with a witness trace w, an encoder, a capacity and an added corpus. Label each cut by its full encoded past and the next d encoded events. If this view was absent from the old corpus at depth d, use the initial view of w at that depth. See HISTORYVIEWLOOPS.md.

Successful depths form an interval, possibly empty or unbounded. A deeper preview lets an old policy recover its earlier input by truncation. Meanwhile a hit source that matches an old view at a deeper depth also matches it at every shallower depth. At positive depth these two conditions decide feasibility. For a candidate middle depth of zero the left endpoint must itself be zero.

Even with arbitrary depth-dependent relabeling, **every extension** has gap-free feasible depths exactly when the original problem does. The unchanged corpus is among the extensions. The last evaluation shows why the qualification matters. A fixed compression merging all cuts with exactly one upcoming event into label zero yields true, false, true at depths 0, 1, 2.

For full views use the longest old trace length m. Every depth d gives the same answer as min(d,m). At a successful hit there is at least one preceding event. Its matching old suffix therefore has length strictly less than m. Seeing m events reveals the entire matching suffix, even if the added traces have no length bound. At m = 0 any hit violates either that past requirement or support.

The finite scan includes 0 and m. With w a member of the old list, [0,1] for m = 2 means exactly those two depths. The second result [0,1,2] includes the cutoff and thus every larger depth. The third result [] rules out all depths. These are existential policy decisions. See HISTORYVIEWSHARED.md for a single policy that attains them.

```sh
python3.13 -B research/lean/library.py check Cache.ViewInterval.gap
python3.13 -B research/lean/historyviewinterval_controls.py
```
