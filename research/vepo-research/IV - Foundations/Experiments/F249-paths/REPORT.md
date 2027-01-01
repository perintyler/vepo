# How long is a safe reordering?

Use F247 with h ordered checkpoints, m≥1 free actions, arbitrary prohibited prefix patterns involving at most two free actions, and legal endpoints. Count adjacent swaps. Let K denote ordinary inversion distance between the endpoints and D the number of free-action/checkpoint pairs reversing order. If the endpoints are connected then

    K ≤ shortest safe distance ≤ K+(m−1)D ≤ mK.

A shortest route exists crossing each disagreeing free-action/checkpoint pair once and never crossing the others. It can still have quadratic length at linear K.

## First crossings suffice

Project to F247 membership bits. From any legal route keep only the first flip of each differing bit. Each retained prefix is a valid assignment. Indeed, if a clause could fail during this new sequence, it must have two changing literals, one becoming false before the other first becomes true. It would have failed at that very first loss in the original sequence. A literal held fixed cannot cause this problem since both endpoints satisfy the clause. Compare the [Boolean shortest reconfiguration problem](https://doi.org/10.1007/978-3-662-47672-7_80). Here the objective charges also the swaps suppressed by the Boolean projection.

Lift any such bit order by moving the crossing action directly to the boundary of its current gap, swapping it with that checkpoint and leaving it at the near end of the next gap. These swaps are valid by F247. At the end sort within each gap to the target using exactly the remaining inversions.

To see why the lift can preserve optimality, consider a pair of free actions x,y. Record their initial order. For each checkpoint that both must cross in the same direction record their order immediately after the first of the two first crossings there. Append their target order. The intermediate signs are determined by which action crossed first. Shared checkpoints occur in travel order, even on a wandering route, since each action first reaches successive checkpoints in that order. Every path inducing this bit order pays at least the number of changes of sign in the resulting list.

In the canonical lift this lower bound is exact. A swap of x and y during a boundary move occurs only when one passes the other on its way out of their common gap. If the other must follow it across that checkpoint, the new order is the recorded sign for that checkpoint. Otherwise their new order is permanent since their gap positions thereafter separate and never reverse. For instance when x exits to the right, y either follows or ends on the left of that checkpoint, while x can never return. At a shared crossing the sign is therefore obtained with at most one swap since the previous recorded sign, and any remaining disagreement is sorted once at the end. The argument includes pairs with opposite travel or a stationary member. Summing these charges and D proves the shortest-route claim.

For a pair with L shared checkpoints, the excess over its ordinary inversion indicator is zero for L=0 and at most L+1≤2L otherwise. Summed over all pairs, 2L charges at most m−1 per crossing. This proves the bound, which also holds for any canonical lift of a monotone feasible bit order.

## Linear distortion is necessary

Take one checkpoint t, ordered lists X,Y of sizes p,q and another action b. For each x in X forbid t last among x,b,t. For each y in Y forbid t first among y,b,t. Consider

    X Y t b    to    b t X Y.

All X must leave before b enters. All Y must leave after it enters. Hence immediately before that entry every Y precedes every X. All pq pairs have to reverse twice in addition to K=2(p+q)+1 ordinary inversions. This suffices. First move X past Y while preserving both internal orders, then move t left past X, move b left past X and t, move t left past Y and finally restore the target internal orders on either side. The actual cost is K+2pq. With balanced lists the ratio grows linearly. Sol distance249 gave a separate example with K=8 and legal distance ten, verified by breadth first search.

## Can we meet K exactly?

For one checkpoint, crossing orders are constrained by the two-literal clauses on changed bits. Each relevant clause enforces that its new true literal flips before its old true literal goes false. For every pair crossing in the same direction whose relative order agrees at the endpoints, require the first crossing sign to agree too. These are additional precedences. With only one checkpoint all other free pairs automatically pay their ordinary cost. Thus existence of a K-swap route reduces to acyclicity. Equivalently repeatedly choose any legal canonical crossing whose every swap reduces the target inversion count. This is just removing a source in that precedence system. A violated extra precedence would require passing a same-direction action with preserved endpoint order, and previously unflipped actions keep their relative order until one moves.

For multiple checkpoints a local choice can waste work. Take x y t u v to t u v y x with t<u<v, forbidding y present without x only in the gap after u before v. First crossing y over t can meet K=7. Instead moving x first reaches y t x u v after two target-improving swaps, yet this state still needs seven swaps. The later gap forces x before y at the u boundary. This is a failure of greedy optimality. Connectivity itself is decidable by arbitrary legal monotone crossings since the original two-literal clause precedences alone suffice.

## Evidence

Python 3.13 -B test.py, greedy.py and small.py, seed 249. Compared ordinary breadth first distances to restricted optimal lifts across 570 generated systems on two to four free actions and one to three checkpoints. Every reachable pair agreed including 336 detours. Reusing those cases, the target-improving greedy method missed 19 direct routes at three checkpoints, none at one. Direct enumeration verified the displayed examples. Total 169611+123267+120 structural cases excluding local loops. Inference unknown. Saved 9b6c3baac2e460a02d13bd9c3533d00c343451a3186ad8fd18f4517f55c51414, Git base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 6ec75ce31206da17fd89304ea9574b2e453dcce4ede6448edf67ecafe7f6977c.

Next implement route planning and path verification with independent small-instance distance controls.

