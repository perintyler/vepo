# Can a finer key preserve every feasible batch?

```lean
import ViewSplitLaw
open Cache.ViewSplit
#check roomLaw
#check someRoom
#check coarsen
#check serves
#check forces
#check obstruction
#check law
#check anyLaw
#eval path Unit 0 2 |>.map (fun x => (x.1.toOption,x.2))
```

Use the full encoded history, a fixed prefix of the remaining events, and a reset to an original start for unknown views. Choose a set T of inputs that may be requested as hits. Acquisitions are unrestricted.

If one permitted hit a fits the original budget by itself, **any split of an old key can destroy feasibility**. Pick i and j with the same old key and distinct new keys. Try these singleton workloads.

| Workload | First event | Second event | Third event |
|---|---|---|---|
| Original | acquire a | acquire i | hit a |
| Added | acquire a | acquire j | hit a |

Keeping a works at every old depth. Under the new key the two-event past of the added hit cannot occur in the original workload. More bytes, more slots and a different preview depth cannot fix this. The split can involve two inputs outside T. If no allowed singleton fits, feasible workloads have no hits.

For a refinement with weakly larger entry and byte capacity and no higher weight on permitted singleton-affordable hits, this test is exact. With an affordable hit, universal transfer requires preserving **all** old key equalities. It also suffices. The theorem covers preserving every depth, allowing a new depth for a fixed source depth, and asking only about existence of some depth. See HISTORYVIEWREFINE.md for the different conclusion on an individual batch.

There is a useful separate test for coarsening. Retain all previously acquired keys from a set covering the actual hits. If this fits at every original prefix, feasibility is equivalent to prior supply of each marked key and presence of every marked source in the index. Marked errors always fail. For some-depth feasibility check depth zero. This room condition suffices for transfer to coarser keys. A feasible policy may also use less space.

The controls enumerate small examples. One projects disposable Vepo ID ranks into a modeled graph. They give no evidence about native cache execution.

```sh
python3.13 -B research/lean/library.py check Cache.ViewSplit.anyLaw
python3.13 -B research/lean/historyviewsplit_controls.py
```
