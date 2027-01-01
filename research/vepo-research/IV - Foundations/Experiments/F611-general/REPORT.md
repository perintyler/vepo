# Exact robust panel cost for arbitrary interval demands

Saved e75a4cc97bf289e8d9104cdfe6cc6953f8573699d267272d3e2b585f2bc55397, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence ae3532c57ea9a18ce5783e05595d07c1737484c7ff6995a9e5151f4c5bec491c.

There are n physical snapshots and any pair can be compared. For each prescribed contiguous set A in their common circular order require a crossing matching of size d_A. This is exactly the separation condition for arbitrary failures of incident outputs in F610 by [Kőnig's theorem](https://arxiv.org/abs/2009.03780). For linear snapshot order a pair of possible transitions i<j yields A={i+1,...,j} with neither extreme present. First reject any d_A>min(|A|,n−|A|).

Let w be the minimum number of distinct vertices meeting both sides of every split at least d_A times each. If w is even or w<n, the optimum is ceil(w/2) edges. Every feasible graph uses at least w vertices. On a minimizing set enlarged to even cardinality by one unused vertex if needed, pair opposite vertices. Every split has at least d_A matching edges because the smaller selected side is a contiguous arc.

Suppose w=n odd. Let q be the smallest odd size of a set U such that on every split, the sum of the smaller-side sizes separately inside U and its complement reaches d_A. Then the optimum is

    (n+q−2)/2.

Indeed any feasible graph has an odd component. It witnesses the condition since no edge leaves the component. It takes at least its size minus one edges, plus at least one per two vertices outside because all vertices are forced. Conversely take such a U and combine the F610 path on U with the opposite pairing on its complement. Each independently achieves every smaller-side bound. A singleton U would contradict w=n. Sol independently checked both directions.

For a polynomial algorithm, for each candidate size z constrain binary vertex indicators to sum to z. For w the sum x inside A must lie between d_A and z−d_A. For the odd case z=q expanding the sum of minima gives

    ceil((d_A−n+q+|A|)/2) ≤ x ≤ floor((q+|A|−d_A)/2).

Complement wrapping arcs when needed. With prefix counts these are integer difference constraints as in F609. Feasibility and a solution follow by shortest paths or obstruction by a negative cycle. There are at most O(n) trials.

## Extreme linear benchmark

For every distinct pair of possible transitions demand its maximum physically possible separation. With n≥3 snapshots the optimum is n/2 for even n and n−2 for odd n. For n=2p even, an internal interval of p snapshots forces all endpoints. For odd n=2p+1≥5, every interval of p consecutive interior snapshots forces all its members. An interior interval of p+1 forces its complement including both extremes. For a feasible odd set U of size 2h+1 the p-windows contain ≤h members and the (p+1)-windows ≥h+1. Comparing nested windows forces internal indices 1..p−1 and p+1..2p−1 into U. Hence |U|≥2p−1. Take these plus index 0. All p-windows have p−1 members and (p+1)-windows have p members. Every shorter internal interval extends to a p-window and every longer contains a (p+1)-window. This suffices on both components and gives n−2 edges. The three-snapshot case uses one edge. Adjacent possible changes cannot withstand even one lost distinguishing snapshot, no matter how many comparisons.

Python3.13.12 -B offline.py compares all graphs and all canonical capacities for n=3..5 by downward closure over 7928 feasible demand vectors, including the linear extreme. 602376 inclusive units. Inference unknown. Next implement the optimizer with a resource guard and independent checks of the physical matching constraints.
