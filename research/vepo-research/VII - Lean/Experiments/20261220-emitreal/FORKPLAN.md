# Run an optimal ranked fork plan

The launcher in `Envelope.ForkPlan` returns a worst-case trial count and a decision tree. It uses the exact [depth calculation](DEPTH.md) to choose a question whose two possible answers both reduce the remaining depth. Each question is an executable packet with parent rows, two tip IDs and one old target.

```lean
import PlanLaunch
open Envelope.ForkPlan
#eval (launch [1,4] 5 [0,2,3,5] 2 20).map Prod.fst
#eval (launch [1,4] 5 [2,2] 2 20).isNone
#eval do
  let (i,log) := inspectPlan [1,4] 5 [0,2,3,5] 2 20 3 [true,false,true]
  IO.println i
  for (p,b) in log do
    IO.println (p.inputs,p.target,b)
```

The first call returns a budget of five. The second rejects a duplicate world label. The simulator knows the world is 3 and erases the first and third attempts. It returns 3 after the following five trials.

| Tip IDs | Asked target | Reply |
|---|---:|---|
| 20, 25 | 1 | erased |
| 27, 32 | 1 | yes |
| 34, 39 | 4 | erased |
| 41, 46 | 4 | no |
| 48, 54 | 2 | no |

## Calling the launcher

Pass `launch ids B xs e T` the visible IDs, old rank cutoff, candidate world labels, erasure allowance and earliest fresh rank. Use a common rank order. It returns none unless the following conditions hold.

* There are at least two distinct visible IDs, all below B. A visible ID may appear more than once.
* The candidate list is nonempty and has no duplicates. Every label is at most B and outside the visible IDs.

The graph model is a separate assumption. In world i below B all visible vertices point directly to the same terminal i. In world B the graph is edgeless. Candidate worlds may be omitted if the actual world is still listed. The launcher checks lists. It has no graph argument to check.

On success, follow the returned `Transcript.Tree`. At an ask node use the packet independently on the original graph. Return `some true` if the old target wins and `some false` otherwise, including when that target is absent. Return `none` for a marked erasure. Follow the associated child. At a stop node read the world label. Each attempt occupies at most seven new rows. The next block starts seven ranks later, including after an erasure.

`inspectPlan` simulates this protocol given a world and a Boolean mask. True means erased, with all attempts after the mask treated as successful. This helper assumes the domain, listed world and mask bound. Excess losses or wrong answers can yield an incorrect label. The fixture is a correspondence check on modeled data, with no native mutation or Rust guarantee.

## Proof map

| Declaration | What it checks |
|---|---|
| viable and reduced | A useful question exists whenever two or more candidates remain, and the selected question reduces both budgets. |
| range and answer | Stable requests fit the fresh block and agree with the ideal column for every allowed policy. |
| emitted, rows, printedLaw and check | The printed parent lists match the extension, the tips survive filtering, and the graph verifier returns the correct bit. |
| runLaw and inspectLaw | Under the global erasure allowance all listed worlds decode correctly within budget. Trace blocks are disjoint along a branch. |
| faithful, minimum and contract | Every safe packet tree in this format translates to stable questions. The launched tree attains the least possible budget. |

Safety covers even unused branches. Identification covers the specified correct or marked replies. Alternative branches may reuse offsets. The simulator uses `WalkLayers.verify`, whose internally generated tables always validate. The wrapper's false default does not give an error policy for externally supplied tables.

```sh
python3.13 -B research/lean/forkplan_controls.py
python3.13 -B research/lean/library.py check Envelope.ForkPlan.contract
```

The first command audits the proof closure and runs the five controls. The second can independently replay the closure.
