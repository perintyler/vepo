# Minimum height with a single directed change

Keep ONEWAY but allow arbitrary acyclic local refinements. Demand at most one sender label change on **every** refined run. Minimize critical path length in jobs, including all jobs outside the handoff. This has a polynomial solution even though optimizing the number of foreign covers alone can needlessly serialize both teams.

## Complete rectangle criterion

Fix a refinement Q. Each consumer job has a row of producer prerequisites in Q. On any legal producer order, each nonempty row has a last arrival. Each distinct such event forces a label change. Take a minimal consumer among those with that last arrival. All its consumer predecessors have empty or strictly earlier rows by inclusion of prerequisites and minimality. Execute those consumers after the producer prefix just before the event. The chosen job switches readiness at the event with the consumer history fixed. The producer history there is exactly the one being priced. Exact fresh labels alone force the change.

If two nonempty rows differ, execute the row missing an element of the other first. It is an ideal, so a legal extension exists and the two last arrivals differ. Thus a single change requires identical nonempty rows. Conversely one persistent bit when the common prerequisite set is complete suffices, safely under stale delivery. In particular several foreign covers can cost one change.

Let S,T be the sources and targets of the original foreign covers E. Identical nonempty rows are equivalent to all S preceding all T in Q. Indeed all foreign paths enter at some target and leave a producer at some source. For the complete rectangle the surviving foreign covers are exactly U × V for the maximal S and minimal T in Q. They must already belong to E. The problem is related to [bicliques](https://www.sciencedirect.com/science/article/pii/S0304397508009407), here constrained by order and critical path.

## A polynomial search over two stars

Write A for the **original** maximal S, B for the original minimal T. For every job x compute its original local longest prefix d(x) and suffix h(x), counting x. Let M be maximum local height, D maximum d on A, H maximum h on B. If E is empty return the original order.

Pick u in A and v in B with (u,v) in E. Choose a threshold p from zero and depths of other A jobs, and q from zero and suffix lengths of other B jobs. Retain u and all A jobs deeper than p. Retain v and all B jobs with suffix longer than q. Require the retained sets to form a complete biclique in E. Send every omitted A job to u by a local edge. Add edges from v to every omitted B job. The endpoints on each side were incomparable, so at most one added edge can occur on any local path. These edges suffice for the complete rectangle. The height equals

    max(M, p+h(u), d(v)+q, max(D,p+1)+max(H,q+1)).

The middle terms account for local paths continuing outside the handoff. The last term concatenates the deepest producer prefix at a source with the longest consumer suffix at a target. Zero thresholds cause no spurious increase. This enumerates at most quartically many candidates and tests each with at most quadratically many edge lookups.

For completeness take any feasible solution with surviving extrema U,V. Pick u of least original suffix in U and v of least original prefix in V. Set p to the greatest original depth of an omitted A job, or zero, and q dually. The algorithm retains subsets of U,V, so its biclique test passes. Every omitted A job had to precede a surviving source. Thus the old solution has a local path at least p+h(u) long when p is positive and some source with depth at least p+1. The dual proves the other two bounds and completeness of the rectangle forces their combined cross bound. The construction can only improve height. If no candidate passes, the single change is impossible.

## Evidence

Run python3.13 -B -m unittest test_rectangle. For sizes one through three on each side, enumerated all naturally labeled local orders and all raw cross subsets, merging identical closures. Compared 5,674 inputs against 432,070 pairs of arbitrary local order refinements. All answers matched, with 5,345 feasible. For 824 refinements of total size at most four, also checked the row classification against CAUSAL over every producer word with a fixed consumer word, sufficient here because no consumer sends producer information.

Repeat the 248 chronological cuts on d6036f206787580a4b0f6d8548b43e1579589ecf. One cut required no message and seven required more than one, agreeing with ONEWAY. For the 240 positive single-message cases the exact optimum heights were as follows.

| height | 164 | 165 | 166 | 167 | 168 | 169 | 170 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| cuts | 150 | 35 | 26 | 19 | 7 | 1 | 2 |

The original height is 164. Across the panel 5,678 biclique checks sufficed after objective pruning. In 74 returned positive designs more than one foreign cover remained. Verified the row condition and height on every feasible answer and recomposed the guarded target on eight sampled positive cuts. For the split at 124, five local edges recover height 164 from the fully chained witness of height 249. These counts concern modeled assignments and unit-duration jobs. They do not measure runtime. The last-arrival argument also suggests a characterization for arbitrary budgets.

Sun Dec 20 01:40:59 UTC 2026 parent e6638b6db2dc737fcdbdf5ffb1c4d95240329c2dbd612a5c9af001441863c4ce new b8d3d3f2573243a69da2441c7f044c66edb0b3e4093bb3fff0d0d14476cc15b8 op 3511. Clean CLI MCP 2bb27f6. Verified 637 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 658 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol rectangle_review independently derived the pivot test using height thresholds. Next apply the last-arrival invariant to arbitrary budgets.

Evidence manifest SHA-256 623a4ce5da691870b0dbc85eebc972e5d034c990437aa4b29a4f8c98eaf5aa97.
