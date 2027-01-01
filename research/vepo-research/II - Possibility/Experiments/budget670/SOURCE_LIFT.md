# Ground a source model within edit budgets

Run from the private Vepo Slot with the local dependencies in [source repair](SOURCE_REPAIR.md). These examples use the included model.

```sh
python3.13 -B research/possibility/source_lift.py --max-paths 11 --max-flips 16
python3.13 -B research/possibility/source_lift.py --max-paths 12 --max-flips 16
python3.13 -B -m unittest discover -s research/possibility -p test_source_lift.py
```

The command reconstructs the pinned Rust snapshots 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b and d6036f206787580a4b0f6d8548b43e1579589ecf. To use another assignment pass `--model input.json` with a `mapping` digest and a list of distinct true physical IDs in `active`, including reachability gates. All other IDs are false. The digest binds the [law index](LAW_INDEX.md) coordinates. Input must satisfy the lexical and seam rules. A previous optimal output is itself a valid input.

The answer satisfies every additional grounding clause while keeping exactly the same active and inactive callers. The solver minimizes changed labelled bytes, breaking ties by changed paths and then physical flips, within any combination of `--max-bytes`, `--max-paths` and `--max-flips`. Each JSON cost is ordered **paths, bytes, flips**. Activity changes charge the whole labelled occurrence length. A changed file contributes one path even when many chunks change. This byte objective differs from patch size. The source builder verifies that selected nonempty occurrences uniquely determine and can be recovered from each stream. The final audit compares changed paths against actual attached files, reparses the full result and checks provider paths. It makes no build or behavioral guarantee.

The full frontier includes every nondominated cost even outside the requested budget. Each count is the number of distinct physical masks at that price. Use zero-based `--rank` among masks at the winning price. Branches visit inclusion first, independent components start at the smallest ID, and earlier components vary fastest in their product. Set caps equal to any frontier triple to retrieve that point. The response distinguishes invalid inputs and ranks, infeasibility under the caps and unknown on work overflow. The selected output includes `active`, `before`, `flips`, source fingerprints and changed paths.

## Why hard budgets matter

The example violates 18 grounding clauses and keeps 196 of 617 callers active. The first command returns (11, 2092, 16), the second (12, 2085, 16). Neither can minimize a strictly positive linear combination of the three prices. Taking one third of (11, 2188, 14) and two thirds of (11, 1960, 17) gives (11, 2036, 16), strictly cheaper in bytes than either target. At least one actual endpoint therefore has lower weighted cost. The interpolated triple is infeasible.

The `weights` field gives one strictly positive integer normal if the cost minimizes a weighted sum, allowing ties. Otherwise it is null. Intersect the weight simplex with all pairwise preference inequalities. Every vertex has two independent active boundaries within the simplex plane. Summing feasible vertex rays gives a positive normal exactly when each coordinate is positive somewhere on this compact polytope.

## How it works

Translate the full theory to flips relative to the input. Require each active caller conjunction and forbid each inactive one. A changed occurrence forces its cost flag and that flag forces the path flag. Unnecessary flags are dominated, so each optimal physical mask has unique flags.

Start with no reachable flips. When all negatively occurring variables in a clause are reachable, add every positive one. Clearing all unreachable bits satisfies clauses with any outside negative literal and preserves all other clauses. Each true variable incurs a positive cost in some coordinate, so this cannot remove a nondominated answer. Repeat after branching and unit propagation. Split independent incidence components and combine nondominated tables by adding cost vectors. Products multiply counts. Disjoint alternatives at equal prices sum their counts. Upper budgets preserve dominators, so filtering the frontier is sufficient. Worst-case front and search sizes can still be exponential. The tests include a product of 120 independent pairs with 2^120 tied repairs.
