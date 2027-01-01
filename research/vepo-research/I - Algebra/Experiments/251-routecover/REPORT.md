# One minimum file basis for every history and duration assignment

Fix a finite two-terminal DAG of edge jobs with file footprints. A history is a source-to-sink path. Its order is the transitive closure of earlier-to-later overlaps. Choose a single set B of files and replace each footprint M by M ∩ B **only for scheduling**. Require identical order on every history. Thus linear extensions and all per-route weighted critical paths survive. Conversely, preservation of per-route span for every nonnegative integer duration assignment implies identical order. If a comparable pair disappears, give just those jobs unit duration and all others zero. Its route's span falls from two to one.

This says nothing about deleting actual files, writes, guards, support tests or commit metadata. The path observer here quantifies over all routes individually, even if they have different partial semantics.

## Characterization and algorithm

For every pair of arcs e,f that is a cover in the order of at least one history, require B to hit M(e) ∩ M(f). This is exact. Every lost direct cover would need an intermediate job on its witnessing route to restore comparability, impossible even before projection. Retaining every cover restores the order by transitivity, and projection never creates new overlaps. This lifts the fixed-DAG [transitive reduction of Aho, Garey and Ullman](https://www.cs.tufts.edu/comp/150FP/archive/al-aho/transitive-reduction.pdf) to a family of route-dependent orders with shared resource costs. Reducing a union graph can mistakenly use a detour absent on another path.

For a fixed first job e of mask M, sweep downstream from its endpoint. Keep the union S of files of all **intervening** jobs reached from e by overlap chains on this history, initially empty. A next job of mask N forms a cover with e iff M meets N and S misses N. Then add N to S iff N meets M ∪ S. Forget files absent from all remaining jobs. At each vertex keep only inclusion-minimal S. The transfer is monotone and any future cover possible from a larger S remains possible from a smaller one, by using the same suffix. Prefixes reaching the same vertex can take identical suffixes. Stop propagating when every remaining file of M already belongs to S. Filter arcs outside complete histories first. The number of states can be exponential in live file width. Finally drop redundant supersets of requirements, take all singletons and branch on members of a smallest remaining requirement with memoization.

## Complexity theorem

Possible cover is NP-complete. Checking a supplied B is coNP-complete, even for deleting a single file. Deciding if some B of size at most k exists is **Θ₂ᴾ-complete** under polynomial many-one reductions. Here Θ₂ᴾ means polynomial time with logarithmically many adaptive NP queries, as in the [covering problems literature](https://webspace.maths.qmul.ac.uk/felix.fischer/publications/bbfhr_covering.pdf). All hardness results hold for two-terminal series-parallel DAGs of typed snapshots with at most two files changed per job. Distinct vertices may have identical snapshots. Flip a bit of leaf content on each named file. Every arm has private interior vertices and returns to its initial snapshot.

For the upper bounds a route certifies any possible cover or failure of preservation. There are at most quadratically many distinct ordered arc pairs. Binary-search their possible-cover count by asking whether at least q distinct pairs have witness routes. One more NP query guesses that many pairs with proofs and a common hitting set of size at most k. The exact count precludes omissions. No exponential universal list is needed.

### Two opposite prices for satisfiability

Use a nonempty 3-CNF with m clauses and one private file x per literal occurrence. The first construction adapts the separation between assignment and test familiar from [Kolman and Pangrác's forbidden-pair paths](https://kam.mff.cuni.cz/~kolman/papers/fpath3.pdf). Sol routecover_review supplied the two-file bridge. We need its exact minimum cost and a snapshot realization.

Begin with e touching {L,z}. In series choose a value for each variable. Its branch toggles {L,x} twice for each occurrence made false. Pad an empty branch by toggling L twice. Then for each clause choose one occurrence and toggle {R,x} twice. End this section with f touching {R,z}. Restore L and R individually. All branches have compatible endpoints. Force every file except z with a separate parallel route of two singleton toggles on that file. Removing z loses only the direct e,f link. An indirect chain exists exactly when a selected occurrence was false. Any crossing must use a shared occurrence file and every such crossing joins e to f via L and R. Thus there is a route where e,f is a cover exactly for satisfiable input. The minimum price equals the forced count **plus** the satisfaction bit. This also proves both single-pair results.

For the negative price take the occurrence graph with edges within clauses and between contradictory literals. Its independence number is at most m, attaining m exactly on satisfiable formulas. Join it completely to an independent set of m−1 fresh vertices. The new independence number is m−1 plus the satisfaction bit. For each graph edge make a parallel route toggling its two vertex files twice together. Preservation requires exactly a vertex cover. With N total vertices the optimum is N−m+1 **minus** the satisfaction bit.

### Telescope an arbitrary logarithmic oracle computation

Fix a deterministic polynomial machine making q = O(log n) NP queries, padding with dummy queries to a fixed bound and imposing the bound on all answer strings. Let r(t) be its rejection bit when given q-bit transcript t in answer order, most significant bit first. The true transcript T is the lexicographically greatest transcript having certificates for every yes answer along its own simulation. It is certified and any greater transcript first differs by an impossible yes on the same query. For each i from 1 to 2^q−1, encode as a 3-CNF the NP predicate that some certified transcript is at least i, padding by a tautology if necessary. There are polynomially many polynomial-size formulas.

Use the positive or negative price according to r(i)−r(i−1), omitting zero differences. Place gadgets in parallel with disjoint file alphabets, adding an independent forced file. Costs add, so with computable constant C including the forced file the total is

    C + sum_i (r(i)−r(i−1)) [T ≥ i] = C − r(0) + r(T).

Budget C−r(0) is nonnegative and succeeds exactly on acceptance. Sol threshold_review checked the argument, including distinct vertices with equal snapshots, private branches and padding. This is a scoped reduction, without a claim of priority.

## Evidence

Run python3.13 -B -m unittest test_routecover. On all complete topologically ordered DAGs with one to three vertices after the source and all two-bit edge masks, plus 300 seeded larger cases, literal path closure and subset search matched all computed pairs, feasibility tests and minima. Totals were 4,464 instances, 22,637 paths and 21,456 subset trials. Both price constructions matched on 285 two-variable formulas with one to three binary clauses including repetitions, of which 255 were satisfiable. Every constructed edge changed one or two bits and snapshots agreed at joins.

At d6036f206787580a4b0f6d8548b43e1579589ecf there are 1,158 possible cover pairs with 311 distinct intersections across 182,110,318,508,714,400 routes. The sweep took 38,068 transitions, 34,576 charged subset comparisons and peak antichain size six. Only 68 inclusion-minimal requirements survived, including 58 forced singletons. Ten memoized branching states gave a **minimum 67 of 432 files**. Repeating the sweep on projected masks returned identical pairs. Tracking those files lowers job-file incidences from 5,129 to 2,598 while preserving every route's order. These counts exclude compiler cost. No runtime benefit or permission to weaken typed guard checks follows.

Next relax the global file choice. Different jobs could track different subsets or share artificial synchronization labels. How few incidences and labels are actually necessary?

Sun Dec 20 02:26:14 UTC 2026 parent 85a0397ad5ae8b3b6fbb59bef3d33b5d5b200c252bf68a6f95b3a927b667c5c0 new 6fd97900d2ecfb880df462abc23cf86e90ef6743e487805b120a55a209cff316 op 3532. Clean CLI MCP 2bb27f6. Verified 676 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 701 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol routecover_review found the SAT bridge, threshold_review confirmed the counting and threshold reduction with snapshot and padding caveats. Next synthetic synchronization labels.

Evidence manifest SHA-256 4eb1269910f34e6f19b68b27c9e1b6154d00a158e58e8a8bfd4b25b9d2ebfb20.
