# Adding hit demands to the old graph

```lean
import ViewLoopCases
open Cache Cache.ViewLoop Cache.ViewIndex
#eval Compile.policy previous (ViewReset.old id 0 clock) id 1
#eval resident previous records id 0 clock 0 1
#check ViewLoop.exactRule
#check ViewLoop.law
#check ViewLoop.witness
#check ViewLoop.needsChange
```

Start from HISTORYVIEWINDEX.md. Keep the old initial labels and old graph. For each new marked edge under the reset labeling, add a self-loop at its source carrying the same encoded event. A loop requires the hit and permits keeping the entire list. A marked error is still impossible.

Why can we drop the other constraints? A previously observed successor determines an old predecessor and encoded transition. An unseen successor uses a witnessed old start label, so its list is empty. That same empty list also handles unseen starts. Thus every old policy already satisfies the start and update constraints of the added traces. Only the hit requirements remain.

The two graphs admit exactly the same implementations at every depth, including zero. The executable test returns the same Boolean as direct compilation, and its resident function supplies a policy when successful. The code constructs added edges before filtering. No speedup is claimed.

For a single acquisition of 0, the least policy at elapsed length one is empty. Adding a trace that then hits 0 changes this list to [0]. Using one common label instead forces it empty even after acquisition, so no policy works.

```sh
python3.13 -B research/lean/library.py check Cache.ViewLoop.needsChange
python3.13 -B research/lean/historyviewloops_controls.py
```
