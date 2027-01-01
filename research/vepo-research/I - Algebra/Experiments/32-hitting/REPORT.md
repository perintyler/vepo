# Optimal read proofs for all 106 merge-parent pairs

Across 469 actual commits, 1,144 trusted row callbacks suffice and are necessary in the model below. Geometric traversal needed 3,338 and the deletion heuristic 1,145. Only one pair improved over deletion, from 17 to 16. The expensive search offers almost no extra receiver savings on this history. It does provide lower bounds for every pair.

## A duality that removes discovery order

Fix a finite immutable unit DAG and a pair of distinct tips with positive multiplicities. Return the ordered ancestry-maximal tips, the common ancestor of the maxima minimizing total distance (absent with fewer than two maxima), and the weighted minimizer from the two original tips. Use least-ID ties, absent for no common ancestor. Neither scores nor failures on unread rows are outputs. Unknown rows and additional names may vary freely in any consistent finite acyclic graph with arbitrary fresh tie positions. A query starts with just the tips. Every opened row reveals complete parent names. Cost one per opened vertex, with no transfer between queries.

Let V be the actual reachable set. For every wrong-answer graph on at least V take the subset of V whose rows differ from the actual ones. Then the minimum discoverable proof size is precisely the transversal number of these sets. Every wrong graph must disagree at some disclosed row. Conversely hitting them forces the answer. Missing named vertices can always be added isolated. Critically, the optimizing set need not enforce discovery constraints.

Proof of the last point, with independent Sol transversal. Given any forcing set R, keep only rows discoverable through R. Let D contain all names reached including pending ones. If the retained rows admit a wrong completion, rename every vertex outside D in it to fresh names, maintaining tie order and avoiding the actual answer and every original name. A wrong answer remains wrong. Restore discarded rows and their endpoints under the original names. Those rows may point into D but cannot be reached from D, so they add no cycle and do not change the answer. This contradicts sufficiency of R. Thus every minimum set is already discoverable.

For any failing selection R, let P be just its reachable unopened frontier. Restoring every row in V outside P preserves exactly the same discoverable part. Thus P is a valid obstruction, and every inclusion-minimal disagreement set is such a frontier. This is a separation procedure for [implicit hitting sets](https://arxiv.org/abs/1102.1472). The contribution here is the missing-row interpretation and why no separate search over orders or invented IDs is needed. This uses the spare name and tie-order assumptions. It does not establish realizability for content-addressed objects.

## Algorithms

Test a proposal with the single-target completion criterion from 03 implemented in 30-reader. Initialize the upper bound from frozen 30 frames. Find mandatory rows by testing each proposed row's removal from the full universe. Solve the transversal problem on accumulated obstructions by branching on the smallest unhit set, bounding by disjoint packing. For each insufficient proposal shrink P by trying restorations until inclusion-minimal, and add it. Each new obstruction excludes that proposal. Stop on matching bounds, a sufficient minimum transversal, or an explicit resource cutoff. Without cutoffs this terminates exactly on a finite universe.

The first run exhausted per-pair caps on 347,124 and 377,280. Lower bounds were only 19 and 37 against 58 and 68. Transfer the topological DP from 31. Both pairs are incomparable and their winner w must be visible from both in the default completion. Require the two bits when processing w, every singleton obligation, and that no unilateral row stays pending. Drop all competing-score constraints. This relaxation is a rigorous lower bound. The saved Git topological order had at most seven waiting vertices on these instances. Of equal-cost states retain the one closest to the prior certificate. Just 5,939 total signature visits gave 58 and 68. Both plans passed the full score verifier.

## Checks

Python 3.13.12. Exhausted every edge subset in one fixed topological order for two to four vertices and every ordered pair, 820 instances, 6,816 row subsets and 1,422 minimal disagreements. Direct tests confirmed pruning and frontier equality, and brute minima matched. IDs follow the integer order in these small controls.

For Git all 106 natural merge-parent pairs at unit weights use lexicographic full Git IDs ranked from zero. Initial solver used 5,890 certainty calls on 1,443,997 vertex occurrences and 51,851 branch visits including the two limited runs. A separate audit validated 1,160 obstructions, applying the earlier stream predicate to the full graph with just the selected rows withheld. For 85 cases disjoint obstructions prove the full lower bound directly. For 19 more a separate include/exclude recursion on those obstructions, 492 states, proved the bound. For the last two only the singleton premises were needed for the topological proof. All 106 resulting byte frames were executed and agreed with full traversal. Total 438 bytes excluding queries and framing. Neither frame size nor producer cost was optimized. Provider reads are counted callbacks in Python. The minimum assumes the observer and oracle above, no cross-query cache and independently supplied advice.

No Slot change. Clean Vepo 2bb27f6. Git d6036f206787580a4b0f6d8548b43e1579589ecf. Delta 118671d3c3d9573e8e4b50c4c858b9649d3e8da6f63f0512aa17f8ec3456f538. From the assigned Slot set X to the Algebra Experiments directory. Use assertions and pipe failure propagation.

    AL="$X/32-hitting"
    export PYTHONPATH="$PWD/research/delta-algebra:$X/26-frontier:$X/29-cert:$X/03-completions"
    python3.13 -B "$AL/solve.py" | diff - "$AL/tiny.txt"
    python3.13 -B "$AL/solve.py" git | diff - "$AL/git.jsonl"
    python3.13 -B "$AL/frontier.py" | diff - "$AL/frontier.txt"
    python3.13 -B "$AL/audit.py" | diff - "$AL/audit.txt"

No timing or inference cost estimate. Redirect effort toward shared work, where independence may expose much larger gains than optimizing each proof separately.

Evidence manifest SHA-256 54f67f0c606e8b72bf116ec2dbdde404085fe824b6c894f7b6ec19bdd1615087.
