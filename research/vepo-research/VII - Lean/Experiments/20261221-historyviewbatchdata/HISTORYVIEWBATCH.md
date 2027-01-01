# How many added traces can witness a failure?

```lean
import ViewBatchSharp
open Cache Cache.ViewBatch Cache.ViewFirst
#check ViewBatch.batch
#check ViewBatch.fixed
#check ViewBatch.failure
#check ViewBatch.sharp
#eval [0,1,2,3].map fun m =>
  testAny [road 2] ((List.range m).map fun i => road 2 ++ [request i]) id (road 2) (room 2)
```

With an entry budget r, every failed batch has a failed sub-batch of at most **r + 1 added traces**. Include the empty batch, since the old corpus itself may fail. The result covers infinite families, repeated traces, arbitrary natural key weights, byte limits, encoding collisions and acquisition errors.

At a fixed depth use a witnessed old initial label for reset. The old label map may compress views. By HISTORYVIEWLOOPS.md each addition contributes only hit demands on self-loops. A backward proof forcing a particular key needs at most one addition. The hit may come from one added trace. A later step in that proof along an added loop can be dropped since it does not change the label.

An error marked as a hit or a key forced at a start needs at most one addition. If too many keys are forced at one label, pick r + 1 distinct ones. Otherwise all forced keys there number at most r and their combined weight is the remaining test. Each key needs at most one trace.

With full views and a fixed old witness trace, the bound still holds when every sub-batch may choose its own depth. HISTORYVIEWFIRST.md supplies a single depth for all feasible additions.

For any r, take unit weights and both budgets r. The old trace acquires r + 1 distinct keys. Add one copy ending with a hit for each of the keys. Any r additions work at zero by keeping their requested keys. All r + 1 would need to be present at the same cut. No other depth rescues that batch. The evaluation for two entries gives true, true, true, false. This proves a sharp universal bound. A positive old minimum already gives a singleton test.

```sh
python3.13 -B research/lean/library.py check Cache.ViewBatch.sharp
python3.13 -B research/lean/historyviewbatch_controls.py
```

The tests use synthetic hit requirements and include ordered keys from a disposable Vepo fixture.
