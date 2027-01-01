# What a budget can certify

Fix the OPSPAN weighted graph. A certificate consists of a few concrete complete paths with exactly the required file support. Recompute their costs by direct replay. Independently bound the least possible span for **every** work budget. If every breakpoint of the lower bound is attained, these are exactly the Pareto values after removing dominated witnesses. The checker reports unsupported points, which can also arise on infeasible instances. It may reject a correct list.

## Abstract execution

This specializes [Cousot and Cousot's abstract interpretation](https://www.di.ens.fr/~cousot/COUSOTpapers/POPL77.shtml) to a budget-dependent max-plus job graph. Filter forbidden files and relax requirements to visit files. Represent each nonincreasing integer-budget function as strictly descending values with increasing thresholds and implicit infinity before the first threshold. The empty curve is identically infinite. Shift the thresholds by edge work, and combine curves by sweeping their breakpoints. The sweep costs linear time in the two input lengths. No dense table over all possible budgets is required, although staircase lengths can be large.

At each vertex use one curve for height and one per live file. Each bounds its coordinate below on every path of at most the stated work. Initially all coordinates are zero. To cross an edge take max on its files, or zero on all feasible budgets for an empty job, add duration, overwrite those files, and raise height by max. Shift the budget and at joins minimize every coordinate separately. Transfer is monotone. Induction proves the invariant, even though a single path need not witness all the minima.

Alternatively keep one curve per distinct future job footprint giving the largest time on any of its files. Read the entire footprint directly to start a job, then raise every intersecting footprint by max with its finish. This version bounds at least as tightly as taking the maximum of the file curves for each footprint. At a join the minimum of maxima dominates the maximum of minima. Transfers preserve the inequality. Reverse the graph keeping forward costs and take the pointwise maximum of both height curves, since chain weights are invariant under reversal.

## Tight separation and a failure in both directions

Sol budget_review supplied a two-file example. Each of n stages chooses a^n b or b^n a (unit jobs) and then synchronizes on both files. For n ≥ 2 every route has work n(n+2) and span n(n+1). File minima increase the two coordinates by only two per stage, with height 3n−2 at the end. The future two-file footprint retains the maximum across either choice and is exact by induction.

Remove all synchronizations and take n even. Every route still has equal work n(n+1) and identical support. Each file forms a serial chain. Choosing the same number of each branch balances them, so optimum span is n(n+1)/2. There are only singleton footprints. Each coordinate minimum grows by one per stage, so the computed height is 2n−1 in **both** directions. This gives an unbounded ratio for the combined test. All statements concern the weighted job abstraction, without requiring each synthetic job to be a nonempty diff between typed snapshots.

## Results

Run python3.13 -B -m unittest test_stairs. On the 18,992 OPSPAN queries with 58,010 literal paths, forward files, forward jobs and bidirectional jobs gave the exact requested curve on 12,914, 12,975 and 13,061 queries. The obligation relaxation contributes to these misses. Against the relaxed oracle, forward jobs missed 164 queries and bidirectional jobs missed 21. No lower bound exceeded an achievable optimum. Forward certification with all true witnesses accepted exactly when its bound was exact.

On d6036f206787580a4b0f6d8548b43e1579589ecf both forward variants give the same 12 breakpoints, nine unsupported by CONDITIONAL's eleven witnesses. Forward jobs took 105,937 coordinate updates and charged 924,809 curve entries, including shifts and both operands of binary merges. Reverse jobs took 113,623 updates and 1,378,687 entries. Combining directions gives 15 breakpoints, still optimistic, including span 4,738 from work 5,854 while the exact minimum is 4,741. Thus an inexpensive summary in terms of curve width (peak 35 forward and 18 reverse) is insufficient here. No runtime advantage is inferred.

Next use these bounds to cut a search that knows the realized prefix, so each test conditions on all its actual finish times.

Sun Dec 20 02:19:00 UTC 2026 parent 013479ebffb5d4173b697a2dcf3441a54e99dfbc5a62d4f14d15c0f5bda6cdae new d534b39bba047e0d58e477ece51b6b2f1b72ab22b2725ef4d13ea985681d2e44 op 3528. Clean CLI MCP 2bb27f6. Verified 670 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 695 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol budget_review gave the synchronization family. panel.py reads the frozen feasible paths from 248-conditional/panel.txt. Next verify all witnesses by conditioning reverse bounds on exact prefixes.

Evidence manifest SHA-256 607c7957ba038c5e04c28b6680d5a473377a3bccab3bc6a27765bd065439f6e5.
