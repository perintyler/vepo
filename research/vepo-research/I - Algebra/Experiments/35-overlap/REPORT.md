# The cost of independently optimal proofs

For a portfolio of distinct unordered pairs on N actual vertices, compare the union of individually shortest read certificates to a globally shortest joint certificate. Tips of each queried pair are incomparable and have exactly one common direct parent. Even with unique individual optima, the worst-case ratio is Θ(N^(2/3)). If both directed degrees are at most two it is Θ(√N). This qualification matters for the exact equality on real history in 34.

Open a named vertex to reveal all parents at cost one, moving from child to parent. Tips are initially named. The answers must survive all finite acyclic completions of unknown rows without degree promises. On the specified instances a certificate for each pair must open both tips and force incomparability. Its known unique common direct parent then minimizes every positive weighted sum of distances. As in 31 a row reached from just one tip through opened rows must open. This condition also suffices. Joint cost measures the distinct rows opened. A row shared among queries need only be opened once.

## Upper bounds

For s participating tips and m queries, joint size J≥s. Each individual optimum costs at most J since a joint proof can be restricted to discoverable rows for that query. Thus the ratio is at most min(m,N/s). Now m≤s². Under both degree bounds a tip can share each of its at most two direct parents with at most one other tip, hence m≤s. Balancing yields the bounds. Compare [Min-Rep](https://sites.rutgers.edu/guy-kortsarz/wp-content/uploads/sites/855/2022/07/Label-Cover-instances-with-large-girth-and-the.pdf), where a global choice of representatives witnesses many pair relations. Here the representing sets arise from the need to rule out alternative DAG completions.

## Dense lower bound

Query every pair among s≥3 tips. Each tip points to a private chain of 3s vertices and to the same vertex u. From u one branch per pair has s vertices and ends by pointing to the starts of exactly those two private chains. A global branch of s+1 vertices ends by pointing to every private chain start. A pair can open its tips, u and its own branch, cost s+3. No proof that cheap can consume an entire private chain or use the global route. To stop before a private chain ends, its start must become common, since no later chain vertex has another incoming edge. Only one pair branch can finish, and it must cover both starts. This proves uniqueness.

The independent union uses s+1+s·binom(s,2) rows. The joint proof using all tips, u and the global branch costs 2s+2. To improve it no private chain can finish and no global branch can finish, so at least two complete pair branches would be required, impossible at that budget. N=Θ(s³). Sol overlap_review also derived pair routes, correcting the initial reversed direct-parent convention with a shared dispatcher.

## Binary lower bound

Take k disjoint pairs for powers of two k≥2. In each pair both tips point to its own common parent uᵢ and the first additionally points to a 4k-vertex private chain. From uᵢ a local path of k vertices points to a join jᵢ that leads to that chain start. The other outgoing edges from the k common parents feed a binary merge tree into a shared trunk of k+1 vertices. From its end a binary fanout reaches every join. Each directed degree is at most two. All private starts have one incoming tip edge and one join edge.

An individual proof opens its tips, common parent, k local vertices and join. Any equally cheap proof must reach the chain start via the join because it cannot pay for the private chain. Even the trunk alone costs more than the k local rows available. Thus every local route is forced. Their union costs k(k+4) on N=Θ(k²) vertices. Opening all tips, common parents, merger, trunk, fanout and joins costs O(k). This simplifies a second construction from overlap_review. Extra unused vertices or longer private tails interpolate instance sizes without changing the order of growth.

## Verification

The exact topological DP propagates one reachability bit per tip. At each vertex skip if no marks, force opening if any query sees exactly one marked endpoint, else branch. For equal remaining signatures keep minimum cost and sum multiplicities on ties. Every future decision depends only on those marks. Exact checks for dense s=3,4 and binary k=2,4 visited 27,540 states and confirmed all individual minima unique. Joint optima respectively 8,10,12,26, with two joint optima at k=2. All graph constructions through dense s=7 and binary k=16 gave valid individual and joint answers from 30-reader. All 945 single deletions on 85 individual proofs failed. Binary k=16 used 320 rows independently versus a joint plan with 110. No claim of exact joint minima at larger scales.

Python 3.13.12, clean Vepo 2bb27f6, unchanged 118671d3c3d9573e8e4b50c4c858b9649d3e8da6f63f0512aa17f8ec3456f538 on d6036f206787580a4b0f6d8548b43e1579589ecf. From Slot with AO this folder

    PYTHONPATH="$PWD/research/delta-algebra" python3.13 -B "$AO/cases.py" | diff - "$AO/result.txt"

Inference costs unknown. Next study storage capacity and verification order. The degree-restricted result assumes the direct winner, which also limits the number of requested pairs. Removing this premise is open here.

Evidence manifest SHA-256 a31efba50a1bcd1e4ee6a3ec59278f7ce68d1d127bdd68fa554e0e1eca26f7ba.
