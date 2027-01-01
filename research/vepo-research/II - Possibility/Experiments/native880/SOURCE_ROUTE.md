# Select a balanced source image on an optimal route

From the Slot root with the pinned offline grammar packages available, run

```sh
CARGO_BUILD_JOBS=1 python3.13 -B research/possibility/source_route.py
python3.13 -B -m unittest discover -s research/possibility -p test_source_route.py
```

Use `--revisions OLDER NEWER` with two full IDs or keep the default Git pair
`70b281676775c0da461cb3fb926d25bfb08cf0ba` and
`d1d842d09b8d96d259c53bb8850b6d67fad241c5`.
Use `--rank K` for a zero-based address. The default is volume divided by two, rounded down.
The command reads the two Rust projections, builds a local reader and prints JSON.
It does not check out any intermediate revision or execute its code.

## Meaning of a result

Every boundary satisfies the source model, seam guards and modeled provider requirements.
Only the two donor occurrence vectors are given. Hidden donor bits are inferred.
First minimize total physical switch flips, then the largest simultaneous batch.
A balanced boundary is at floor or ceiling of half the total flips.
Count distinct active chunk vectors at such boundaries across all optimal routes.
Order these Boolean vectors by chunk index, absent before present.
The output contains the full volume, rank, active indices, physical true indices
at both ends and the selected boundary, ordered batches of toggled indices, and
the number of completed batches at the selected boundary (`split`).
The mapping digest binds the coordinate system. `lo` and `hi` are the entire
attainable distance interval for that observation. `target` is the first balanced
distance in it.

The default returns 35793220742682315 distinct choices. The middle one occurs
at distances 41 and 42. Its selected route crosses it at 42 flips, after 40
batches. Total flips 85, peak 3. There is no minimum-batch-count claim.
An empty band is possible even on a feasible route. Unknown means a proof
condition or resource guard failed. Invalid inputs or failed independent
checks can raise errors.

## Why the selection works

1. Condition the constraints on each observation. Opposite forced bits give
   a Hamming lower bound. At equality, substituting precisely those sign flips
   in the second formula leaves one common model to find. Require a unique
   solution by propagation. Any equivalence class forced to change by those
   bits under the unconditional formula must move together.
2. Pin every unchanged coordinate, collapse signed implications, and orient
   changing groups from zero to one. In each residual clause some arriving group
   must move by the time the last retiring group moves. Include every possible
   arrival-to-retirement arc. For each leg through a given cut, group a witness
   schedule by strongly connected component in topological order. A witnessing
   pair in different components on one leg becomes strictly ordered, other pairs
   retain their order, and splitting batches cannot increase peak.
3. Before the cut only clauses with all retirements internal and at least one
   internal arrival need local scheduling. External arrivals already selected at
   the cut discharge them. Other clauses stay satisfied by exterior retirements
   or are covered by static validity at the cut. Reverse and complement for
   the second leg. Exact subset reachability yields exclusions for every
   unreachable local cut under each relevant exterior pattern. Keep static
   clauses too. Components fitting one batch need no table.
   For c internal groups and e exterior conditions, at most 2^e times 3^c
   subset transitions suffice. Refuse c above 12 or c+e above 16 on heavy components.
4. Fix the occurrence vector. In the reduced distance formula require at most
   two hidden literals per clause and an acyclic union of their binary
   implications. Flip differing target literals in reverse topological order.
   The consequent of each triggered implication holds already, and units
   cannot change. Require absolute net degree change at most one per class.
   Thus each vector admits an interval of distances. This connectivity proof
   concerns the set of feasible cuts, independently of the selected route.
5. Count vectors with forward minimum at most the upper endpoint of the band,
   add those with reverse minimum at most the reflected lower endpoint and
   subtract the total. An interval cannot miss on both sides. Condition the
   two labelled circuits as rank decisions accumulate. Recompute only affected
   signatures including offsets. Arithmetic can be shared between differently
   labelled proofs. Elimination width, response diversity and coefficient
   growth still limit this step. Recover a balanced assignment between its
   extremes, construct both legs and verify the original clauses directly.

## Scope of the source check

The command rechecks the chosen route from lifted file streams. It caches
module candidates by path and bytes and Syn records by complete bytes within
one reader invocation. It resolves reachability, checks positioned records
and rebuilds provider obligations for each boundary. It also performs a fresh
uncached audit at the selected image. On the default route 1966 file visits
reduce to 102 distinct versions per parser mode. Discovery and independent
checks are extra. The source audit covers that witness only. Counting is exact
for the modeled constraints. Caller presence may change. No claims about
Rust type checking, macro expansion, runtime behavior or elapsed speedup.

## Larger components and fewer batches

Add `--strategy symbolic` to keep the same observation ranks while using
symbolic reachability, top-down compilation and an additional scheduling pass.
The default strategy remains `table`. An example with a 26-group component
and two exterior conditions is

```sh
CARGO_BUILD_JOBS=1 python3.13 -B research/possibility/source_route.py \
  --strategy symbolic --revisions c8ae723a4f6807a3de66c787a23b5ff2f58a0dcc 1d20dd388ff75ce230120d22b345b1478a4abd2c
```

Here the selected rank gives 393 flips, peak four and a boundary at 196.
The scheduled path has 99 batches and verifies 100 source images.
Its midpoint digest is
`ee42eb13e708894bb3a930fee87944d54e72d8d5752a4d9a9a6c832eef4d899a`.

* A reduced ordered binary decision diagram stores all reachable local subsets
  with their exterior conditions. Each iteration can add any set of bits up to
  the cap. For a destination one, union the unchanged high branch with the
  low branch at reduced capacity. For a zero, only the low branch contributes.
  A skipped bit can match its destination for free. Require static validity
  after a complete batch. At convergence convert valid unreachable cubes to
  exclusions and check equality again on the static domain. Recover a path
  backwards by minimum deletions into each preceding layer. The limits per
  component leg include 256 variables, cap 64, 160000 nodes and 500000 memo
  entries. A small final diagram does not bound construction work.
* For each direction recursively separate components after unit propagation.
  Branch on a visible variable when one exists, retaining both values of free
  visible bits. Only minimize over hidden assignments when no visible variable
  remains in a component. Cache residual clauses with their remaining variables.
  A fixed cost vector and incoming edges that carry forced labels and costs
  make that key sufficient. The result feeds the same rank and interval queries.
  Hard instances can still exceed the depth, memo or coefficient guards.
* Reorder each leg separately. For each changing clause preserve an arrival
  no later than the last retirement. Collapse cycles and schedule the largest
  fitting available group. Compare to merging consecutive batches and verify
  the selected path against all clauses. The `packing.attained` flag certifies
  minimum batch count **through this specific physical boundary** when the
  two rounded-up capacity lower bounds are met. If false, optimality of the
  batch count remains open. The primary total and peak optima still hold.
  Fewer batches may involve more files per step. The source audit covers the
  actual reordered outputs.
