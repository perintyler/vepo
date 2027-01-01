# When the last integration history saves the most verification

Use F231. There are m≥1 residual local verification patterns. The constraint digraph has chromatic number q after forgetting directions (minimum direct states) and dichromatic number d (minimum complete histories). Let V(R) be the minimum total states inspected along at most R histories. Computation and the cost of passing through uninspected states are outside the model.

Always V(R)=q for R≥q, and no plan exists for R<d. For d≤R<q we ask for the maximum of V(R) over projects with the stated parameters. The following two formulas are exact. Every lower witness can be realized with disjoint two-change scopes in a height-two prerequisite order using F231 and assuming the other patterns already have valid receipts.

**One history possible.** If d=1, write m−q=a(q−1)+z with 0≤z<q−1. Then

    max V(R) = m − a(R−1) − min(R−1,z).

**Multiple histories necessary.** If d≥2 and m≥dq, write m=u q+v with 0≤v<q. Then

    max V(R) = m − (R−d)(u−1) − min(R−d,v).

In particular for m=12, q=4 and d=3, three histories can require twelve probes but four always suffice with only four probes. Thus at fixed history budget a single additional independent replay can remove most of the state checks. In general at R=q−1 the ratio to q can grow without bound. This argument uses feasibility of a common probe for every arc-free class. It does not depend on observed build timings.

## One acyclic class

Fix a topological order and read the q colors of a proper coloring. F231 upper bounds V by the optimum number of misses for the word with R initially empty unit cache slots, loading a missed symbol into a slot. A request cannot bypass the cache. Equality holds in the complete ordered multipartite graph with every unlike pair oriented forward, because runs of the same symbol in each assigned subsequence are exactly what can be consolidated.

There are m−q reuse intervals. For each two consecutive occurrences of one symbol take the strict interior of their positions. A set of reuses can be preserved iff at most R−1 selected interiors overlap at any request. The requested symbol needs its own slot. Conversely retain every page promised across this step, using a remaining slot for the request, starting new commitments there as needed. Empty interiors are automatic hits. Compare the [offline interval formulation](https://cs.uwaterloo.ca/research/tr/2012/CS-2012-15.pdf) and [maximum coloring of intervals](https://graal.ens-lyon.fr/~abenoit/algo09/k-coloring.pdf).

The maximum hits equal the minimum of

    (R−1)|S| + number of reuse interiors missing S

over sets S of positions. Indeed maximize the sum of variables in [0,1], one per interval, with load ≤R−1 at each position. The incidence matrix has consecutive ones in each column. It is totally unimodular by signing any subset of ordered rows alternately. Adjoining variable bounds preserves this property. The primal and dual thus have integral optima. The dual covers each interval by purchasing positions at R−1 each or paying one for that interval. Repeated purchases are unnecessary. This also proves the identity when R=1.

Each point lies in at most q−1 interiors, since the requested symbol cannot occupy one. Thus with |S|=s, the expression is at least

    (R−1)s + max(0,m−q−s(q−1)).

Minimizing over integers gives a(R−1)+min(R−1,z). In a cyclic word through q symbols the interiors are consecutive windows of length q−1, with start positions increasing one at a time. Each consecutive group of q−1 windows shares a point, and so does the remaining nonempty group. Buy one point per full group and take the cheaper option on the remainder. This proves equality. Sol cache232 obtained the cyclic rounding expression independently by farthest-future eviction, with the general upper proved here via duality.

## Several acyclic classes

For an upper bound, first color properly with q colors. Give R−d histories to the largest R−d color classes, spending one state each. After their removal the remaining vertices can still be partitioned into d acyclic sets. Pay at most one state per remaining vertex. The smallest saving occurs at balanced class sizes u and u+1, proving the upper formula.

For equality, make d disjoint words, each L=floor(m/(dq))≥1 cycles through all q symbols followed by between zero and q further positions in cyclic order. Rotate the starting points so the extra positions are segments of one circular sequence concatenated in order. The total frequencies are balanced. Within each word impose the ordered unlike arcs from the first proof. Between words impose both arcs whenever the symbols differ. The chromatic number is q, and the dichromatic number is d by the d words and a bidirected clique using one distinct symbol in each.

Any history meeting multiple words can serve only a single symbol because of the bidirected arcs. Consolidate each such global symbol in one history and let g be their number. Giving all occurrences of each global symbol to that history only helps. Since R<q each word still has at least one symbol and needs a local history. Thus g≤R−d. At most R−d−g extra local histories remain.

After deleting the global symbols, each word is cyclic on x=q−g remaining symbols with length Lx+e, 0≤e≤x. Its single local history costs every remaining position. By the first formula for cyclic words, each extra local history saves at most

    ceil(((L−1)x+e)/(x−1))

states. This is at most 2L−1 for e≤x−1 and at most 2L for e=x since x≥2. Every remaining symbol has frequency at least dL, so dedicating a global history to it saves at least dL−1≥2L−1. If some e=x every remaining symbol has an extra occurrence and saves at least 2L. Hence no allocation of the extra local histories beats dedicating the same number of additional distinct global symbols, possible since R<q. Balanced frequencies give the claimed sharp value.

## Evidence

Python 3.13 -B exact.py checks the one-class formula on every word up to relabeling through length eight on at most six symbols including repetitions. coupled.py enumerates all subsets of global colors and local allocations for the lower family through q=7 and m=dq through 2dq. graphs.py independently solves the underlying directed partition problem on selected instances through twelve vertices, using m+1 to mark infeasibility. Counts 20935+15702+27200 structural cases excluding inner loops. Inference unknown.

Saved 980f19b83994270fed054fd7d96e8a8ef09516be88a5c43d60874ffee3c410d7, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 0859b92ea7fe3d02d64517cb8a20baa3ce2307431decf2b823bb367b2616ac0f. No priority claim. The resource here is a replay containing states selected by a controller. The paging equivalence does not itself describe native Vepo cache performance.

Open for d≥2 and m<dq is the exact sparse law. Next implement the directed solver, verify witnesses independently and test its reuse on actual immutable source names.
