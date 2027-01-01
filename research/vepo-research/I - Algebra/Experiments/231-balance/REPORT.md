# Order dimension controls the value of pair watches

Take a finite poset P of events and one waiting job for **every** incomparable pair. All start waiting before the first event. Each randomly chooses one endpoint to watch and wakes on it, then again on the second if needed. Charge per job. Minimize worst expected total cost over oblivious linear extensions. Write m for the number of such pairs.

**Theorem.** The value equals 3m/2 exactly for posets of dimension at most two. Otherwise a polynomial policy guarantees at most 3m/2 − 1/2, with a sharp constant. k disjoint contradictory cycles in the construction below give a saving of k/2.

A fair coin for each pair gives 3m/2 against any fixed extension. If two extensions have intersection P, choosing uniformly between them makes every incomparable pair fair. Thus even correlated watches cannot improve that bound. One extension can be repeated for chains.

For another proof of necessity, a distribution making all incomparable pairs fair must give zero probability to x before y before z whenever x < z in P and y is incomparable with both. Indeed the events x before y and z before y are nested and equally probable. In any supported extension reverse all incomparable pairs. The only possible directed triangle would have one P edge and two reversed edges, since two P edges force the third comparison. Such a triangle would require exactly the excluded middle pattern. Hence the reversal is another linear extension, proving dimension at most two. The argument concerns balancing all pairs simultaneously, related to the reversal demands of [fractional dimension](https://trotter.math.gatech.edu/papers/155-Fractional_local_dimension.pdf).

## Constructive gap

Use the classical implication criterion for comparability graphs, [Kozen, Vazirani and Vazirani, Theorem 3 and Definition 5](https://www.cs.cornell.edu/~kozen/Papers/comp.pdf). A graph has a transitive orientation exactly when forcing does not identify any directed edge with its reverse. Apply this to the incomparability graph. A transitive orientation and its opposite each complete P to a total order because a directed triangle would contradict transitivity of one of the two relations. Conversely two realizing orders transitively orient the incomparable pairs by the first order since the second reverses them.

Build a signed graph with a vertex for each incomparable pair. Each triple x < z with y incomparable to both forces the comparisons of x and z against y to agree. Express this as equality or inequality of the two canonical orientation bits. Only covers x < z are needed. Every intermediate on a saturated chain is also incomparable with y, so the corresponding equalities imply the original one.

When dimension exceeds two, some fundamental cycle of a spanning forest has inconsistent parity. For each link of that simple cycle recommend watching y on the pair x,y and z on the pair y,z. Those recommendations incur one extra wake in total when y lies outside the interval x,z and zero when inside. Each cycle vertex receives two recommendations. Mix them equally. Relative to uniform guessing the saving is exactly half the number of violated links on the cycle, always at least half. Equivalently fix the watch when both agree and use a fair coin elsewhere. This conversion from forcing obstructions to watch choices is the quantitative step. The implementation packs vertex-disjoint fundamental cycles greedily and can abstain above a link cap. It need not maximize the packing.

For sharpness use three a's and three b's with a_i < b_j exactly for unequal indices. An extension can reverse at most one matched pair, so two extensions cannot realize P. Choose i uniformly and list the other two a's in random order, b_i, a_i, then the other two b's in random order. All within-level pairs are fair and each matched pair permits savings of only 1/6 in expectation. Thus no larger universal improvement is possible.

## Validation and limits

Run python3.13 -B -m unittest test_pairwatch. Across 5,231 naturally labeled posets through six jobs checked all 252,266 extensions. Looked up complementary inversion sets to test for two realizing orders. The cycle detector agreed on every case, including all 30 negatives for dimension at most two. Verified the compiled bias guarantee on every extension.

On d6036f206787580a4b0f6d8548b43e1579589ecf use all events, then restrict each LOCALPLAN refined order to individual teams and sum the team results. Evaluate one extension by flattening the parallel layers. A nonzero cycle count certifies savings on every order. Zero in the team sum gives an exact answer for each separate local game. Their hard distributions need not couple to a global schedule.

| assignment | pairs | links | cycles | fixed | expected saving on sample |
| --- | ---: | ---: | ---: | ---: | ---: |
| original | 2805 | 3983 | 3 | 25 | 5.5 |
| 2 bands | 2198 | 3187 | 2 | 24 | 4 |
| 2 random | 1268 | 1498 | 3 | 21 | 6.5 |
| 4 bands | 1417 | 1874 | 2 | 20 | 3 |
| 4 random | 641 | 721 | 1 | 9 | 2.5 |
| 8 bands | 886 | 1110 | 1 | 5 | 1.5 |
| 8 random | 274 | 270 | 0 | 0 | 0 |
| 16 bands | 552 | 593 | 0 | 0 | 0 |
| 16 random | 171 | 156 | 0 | 0 | 0 |

This is a synthetic all-pairs workload atop real precedence. The actual sparse subscriptions of WATCH need separate analysis. In the six-job example keeping just the three matched pairs removes all forcing links yet still permits a saving of one half. The small gains motivate studying the larger coordination cost of fixing readiness semantics.

Sun Dec 20 01:20:35 UTC 2026 parent fa345843a25b661f95b0a06cec9b85859bb9c6de21aa0ee22199c8af193c584b new 816a896ccaa64aafd0780c968127ebd96fe3c024d75d225b0987e00067d2b4e1 op 3500. Clean CLI MCP 2bb27f6. Verified 616 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 637 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol balance_review proved sharpness on S3 and supplied a shortest forcing path proof. Corrected wildcard omission and avoided prior 104 filename collision via expected absence guard. Next recompile notices under refined semantics.

Evidence manifest SHA-256 40d316699d60a0ebc6e83a56febcc6c8f94158d22994ddbbd97abc239b53ff28.
