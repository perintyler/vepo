# Adding a cold trace can invalidate a policy

```lean
import SingletonTraceCases
open Cache Cache.SingletonTrace
#eval statuses SingletonTrace.left
#eval statuses SingletonTrace.right
#check SingletonTrace.law
#check SingletonTrace.sameBudgets
#check SingletonTrace.preserves
#check SingletonTrace.test
```

A policy assigns one resident list to each observation label at a cut, including the terminal cut. All trace starts must be empty. Consider adding arbitrary **separate one-event traces** with the hit flag false. Fix the key map and the labeling function. Compute the keys forced at each label by the original traces. A hit forces its key at its source. A forced key propagates backward over a transition that cannot supply it.

| Label on a new trace | Required condition on the old forced keys |
| --- | --- |
| Start | Empty |
| End after success | Subset of the singleton containing the acquired key |
| End after error | Empty |

At every capacity the extension admits a policy exactly when the old language admits one and every new trace meets these conditions. This covers simultaneous additions, shared labels and noninjective keys. Under the conditions the forced-key sets remain identical. A failed condition rules out every capacity. If the original language is infeasible everywhere, equality of the feasible capacity sets is automatic.

The old trace acquires 0 and then hits 0. The examples test it alone, then add a singleton success at 0, a success at 1 or an error. With remaining length as the label, the new start conflicts with the hit. With elapsed length the new endpoint conflicts unless it supplies 0. The resulting rows are [true,false,false,false] and [true,true,false,false].

For directed policy preservation a failed source condition makes the comparison vacuous. Otherwise the original comparison is required, and so is the destination condition whenever the old source admits a policy at any capacity. These guarantees concern feasibility. A particular old policy may retain optional keys that prevent its reuse.

```sh
python3.13 -B research/lean/library.py check Cache.SingletonTrace.casesLaw
python3.13 -B research/lean/historycoldguard_controls.py
```
