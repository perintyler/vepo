# Recognize an entire repair frontier

Run from the repository root with the same prerequisites as [Source lift](SOURCE_LIFT.md).

```sh
python3.13 -B research/possibility/source_policy.py --compare
python3.13 -B research/possibility/source_policy.py --cube-rank 0 --choice 4
python3.13 -B research/possibility/source_policy.py --model research/possibility/lift_example.json
```

The first command selects the last of **2^515 distinct input maps** in a certified cube and checks the result against a fresh optimization. The example has 515 free physical switches, each readable through a different labelled occurrence. Every input in the cube offers the same six priced edits. Each pair of input rank and choice produces a distinct output map. The cube is a subset of the recognized region. Its size gives a lower bound on coverage.

| Choice | Paths | Changed labelled bytes | Physical flips |
|---|---:|---:|---:|
| 0 | 10 | 2195 | 14 |
| 1 | 11 | 1960 | 17 |
| 2 | 11 | 2092 | 16 |
| 3 | 11 | 2188 | 14 |
| 4 | 12 | 1953 | 17 |
| 5 | 12 | 2085 | 16 |

The default choice is 2. Use `--model` with the physical JSON format from Source lift to check any input under the pinned mapping. The top-level `active` list in a successful result describes the output. Use `before` as the active list to reproduce the input. A different frontier may still admit a useful repair. Use Source lift for a new search in that case. This model recognizes masks on the exact input switches including gates, so two hidden assignments producing the same files may have different answers.

## What the certificate proves

The command rebuilds the model from Git revisions `6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b` and `d6036f206787580a4b0f6d8548b43e1579589ecf`. It checks the physical anchor and certificate against the mapping. Both the source switches and the cost and observation formulas matter. The resulting CNF recognizes exactly the lexical and seam inputs with this entire priced Pareto frontier, including all ties.

1. Solve at the anchor. A scope retains every fully contained hard clause, caller equality and cost occurrence. Still charge every flip. Recompute all efficient masks and prices for each of the 36 listed scopes. Require exact equality with the original solution. If an input agrees with the anchor on one scope, the relaxed solution transfers. Every mask outside that relaxed frontier is either infeasible or strictly dominated by one of its members. Restoring omitted requirements can only remove masks or increase their prices. Check final feasibility and the before and after activity of each touched occurrence so that every frontier member keeps its price.
2. For necessity, each flip in an efficient mask must resist individual deletion. Undoing it must violate some hard row, break a caller equality or introduce a new charged change. A newly different conjunction must be true after that deletion and touch another flip. Propagate these disjunctions of possible causes, also testing negations of the required activity clauses. Close remaining cases by proving a reference mask would then charge too many bytes. This establishes the directed activities from priced optimality.
3. Convert agreement on at least one listed scope to clauses, by excluding maximal failed agreement sets. Partition nonmembers by their first failed clause. Each remaining case must contradict unit propagation or have a checked outsider mask. Its feasible upper price cannot be strictly dominated by any listed repair. Thus either the outsider or an efficient dominator adds a mask. Together these checks certify both directions without trusting the search that proposed the scopes or outside witnesses.

A subcube retains one fixed true literal per nontrivial clause. Its private observations avoid every repair mask. Other observations have a fixed signature distinguishing the six repairs. `VisibleCube.inverse` checks an output occurrence vector and returns the unique pair of rank and choice. The pinned stream checks relate these vectors to attached source maps.

## Scope and cost

For repeated tests keep the checked `Policy` object and call `matches` on each assignment. Compilation for this instance uses 1995 residual search states across the anchor and certificates. The direct solver at the last rank uses 51. Membership after compilation needs a Boolean model check against 4134 rows. The JSON separates proof, optional direct solve and source audit counters. Work units differ. There is no measured runtime claim.

The analysis can encounter exponential numbers of scope alternatives, residuals or Pareto ties. The verifier bounds optional agreement bits at 14, listed scopes at 512 and explicit masks per solve at 512. It can fail to certify other examples. The selected composition goes through the same materialization, path, inversion, parsing and provider checks as Source lift. This is a statement about the pinned static model. It gives no guarantee that a mixed program compiles or behaves correctly.
