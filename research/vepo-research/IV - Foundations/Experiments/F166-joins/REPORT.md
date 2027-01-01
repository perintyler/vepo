# Rejoining dependencies turn two-wave pricing into a cut problem

Every vertex in a finite DAG is an independent arbitrary unknown function of the ordered outputs of its parents, with q possible output labels. A root is an unknown constant. One request names a vertex and one tuple of arguments. Require every realized output. In a fixed assignment each vertex is evaluated in its designated wave on every input possible given prior replies. Prices per entry may depend on the node.

## One target and simultaneous attainability

For each target v, treat all strict ancestors with wave at least its wave as independent sources by deleting edges into them. Retain all other ancestral edges. Let k_v be the maximum number of vertex-disjoint paths from these sources to the distinct parents of v, allowing paths of length zero. Count vertices at both ends against disjointness. The exact single-target maximum number of requests at v is q^{k_v}.

Indeed any pending output can be chosen independently by choosing the corresponding function to be constant. An earlier vertex has been tabulated wherever it can be needed. Hence all possible argument tuples are exactly the image of the source product under the earlier functions. A vertex cut of size k_v exists by the vertex form of max flow and limits this image to q^{k_v}. Copying along disjoint paths attains it. The empty tuple at a root costs one request.

For prime-power q greater than the number of targets the individual maxima hold simultaneously for some functions. Assign formal linear combinations of parent labels over the field of q elements. In each target's cut graph build the transfer matrix from independent sources to parent values. A square minor of size k_v is a nonzero polynomial because routing on the chosen paths realizes an identity submatrix. It has degree at most one in each individual edge coefficient. Holding all other coefficients fixed formally, varying that coefficient contributes an outer product of the upstream input vector and the downstream response, since the graph is acyclic. Two columns using that same update give zero determinant. Multiply the selected minors across targets. The product is nonzero with individual degrees below q. By successive univariate interpolation it is nonzero at some field point. This argument also works if each coefficient occurs in fewer than q selected minors.

This is a transfer of [Koetter and Médard's algebraic network coding](https://www.mit.edu/~medard/mpapers/An%20AlgebraicApproach.pdf) to pricing one schedule with distinct sets of pending vertices and sources. All conversations use the same actual functions. The possible completions justifying evaluation of particular argument tuples can differ across targets.

## A binary obstruction and exact weighted price

Let two pending bits feed n earlier binary relays. Evaluate one later job for each edge of an undirected simple graph G on the relays, with positive edge weight its query price. Let W be total weight and C the maximum weight of edges across three color classes. Then the maximum joint price of these jobs over all relay functions equals

    2W + 2C.

Sol join_gap supplied the complete-graph argument. Up to complement a nonconstant function on four inputs is either one of three balanced partitions or one of four singleton partitions. A constant can always be replaced without decreasing any pair image. Identical partitions yield two outputs, distinct balanced partitions yield four, all other distinct pairs yield three. Replace a singleton by the balanced class of least incident weight among already balanced neighbors. With balanced incident weight b this gains at least b−2b/3. No other incident pair loses. Repeat. Now each crossed edge earns four and each monochromatic edge two. Balanced classes are realized by the two bits and their sum modulo two. This proves the formula including nonlinear maps.

For a complete graph on n=3a+r relays, 0≤r<3, minimizing same-class pairs by equalization gives 4 binom(n,2)−3a(a−1)−2ra. Four relays need at most 22 across the six pairs. Three or fewer can realize all pair maxima. The relation to coloring is familiar from [two-message combination networks](https://arxiv.org/abs/1901.01058). Here even the optimum sum when not all demands can be met has a cut formula.

## Adaptive optimization inherits the difficulty

The same number controls the unrestricted two-wave optimum. Take unweighted G with n relays and M edges. Prepend L independent binary roots supplying the same tuple to each of the two pending bit functions. Choose L logarithmic with 2^L>L+2+4n+4M. All queries have unit price. Then the exact minimum deterministic worst-case total is

    L + 2 + 4n + 2M + 2C.

In wave one query the roots and every relay table. In wave two query the two bit functions at the realized tuple and every edge job on its joint image. Conversely, if first-wave requests to the two bit functions cover the union of all root tuples, they already exceed this budget. Otherwise set the roots to an omitted tuple. Both bits remain independently variable at the last dispatch, even if some roots have yet to be requested. Choose maximizing relay functions. All relay entries must be covered by the end, as must every edge argument in those relay images, since the last batch cannot adjust to any final answer. Missing a needed entry permits changing its output on two indistinguishable completions. Each root and each bit function must also be queried at least once. This proves equality.

Alternatively one root and two bit functions with query price P>4n+4M+1 each suffice for maximum indegree two. Any advance request to either bit function lets the adversary choose a root label forcing two payments there, exceeding the candidate cost 1+2P+4n+2M+2C. Without any such advance request the same lower bound applies.

Consequently computing the exact optimum is NP-hard. Equality with the separate maxima detects [graph three-colorability](https://www.sciencedirect.com/science/article/pii/0304397576900591). This reduction tests a large worst cost, so it does not identify the decision problem of meeting a small budget with three-colorability.

## Amplification

Use k independent blocks of two pending bits and four relays. For every choice of one pair per block create a job on the resulting 2k inputs. In the fixed two-wave schedule that tabulates all relays first and requests the bits and jobs second, possibilities factor across blocks. Summing over pair choices gives the product of the block sums. Thus the job cost is at most 22^k, attainable simultaneously, compared with the estimate 24^k from separate cuts. With the bits as roots add 18k requests to each total. The ratio is unbounded, with growing fan-in and exponentially many jobs. To make the schedule optimal among arbitrary two-wave protocols, precede the bits by L shared binary roots with 2^L>L+18k+24^k. The omitted tuple argument still applies, adding just L to both totals.

## Evidence and limits

Run python3.13 -B check.py, seed 166. All 16^4 relay tables on four vertices and 36 weighted cases through five vertices (using complement symmetry) agreed with the cut formula. Also checked small complete graphs and printed the amplification arithmetic. Count 443617 candidate assignments. Model inference costs unknown. Saved 7f9aaf7aa856df152396b632665f0168e6460c5502efb3f738a980afb74d8737, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. No Slot edits. EVIDENCE.sha256 digest f9567f5da117443c6813342aea92ea8787dc24bb8756f2ebf6980f6f3991ca9f.

Next test whether sibling hedging can even break the two-wave fixed assignment optimum after introducing joins.
