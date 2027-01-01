# A small explanation when no depth works

```lean
import ViewCoreCases
open Cache Cache.ViewCore Cache.ViewFirst Cache.ViewReset
#check ViewCore.passed
#check ViewCore.positive
#check ViewCore.negative
#check ViewCore.emptyResult
#eval sizeOfCore [extra 0,extra 0]
#eval sizeOfCore [[a1],extra 0,extra 1]
#eval sizeOfCore [extra 0,extra 1,[a1]]
```

Use HISTORYVIEWFIRST.md with an old trace w in the original list. ViewCore.diagnose returns one of three outcomes.

| Outcome | Meaning |
| --- | --- |
| none | The full extension works. Use ViewShared.joint with ViewFirst.chooseDepth. |
| some [] | The old corpus has no feasible depth. |
| some nonempty | The returned additions already cause failure at every depth. Every proper subset of their trace values works. |

After testing the full input, on failure consider each added trace in order. Drop it if the remaining input still fails. Otherwise every further subset missing it must pass. This yields an ordered sublist with no duplicate values. The bound in HISTORYVIEWBATCH.md applies because no proper subset still fails. No decidable equality of unencoded acquisitions is required.

The modeled deletion pass makes one Boolean probe per added occurrence. Each probe can itself require many operations. The initial full-input test is separate.

The evaluations report optional sizes. Repeating one demand works. Putting an impossible cold hit first discards that hit in favor of a two-demand conflict. Putting it last leaves the single hit. The procedure guarantees inclusion minimality. Its output can depend on order and have more members than another explanation.

```sh
python3.13 -B research/lean/library.py check Cache.ViewCore.order
python3.13 -B research/lean/historyviewcore_controls.py
```
