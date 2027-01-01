# Jointly choosing snapshot, pre-write and post-write audits

Use CHECKPOINTS.md with an ordered sequence of trusted write frames
on independent keys. A lifetime starts at revision i when a key
may change and runs through j just before the next such change or
through the end. Agreement anywhere inside implies agreement for
that key everywhere inside. Every lifetime may independently contain
a discrepancy. The observer asks for equality at **every** revision.

Offer three kinds of exact probes with fixed nonnegative integer
prices. A snapshot at t checks every active lifetime. A start bundle
compares a subset of keys just written at i. An end bundle compares
a subset at j, for example a trusted comparison immediately before
the overwrite at j+1. Within one time and one side require the
offered subsets to be laminar, meaning disjoint or nested. There is
no nesting requirement across different times or sides. Prices are
additive. A probe must actually establish the advertised equalities.
Running code that consumes a previous value need not compare it.

## A directed tree realizes all the checks

Make a spine with one forward edge for each snapshot t, from t to
t+1. A start bundle at i is an edge directed toward i in an attached
tree. Put supersets nearer the spine, nesting identical offers in
any fixed order. End bundles at j point away from j+1 in another
attached tree. For each lifetime take the directed path between its
deepest incident start and end tips, using the spine when an offer
is absent. It visits exactly the tests covering that lifetime.

The minimum cover price equals the maximum sum of nonnegative integer
lifetime multiplicities for which the sum through each check is at
most that check's price. This is the [network matrix theorem,
Theorem 8.1.1](https://www.cs.mcgill.ca/~mohit/book/book.pdf)
in this application. Here is a constructive proof including the
certificate extraction.

Give tree arcs zero cost and capacities equal to prices. Add one
return arc from the end to the start of each path with cost −1 and
capacity one greater than the sum of snapshot prices. Conservation
forces each tree flow to be the sum of the corresponding return
flows by cutting that tree edge. Thus a circulation packs lifetimes.
Every return capacity is slack since each path uses a snapshot.
Use an optimal integral circulation and integer potentials with
nonnegative residual costs, where reduced cost is original cost plus
tail potential minus head potential. Each path must gain at least
one potential unit by its forward residual return. Select every tree
edge that increases potential. These edges are saturated. Any edge
with positive flow has nonnegative potential increase by its reverse
residual edge. Each path carrying flow gains exactly one by the
reverse return. Consequently its unit of flow traverses exactly one
selected edge. Summing gives equality of cover price and packing.
Zero-price edges can be selected even at zero flow.

audits.optimize starts at zero and inserts returns one at a time.
While a new return has negative reduced cost −g, find a shortest
residual path from its head to its tail in the previous network.
Increase potentials by distances truncated at the smaller of g and
the path distance. This preserves feasible old residual costs by
the shortest-path inequalities. If distance is below g, send the
path bottleneck around the cycle, opening only tight reverse arcs
on the old path. The pending return flow only increases until the
gap closes. At insertion its reverse is tight if used. Every
augmentation improves integer profit by at least one, giving a
pseudo-polynomial bound by the sum of snapshot prices, plus at most
one final search per lifetime. Standard minimum-cost circulation
algorithms also apply. audits.verify needs no optimizer. It checks
the packing and cover with two spine scans and explicit bundle
incidences, linear in the instance and certificate sizes.

## Failure boundaries

With unrestricted overlapping start offers on one revision, arbitrary
Set Cover is already present. Even one joint pre/post discount can
destroy integrality. Take two consecutive one-revision lifetimes A
and B of one key, and C spanning both revisions on a second key.
Snapshots cover AC and BC. A joint transition check covers AB. At
unit prices the fractional cover costs 3/2, the integral optimum two
and the best integral packing one. This does not preclude all other
algorithms for discounted tests.

## Evidence

From this directory run python3.13 -B -m unittest test_audits.
Call lifetimes(frames), then optimize(rows, prices, bundles). Bundle
members are lifetime indices. Use verify with the original well-formed
instance. A small exhaustive oracle evaluated 1,203,578 subsets over
700 generated models, including 335 mixed solutions.

On d6036f206787580a4b0f6d8548b43e1579589ecf there are 1,756 lifetimes
in 249 first-parent edits. Snapshot-only minimization again used 172
comparisons. When the old-value tests in Index.execute are trusted
and charged zero **additional** cost, one final snapshot suffices.
Every lifetime overwritten later ends in an exact test and the rest
all reach the final comparison. At least one terminal check is needed.
The script actually ran the guarded replay with only the final Git
snapshot acquisition (425 records). The full baseline in CHECKPOINTS.md
read 32,083 records across 249 snapshots. This eliminates 248 full
acquisitions and 31,658 rows, conditional on the new trust boundary.
All 249 diffs and 1,324 typed reads were still used. The guards
rejected 1,324 individual injected corruptions immediately before
overwrite. The final comparison distinguished each of 432 terminal
mutations, including spurious reappearances of deleted keys.

For separate modeled prices, snapshots at one plus row count and
bundles at one plus size cost 1,992 in total at optimum. With
snapshots at 15 and bundles at two plus size the optimum was 1,523,
using 31 snapshots, 121 end and 47 start checks. These are optimized
charges, not measured execution times. The tests trust accurate
Git diffs, correct guard reads, frame confinement and no mutation
between a pre-check and its claimed boundary. A validator meant
to find bugs in those mechanisms cannot assume them. The frame-only
baseline and full differential replay remain useful controls.

Sat Dec 19 19:56:48 UTC 2026 parent 7cb0269fbb749b0bd632e6eeb0a3ded05e0f870d467c401760ea9bf99094614c new edafa8d19f7f1fb5b003bb1373ffdf6ccc1445552f0f908348447a4db0ce6f84 op 3351. Vepo CLI MCP clean 2bb27f6 sync lifted 0. Verified 355 retained 3 added bytes and modes. Scoped vepo check fmt only passed with Cargo.lock advisory, 374 direct tests passed. From Slot export PYTHONPATH="$PWD/research/delta-algebra" then python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Retained pilot and empty-group harness error as in PLAN.md. Independent Sol audits_review confirmed proof, gave discounted transition obstruction. Cost unknown. Next tackle high-volume Vepo audit operations.

Evidence manifest SHA-256 3e8daf23949f6f1e5630b78e25a3350beb34a11b7ab483d28445cc23ee2e0594.
