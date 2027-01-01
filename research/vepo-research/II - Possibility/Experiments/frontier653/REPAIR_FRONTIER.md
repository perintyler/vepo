# Exact source repair tradeoffs

Run from the Slot with the source revisions and offline parser dependencies available.

```sh
python3.13 -B research/possibility/source_frontier.py > "$TMPDIR/frontier.json"
python3.13 -B research/possibility/source_frontier.py --model "$TMPDIR/frontier.json"
python3.13 -B -m unittest discover -s research/possibility -p test_repair_frontier.py
```

The command uses the same grounded, existential Rust model as [source repair](SOURCE_REPAIR.md). The checked fixture identifies the mapping, one failing input and lower-bound witnesses. The optional model supplies mapping and active integer IDs, also accepted from repair_sources.py. The command reconstructs both revisions, verifies the sparse query certificate, and checks every selected image by inversion, syntax, occurrence, caller and provider audits. No generated mixed program is executed. This model does not imply successful compilation or exact name resolution.

## Quantities

The solver retains the truth of every caller conjunction and minimizes three quantities simultaneously.

* Count every toggled Boolean variable including any gate.
* Count distinct paths carrying a changed labelled occurrence.
* Sum byte lengths of those occurrences, charging additions and removals separately.

The latter two measures describe the labelled chunk representation. Identical text can appear at different occurrences. The command also reports changed paths by direct comparison of realized file maps. Distinct hidden masks can encode equal bytes. The default example preserves 272 caller labels. Edit 2006 changes two paths for 1080 bytes and loses the attached candidate file. Edits 2005 and 2007 change one path for 1081 bytes. Both are nondominated.

## Library

Construct `repair_frontier.Frontier(rows, guards, callers, chunks)`. Rows and additional guards are CNF clauses over signed integers. Positive variable IDs are strictly smaller than `price_pruning.TRUE`, the distinguished true literal. Callers map IDs to conjunctions. Chunks are triples of hashable path, literal conjunction and nonnegative integer length. Every entry has its own identity.

Given a **promised old model** satisfying rows, supply a dictionary of Boolean values for the indicated coordinates. The sparse readers check required bits. Validating whether the partial values extend to an old model is outside their contract. The source command validates the full input.

* `prices(x)` needs `support` and returns a dictionary keyed by cost triple.
* `masks(x)` needs `mask_support` and returns choices across all triples.
* A choices object has an exact integer `count` and `select(rank)` returning a frozen set of toggled IDs. Ranks start at zero in construction order. An empty answer means infeasible. OverflowError means an incomplete computation.

## Why coverage holds

After propagating hard units, join variables by clause and conjunction incidence. A component with no guards stays unchanged, saving every unnecessary toggle. Distinct components can still share paths.

Within each affected component, partition old models by the exact failed guards. Every feasible edit contains a minimal hit of those failures. Propagate old and final forced values separately. Every pair forced opposite belongs to the mandatory mask. A feasible repair extending the mask must retain every occurrence deactivated by that mask, in the sense that it stays off. For a proper extension to be nondominated it must therefore resolve a failed hard clause, undo a newly active caller or undo a newly active chunk. Otherwise the mask itself is feasible and uses fewer toggles with no extra paths or bytes. A lost caller has a permanently falsified factor, precluding that extension. Condition old facts on each possible cause and final facts on each possible resolving literal. Every branch forces another toggle. Unit refutations discard impossible conditions only.

A mask certified feasible over the entire old region gives an upper bound on all three costs. Compare to the forced lower bound of each extension class. Compare private paths by count and shared paths by inclusion. The latter can become equality after union with other components. A weak improvement eliminates proper extensions via the strictly smaller toggle count. Dropping even the mandatory mask requires strict improvement outside the shared path set.

For each retained mask remove redundant forbidden conjunctions sequentially. Price only under feasibility. A touched occurrence can be active at most once across the endpoints. The residual terms therefore add up to its exact change cost. For mask-only queries the compiler can omit prices when component paths are disjoint, at most one component has multiple candidates, and interval bounds prove every candidate pair incomparable. Otherwise it uses the priced readout.

In the query network charge each path once when its last potential component is processed. Keep the changed subset of still-open paths on the boundary. For equal boundary subsets future additions agree. Discard strictly dominated triples and merge ties with exact incoming counts. Each path through this diagram encodes a unique edit because component masks are distinct and their variable sets disjoint. Subtract preceding arc counts to select a rank. Width can grow exponentially in open path identities. Within a boundary subset only the smallest byte sum can survive for each pair of toggle and path counts. Local compilation can also be exponential and currently allows ten guards per coupled component.

## Information certificate

On the pinned 1699-variable model, 17 raw bits suffice with costs and nine suffice for masks. Both bounds are necessary even for deterministic adaptive readers in the worst case. The fixture supplies an anchor, encoded with variable i in bit i, and disjoint blocks. The command checks the anchor and every single block neighbor for feasibility and compares answers. A reader at the anchor must inspect at least one bit of each block changing the answer, or it follows the same transcript on the neighbor. These bounds concern retrieval after compilation. Reading source files, constructing the theory, validating inputs and materializing repairs require additional work.

Related methods include [minimal hitting sets](https://cse.sc.edu/~mgv/csce580f11/gradPres/reiter-diagnosis.pdf), [multiobjective networks](https://arxiv.org/abs/1802.08637), [independent supports](https://www.cs.toronto.edu/~meel/Papers/iccad22.pdf) and [block sensitivity](https://theory.cs.princeton.edu/complexity/dectreechap.pdf).
