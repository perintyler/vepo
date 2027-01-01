# The probability barrier between exact contingency tables

Saved 017e3d52cd8026593a0dfaf9e33f8126035c4c5f572ccc6bcb3379d12c7c746b, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence c00f165ae7ccae0f112916e07e39e50d670e899a64b134c58ac75e22057dad20. The F343 two-success gate charges unresolved probability after n−1 probes. An explicit contingency table is a rooted spanning tree pointing to its root, with a distinct root symbol. Its risk is all singleton mass less root mass plus total pair mass on tree edges. All masses here are unconditional. Endpoint optima can be chosen arbitrarily. Each intermediate table must be valid and changes at most K entries per step. Recompiling the implied probe order is free in this model.

**Theorem.** For 2≤K<n, worst over laws and optimal endpoints of the minimum peak excess risk is Θ(1/(nK)). The upper bound covers different underlying minimum spanning trees as well. K=1 cannot change roots and K≥n needs no excess. This result is for deterministic deployed policies, with no bound on the number of transitions. Our construction takes O(n²) transitions.

## Necessity

Take path 0,...,n−1, roots at its endpoints, singleton mass 1/4 each. Divide 1/2 equally among m nonpath pairs meeting the first K vertices. Here 1≤m≤nK. Below min(1/4,1/(2m)) excess, both root choices are confined to the endpoints and every edge from i to i+1 for 0≤i<K is forced across its prefix cut. Switching endpoints changes at least K+1 entries. Sol path356 gave the same obstruction with restricted roots. The singleton term enforces that restriction.

## Constructing a low barrier

A useful known fact from [arborescence reconfiguration](https://arxiv.org/pdf/2107.03092) is shortest fixed-root transformation. Process the destination in increasing distance to its root, installing each desired pointer once. Its destination already reaches the root along finalized pointers. No cycle forms. Every intermediate uses the union of the endpoint edges. We add a bound on how much extra probability that union must carry, and handle weighted ties with constrained changes at the root.

First consider rerooting an arbitrary tree of h vertices from a to b with pair mass at most one. We claim peak edge cost at most its original cost plus 32/(hK). Treat the root entry as a placeholder, which can alternatively be a pointer to an external sink. If h≤K switch directly. If h=3 and K=2 force edge ab, switch, and restore. These phases use the fixed-root construction and cost at most one extra.

For K≥3, h>K, if the path already has ≤K vertices simply reroot it. Otherwise take the first and last s=min(floor((K−1)/2),floor(h/4)) path vertices. Among the h−2s remaining vertices some v has incident weight at most 2/(h−2s). Connect v to its cheapest neighbor in each group. The sum is at most 2/((h−2s)s)≤32/(hK), since s≥K/8. These two edges with portions of the original path give a simple path of at most 2s+1 vertices. Extend it to a spanning tree using only old edges. Migrate to that tree with fixed root a, reroot along the short path, restore with root b. The union bound above applies in both phases.

For K=2 and h≥4 select distinct x,y outside a,b minimizing the sum of the weights ax,bx,ay,by. This sum is ≤2/(h−2) by averaging. Extend the path a,x,b,y with old edges. Orient toward a, so y points to b, b to x and x to a. Switch only the two entries a and b, making a point to y and b the new root. This gives path x,a,y,b oriented toward b. Restore as before.

Finally change one optimum tree to another while keeping the root fixed after any required initial rerooting. Insert a missing destination edge xy. Its fundamental cycle contains an old edge crossing the cut of the destination tree minus xy. Such an edge is absent from the destination. Minimum cost in both trees forces equality of its weight w with that of xy. Exchange to gain a destination edge. Let B be the component away from the root after deleting that old edge, size h, with old external pointer from u and new one from x in B. Only B needs to change. If h≤K switch at once. If K<h≤n/2 use fixed-root migration in the full tree paying at most w extra. Every pair across this old cut costs at least w, so w≤1/(h(n−h))≤2/(nK). If h>n/2 reroot inside B by the preceding construction, with the root symbol denoting the corresponding external pointer of cost w. When u=x change only that pointer. Extra cost is bounded by 64/(nK) throughout. There are at most n−1 exchanges.

## Evidence and limits

Python3.13.12 -B offline.py reproduces first.txt. Exhaustive bottleneck connectivity for the path witnesses on n=3..5 at all nontrivial K, versus zero charge control, attained exactly the displayed lower threshold. 408968 units including replay, counting candidates, unordered comparisons and table activations with adjacency. Inference unknown. No wall-clock or concurrency guarantee. Next isolate when migration between optima costs exactly zero.
