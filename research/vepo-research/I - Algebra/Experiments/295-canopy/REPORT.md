# Parallel cost profiles of directory guards

On a fixed finite antichain of target paths, success means no file of the arbitrary prefix-free host is comparable with any target. Exact leaf and integer subtree-count probes have unit cost. Only nonempty paths are queryable. Use combined(paths, rounds) to obtain the POOLED profile for any positive round bound and project from pooled to see the standalone worst/empty frontier. The shape solver is exponential. Use it on small components. Even when a policy has unlimited offline computation and its later questions depend on exact earlier counts, a finite calculation suffices.

## Residual problems

A node needs its leaf absent or, at a target, its count zero. Pruning can leave an internal node with no remaining children. Keep its leaf test. The resulting bottom node has the same prices as a terminal. For a terminal restrict conflicts to fresh descendants so exact-file queries there are useless. A bottom internal leaf test which is positive rejects. A count there does not automatically reject. Such a count can be replaced by the ordinary bottom test and the rest of the plan for a zero answer. If a harmless file under that node could alter an enclosing count, move it to a fresh sibling branch in the simulated problem. This preserves all other trie answers and agrees with the empty designation. More precisely, take the policy's zero branch there, and charge the replacement leaf test alongside the remaining work. In a singleton problem the same move works unless this is the only node, in which case one leaf test is exact.

Exact internal tests and terminal counts in any nonfinal batch can be deferred to the next batch. Speculate absence, then reject if any deferred test fails. A history incompatible with these assumed answers can simply be rejected. Along the designated path later cumulative costs are unchanged, and the current price cannot increase since an adverse branch can also pay for the deferred probes. Iterate to obtain first batches consisting only of internal counts. Within these arguments ignore off-trie probes for lower bounds by placing all slack files on fresh branches. Each finite witness family has bounded counts and can use a single file value, hence only finitely many transcripts at bounded work. The upper bounds use only trie probes.

## Recurrences

An ordinary node has a tuple of children. Empty tuple means one obligation. None means absent subtree. In one batch the cost is node count, by TWOWAVE. For more rounds consider choosing counts at some internal nodes. A summary of this first batch holds

* k, its work
* z, the shape remaining if all answers are zero
* a, the maximum residual minimax cost when at least one answer is positive, or negative infinity if impossible.

Merge child forests by adding k and collecting surviving roots for z. For a take the maximum sum of child residuals across patterns with at least one positive. A child can contribute its positive maximum or its ordinary worst cost on the zero shape. With a positive descendant the current node is known clear. If no count is chosen at the parent, retain it around the zero children. If counted, the all-zero shape disappears. For a include one more possibility, a positive parent with all lower counts zero. Its cost is the larger of

* singleton cost on the parent and the surviving child shapes
* sum of ordinary costs on those child shapes.

At one host file the singleton rule applies. At two or more, the parent cannot be a file. Zero cuts pruned all their descendants. These prices are exact **maxima over numerical answers** for the sign pattern. Particular count differences can reveal free information. For a matching lower bound fix a sufficiently large parent count with spare files outside its children. Do this also at every cleared connector above positive cuts, even at unqueried ancestors, from bottom up. Choose fixed totals exceeding all possible child totals in the finite hard families and fill differences with fresh children. This hides correlations and makes enclosing count probes constant. Do not pad away a singleton requirement inside a deepest positive region. Padding only its strict ancestors suffices. The finite hard families exist inductively by taking unions of witnesses over finitely many first trie batches and over the smaller problems. Any independent residuals add in worst work by TRIWAVE's parallel adversary. Sol forest295 identified the need to hide even initially unqueried connector counts.

For each first summary prepend k + max(a, ordinary worst cost of z with one fewer round) to each reduced profile of z, shifting its coordinates by k. An absent z contributes zeros before shifting. This is POOLED's first price followed by the all-zero designated branch. Take Pareto minima. During construction, smaller a suffices for fixed (k,z).

For a singleton, first count probes partition the shape into connected blocks at their incoming edges. The only relevant block is identified by the answers. Minimize number of cuts plus the maximum cost of the blocks at one fewer round. The root carries a leaf obligation even when all children are cut away. A singleton moving into a pruned part would contradict earlier answers, and fresh offshoots elsewhere remain possible. The algorithm retains the root block shape and the best maximum over detached blocks at each cut count. This links [search in trees](https://epubs.siam.org/doi/10.1137/S009753979731858X) with TRIWAVE's two-batch partition rule. Induction on rounds proves both recurrences.

## A smallest context distinction

Take X = {a/x,a/y}, Y = {a/b/c/d}, Z = {p/q/r}. With three rounds X and Y both have front {(3,3),(4,1)}. Add Z. The new fronts are {(6,3),(7,2)} and {(6,4),(7,2)}. Omitting duplicate last coordinates, the X profile contains (3,4,1) where Y can only attain (3,5,1) at the same first and designated prices. Z supplies (3,2,2), exposing the difference. Even vacancy-only continuations invalidate early projection.

Run python3.13 -B -m unittest test_canopy. The reduced search enumerated every nonempty forest through eight nodes, retaining the smallest size of each of 315 profiles. Only 15 triples with equal standalone fronts and distinct first two profiles needed comparison at total size at most ten. One separated, with total ten. Any smaller triple must have each size at most eight. This proves minimality in total nonempty trie nodes for three rounds. A larger preliminary scan was interrupted deliberately after finding this witness. The independent length 5 versus 6 chain example with length 3 context also separates.

Literal finite host tables through four nodes agreed for one to four rounds across 32 comparisons and 16,322 states. Through eight nodes all 200 rooted shapes with as many rounds as nodes matched THICKET. The fourteen pinned Git components of size at most 17 give ten combined three-round profile vectors but only one standalone Pareto pair (59,14). Two-round prices agreed with TWOWAVE. Four larger components remain outside the search here.

Sun Dec 20 05:18:14 UTC 2026 parent a803c6b54f1b39d2b694c595aac00096d5d02d24a59336be6ae47dbbdeaa6a28 new 0f67ef787de4d3780405b6f8c11a1619ca9cb70e6ab02b26da8de6e75ad482ed op 3600. Clean CLI MCP 2bb27f6. Verified 808 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 807 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol forest295 supplied the connector caveat. See recovery.md for the initial unordered panel mismatch and deterministic driver correction. Next scale profile composition.

Evidence manifest SHA-256 c79080d7a4e9a4a41e86e0d8c61eaada843c399b500db1b7377bfb09766af564.
