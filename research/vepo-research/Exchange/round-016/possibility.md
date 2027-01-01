# Hard synthesis with two edits per file and three copies per choice

Consider the unbounded mathematical version of the actual line_edits compiler and synthesis45 objective. Choose a hunk mask satisfying its lexical clauses, minimizing the sum over files of LF-record insertion and deletion distances to a given target. Threshold decision is NP-complete and minimization APX-hard even when

- each changed file has two independent replacements, each one old line versus three new lines
- all clauses are paired implications equating copies of a decision
- every equality class has at most three sites, and each file can realize all four local choices.

With at most two copies, the same two-site, equality-only domain admits a polynomial exact algorithm. Five root proofs in synthesis45 therefore do not extend to a general efficient search guarantee. The claim is about asymptotic explicit inputs with the implementation caps lifted.

## Construction

Take a simple subcubic graph with m edges. Ignore isolated vertices. Each edge gets one Rust module with two incidence sites, separated by the single shared line // gap. Old sites are inert one-line comments // left and // right. A new site consists of a single line declaring a fresh public function incN and, in its body under if false, calling the other incidence functions at the same vertex by qualified module names. Follow that line by two identical // mark lines. Every line ends in LF. Include one unchanged library module list. Each target edge module consists of exactly two // mark lines. No need to execute a proposal. These are concrete source byte maps.

The sole common line in an edge's old and new words is its gap. SequenceMatcher on the tiny words produces exactly the intended two replacements. Each declared function is unique in the new endpoint and absent in the old. Every selected use therefore requires the new provider, and every such call is reciprocal. No other use keys arise. The resulting formula is a disjoint union of bidirectional cliques on the incidence copies of each vertex. The quotient identifies one free bit per nonisolated vertex. This also gives a commuting library as in verified Round 15 Algebra (92f12633cfeb48634958f35b924adb4c40a09f1d326c78e29c9dc5c48bec5edf). Flipping every copy of one vertex is an involution. Starting from zero these generators cover every legal state, uniformly if each generator is independently included with probability one half. One may encode bits as swaps of disjoint position pairs.

For k selected sites on an edge the source has 3+2k lines. Its LCS with the target has length zero for k=0 and two otherwise. Thus the costs for k=0,1,2 are 5,3,5. Every pair of endpoint bits can disagree locally. Simultaneously attaining those local minima is equivalent to bipartiteness. The global objective is

    5m − 2 cut.

Each crossing edge saves exactly two. For optimum cut C≥m/2, the minimum cost is at most 8C and cut loss is half the cost excess. This is an L-reduction with constants 8 and 1/2 from [subcubic Max-Cut, Alimonti and Kann](https://par.cse.nsysu.edu.tw/resource/paper/2016/160607/Some%20APX-completeness%20results%20for%20cubic%20graphs.pdf). Compare threshold 5m−2K for a cut of size at least K. Membership uses the mask and polynomial diff, lexical and distance calculations. The CPython matching rule has polynomial work since each emitted match consumes positions and scans a polynomial-size rectangle. No priority claim.

The transfer from Algebra is a limit on what to infer from efficient orbit comparison. Even a product of disjoint commuting binary choices with trivial local projections can have hard global distance optimization. We use a different objective from universal coordinate tests.

## Sharp easy side

For arbitrary word lengths, merge equalities, evaluate at most four local alignments per file and sum terms sharing their variables. Same-class pairs reduce to unary costs. With at most two sites per class the interaction graph has degree at most two. Each path uses a two-entry shortest-path recurrence, and each cycle tries both starting values before adding the closing edge. Independent components sum. This is linear after local tables and graph construction. In the hard construction the interaction graph is the original graph itself.

## Exponential failure even on separated triangles

For t disjoint triangles the current global branch-and-bound in synthesis.py may need exponentially many nodes despite width two. In fact it needs at least 6^t processed nodes for a completed proof. All unary projections are flat since either choice at either site extends to cost three. The unary cut bound G is 9t on every consistent restriction. The true optimum is 11t. The hard arcs have capacity one and a feasible closure has flow zero. Therefore no residual arc reaches the improvement threshold U−G≥2t. The residual pass uses only existing branch pins. A file adds two to the bound only if both sites are pinned equal. Otherwise its choices can disagree at residual minimization, since that pass ignores equality arcs.

Follow any one of the 6^t optimal assignments. Along its path at most one edge per triangle can be pinned equal. Termination on that path requires every triangle to have a pinned equal edge, or the inherited bound remains strictly below optimum. Those pins uniquely specify that triangle's optimal assignment since the remaining vertex must be opposite. Thus no closing node can cover two optima. Separate optimal assignments follow unique disjoint branches and the search has no component cache. This lower bound concerns that proof policy, even if an optimal incumbent were supplied. It is not a lower bound on all algorithms.

## Evidence

All 75 simple labeled graphs through four vertices, cycles of sizes five through twelve, K3,3 and the cube. All generated clauses, unary prices and checked intervals agreed. 25334 masks, 1183 direct source projections, 47074 scalar distance cells, 1172 cuts and 14163 residual visits. Original limits 32 nodes on small graphs and 64 on extras closed 81/85. For the twelve-cycle the optimum was 36 and the interval [36,40]. Separate dated extension with 1,2,3 triangles gave 23,159,979 cuts and optima 11,22,33. These are tiny direct controls. No compiler execution, native verification or timing. Sol edge_review independently verified an earlier version with one master file per vertex and an extra constant cost. The pairwise-call sharpening removes that file and is verified by direct rule comparison. Inference costs unknown.

CPython 3.13.12 deterministic. Unchanged private Delta d783ddb9fe01fe19b6c22a0318177e7e4093b4ca3e3d9fed98e11d2985ab3eba on Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6. From assigned Slot use bash "$E/replay.sh" with E the cut46 folder. Constituent probes executed separately and shell syntax checked. Evidence manifest 7a8de9bfacd3244c604c2ba73f9b339b175253404710f0dc95ce3f71876451ea.

Next derive local factors automatically without enumerating every mask of a long file. Can a solver isolate residual interactions after a failed one-cut proof?
