# The cost of forgetting order

For n independent pairs of sender jobs x_i,y_i consider orders with each x_i before y_i. A and B index completed x and y respectively. A state-only approval function must return B ⊆ F(A,B) ⊆ A. Count one change whenever this set changes. Allow arbitrary functions between the bounds, without even requiring monotonicity.

Choose k uniformly from 1 through n. Choose a uniform k-subset, run its x jobs and then its y jobs, then the remaining x jobs and then the remaining y jobs. Each block is independently uniformly ordered. An online sender with history averages 2 − 1/n changes. Each nonempty batch needs a change, and granting all available approvals at the first y in each batch attains it.

**Theorem.** The least expected state-only cost is (n+1)/2, even for a distribution over valid functions independent of the input order.

For each cell 0 ≤ b < a ≤ n charge two potential transitions.

* In split b consider the second x block entering sizes (a,b). For b = 0 use the first x block of split n.
* In split a consider the first y block leaving sizes (a,b).

Both sample a uniform nested pair of sets with these sizes. Conditional on that state, the entering x and exiting y indices are each uniform on A minus B. Couple them to the same i. If i is approved at this state, the entering edge changed the answer. Otherwise the exiting edge must change it. Thus their conditional probabilities sum to at least one. Every charged position is distinct within its split, including the two different blocks of split n. Sum over n(n+1)/2 cells and divide by n. Average again over any prior choice of function.

Grant only B until the last x, then grant everything. The cost is k+1 for k < n and one for k = n, giving equality. Off these paths grant the intersection of completed x and y until all x are present. This gives a monotone rule on every subset.

## Arbitrary static messages

In DELAYED take x and y independent even within pairs. A third team has jobs z_i requiring y_i. Each receiver target t_i needs x_i and z_i. Inspect only the sender to receiver channel. For a given label define F by asking the receiver at empty local state about each t_i using the third team's current label on {z_i}. When i is in B this query is realizable with all fresh labels, so it must allow. If x_i is absent, extend the sender state by y_i if necessary and use its previous label, with fresh evidence of z_i. Stale safety forces denial. This proves the sandwich without assuming a vote encoding. Any change to F requires a changed label. The attaining rule above, with full information on other channels, is safe and fresh-exact. This reduction needs sender-only static labels and correctness on off-distribution ideals. It prices one channel. Relaying the y jobs elsewhere costs additional messages.

## Checks and limit

distribution enumerates the two-batch law using integer weights. A separate oracle enumerated all 2 and 64 sandwich functions for n = 1,2 and all 8,000 monotone functions on the restricted states at n = 3. The minima in weighted changes were 1/1, 12/8 and 216/108. Online totals were 1/1, 12/8 and 180/108. Run python3.13 -B -m unittest test_oblivious.

On d6036f206787580a4b0f6d8548b43e1579589ecf private_pairs seeks this obstruction for positive votes only. For each selected target reserve two private maximal sender prerequisites, one direct and one indirect. Require neither in any other selected target's prerequisites. Finish the unreserved prerequisites of selected targets first. They form an induced sender ideal by maximality and privacy. The reserved jobs are incomparable, and all the selected windows now have the required form. This witnesses a subproblem only. Other votes can already force changes on the same edges.

For CHANNELS assignments with 2,4,8,16 teams, the largest numbers of individually flexible windows on one channel were 2,2,3,2 for bands and 6,4,3,1 for random. Greedy extraction found only one private pair per best channel in all eight cases. This gives no evidence for a large gap on the measured software. It does not exclude larger packings.

Sun Dec 20 00:14:38 UTC 2026 parent 3b163e74e099a4ed33f4317a1d6c03d09bb34bc78f119c43bea1a187db54826a new 0c99da73489d1a3c0cda086ba87d904f7c5a7220852fd548379b43c77e49512e op 3470. Clean CLI MCP 2bb27f6. Verified 562 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 580 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol oblivious_review obtained n/2 before folding the extremes. The pilot import failure is preserved. Next account for all relay costs. Like ONLINEVOTES this compares to hard deadline batching. Here the change is a distributional lower bound for static state via paired entering and leaving edges.

Evidence manifest SHA-256 eea118df4845b619f9a3817c424dda0436de0f12cb171db965213b0b6c9ad151.
