# Universal transfer for arbitrary key maps

```lean
import ViewMergeLaw
open Cache Cache.ViewMerge
#check ViewMerge.law
#check ViewMerge.strict
#check ViewMerge.independent
#print ViewMerge.Rule
#print ViewMerge.Limited
#print ViewBundle.Short
```

Fix the permitted hit inputs, two key functions and two cache budgets. Acquisitions may use any input. Each workload has an original collection with a witnessed start, a batch of added traces and one policy shared by all traces. That policy sees the full encoded past and up to d future events. Unknown views use the original start as a fallback.

For a finite domain the following checks decide whether **every** passing workload transfers.

* If no permitted input fits by itself at source, transfer holds. No hit can occur in a feasible workload.
* If any source key splits, transfer fails. Use the three-event witness in HISTORYVIEWSPLIT.md, even if both split inputs are outside the permitted set.
* If both maps have the same equality classes, check each source-feasible set of permitted hits against the target, as in HISTORYVIEWBUNDLE.md.
* Otherwise two distinct source keys merge. Collect the target keys of all permitted inputs that fit individually at source. The entire collection must fit the target. Count a target key only once. It suffices to test distinct lists through one more than the target slot count.

Why does a merge change the capacity test? Two merged inputs can signal which hit follows. For n requested inputs, make a tag of n acquisitions with one of the two signals at the selected position and the other elsewhere. Then acquire all n inputs in the same order on every path. Keep the paths as original traces and add copies ending in the selected hit. The source can read the tag and keep only that key. All tags look the same at the target, which must keep the full set. Each added path has 2n + 1 events.

Universal transfer has the same answer whether testing source depth zero against any target depth, allowing both depths to vary, or preserving each depth. It is independent of the error type. These equivalences quantify over all workloads. Individual workloads can behave differently. Neither equal physical representations nor reuse of the original policy is required.

The controls test small capacities, error-free witnesses and graph comparisons using projected lexical order. This theorem concerns cache feasibility. Correct application-level decoding and correspondence to a native policy still require separate evidence.

```sh
python3.13 -B research/lean/library.py check Cache.ViewMerge.law
python3.13 -B research/lean/historyviewuniversal_controls.py
```
