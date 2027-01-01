# When does one more comparison help?

```lean
import ViewRefineCases
open Envelope.HistoryMenuChange Cache
#check ViewRefine.oldPolicy
#check ViewRefine.law
#check ViewRefine.positive
#check ViewRefine.zero
#check ViewRefine.earlier
#check split
#check signal
#eval scanBoth coarse
#eval scanBoth fineMenu
```

Start with a feasible batch and a fixed preview depth. A fine view must recover the old encoded prefix and preview. For example, dropping a new comparison from every event suffices. Preserve each coarse equality between a hit and any acquisition in its class. Allow at least the old entry and byte counts, and charge no more for any hit key.

Under those conditions on the union of original and added traces, check every marked source in the fine index of original views. This single check is necessary and sufficient for the fine batch at that depth. At zero it also decides whether any depth works. At positive depth, recovery and capacity conditions including the equality requirement need only hold on the original traces. The index check still covers every hit. The fallback is the initial view of an original trace. HISTORYVIEWFIRST.md explains why that matters.

The examples add [2,5] to two legal words. Both menus identify hit patterns 0 and 1 against all four patterns. With one unit slot and a recognition allowance of four, the two menus disagree over patterns 2 and 3.

* Acquire 0 and 2, then hit 0. Adding a path that substitutes 3 for 2 loses support under the larger menu. Every depth fails.
* Acquire 0 and 1, then either acquire 2 and hit 0 or acquire 3 and hit 1. The larger menu lowers the minimum original depth from two to one. Append one acquisition to the first path as an extra trace. Depth two now sees an unfamiliar suffix at that hit. Only the larger menu can serve this batch, at depth one.

The controls compare raw winner equality with encoded equality on a graph model, including a run ordered by disposable Vepo IDs. They do not exercise a native cache.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryMenuChange.signal
python3.13 -B research/lean/historyviewrefine_controls.py
```
