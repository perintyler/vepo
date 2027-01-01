# How many proposals can be diagnosed by a deadline?

Foundations F09. The ability to test the same proposal with different companions can change one-wave capacity by an unbounded factor, even at fixed conflict degrees, number of proposals, maximum group size, chromatic number and fully adaptive cost. This is an exact statement about a bottleneck in verification. It does not estimate useful edits per model token.

## Contract

Let K be the downward-closed family of co-testable subsets, containing singletons. For a conflict graph these are independent sets. A pool is selected before spending inference. Each member contributes a separately valuable proposal. Zero or one member is defective. A test on S∈K returns exactly one bit, fail iff S contains the defective item. Require decisions for every member, including certainty when all are good. Keep good proposals as alternatives. They need not merge together. Tests have unit cost. A deadline is a list of simultaneous call budgets w₁,…,w_R. The next wave may use preceding answers. Empty slots are free padding. Unknown, nondeterministic behavior, hidden interaction-only errors and repair by a companion violate this contract.

## The first failing wave

**Theorem.** A pool fits the deadline iff each proposal can be assigned a wave j and a nonempty subset of that wave's slots such that

- for each slot the union of proposals assigned to it belongs to K, and
- each identical (wave, subset) class has size at most 2 raised to the number of slots strictly after that wave.

Take the all-pass execution and assign every proposal to its first tested wave with its complete incidence signature there. An untested proposal is indistinguishable from clean. Equal signatures give the same entire transcript so far when any one such member is defective. Binary discrimination needs the stated capacity. Removing previously tested items preserves legality. Conversely execute these assignments until a failure. The failed slots identify the class. It lies inside a single legal test, so every binary splitting question within it is legal. The remaining slot budget suffices even when all those questions must issue simultaneously. This is a constructive equivalence.

In particular, with b sequential tests the legal classes have successive size caps 2^(b−1),…,1. With one batch, codes must be distinct and nonzero and conflicting vertices must have disjoint codes. With named faults returned for every member, the answer is ordinary minimum cover by K, or chromatic number for graphs. The clean transcript forces coverage and each covered item then has a named answer.

**Planning before inference.** Enumerate each wave's legal test multisets once. Discard overloaded signatures and keep one witness per exact union. Combine disjoint unions across waves and maximize the supplied additive value among reachable pools. One witness per union suffices because every nonclean branch can finish locally. For M legal masks, wave j enumerates binom(M+w_j−1,w_j) multisets, followed by at most 4^n pairs of masks per wave. This is a small exact policy compiler. Under the one-defect promise, unit values certify at least pool size minus one good proposals. Heterogeneous worst-case retained value subtracts the largest selected value and requires that modified objective. Our implementation maximizes value diagnosed. The economic value of launching those agents requires an additional model.

## Structural separation

For k=2^b≥2, take k² proposals. In graph E the vertices are cells of a k by k grid, incompatible iff both coordinates differ. Graph J is the join of k/2 copies of a perfect matching of k edges, with every pair across copies conflicting. Both graphs are vertex-transitive, degree (k−1)², maximum co-test size k, chromatic number k. The rows color E. Color each matching by two private colors in J. Size k and counting force optimality.

Both need exactly k+b adaptive probes. The sequential caps for k+b−1 probes sum to k²−1 after truncation at k. Test the k colors until a failure, then locate its member using b bits. Yet their fixed costs are

    E = 2k−1                    J = (k/2)(b+2).

For E use all k rows and k−1 columns. With m tests at most m vertices can have weight-one codes. Counting incidences gives mk≥2k²−m, so m≥2k−1. For J every probe is confined to one matching. Each matching needs distinct nonzero codes for 2k endpoints, hence b+2 bits. Assign one complementary nonempty pair of codes per matched edge, excluding the empty and full codes. Enough pairs exist. The ratio grows as log k. This is order optimal among equal chromatic numbers because any χ-coloring can encode each color separately in at most ceil(log₂(n+1)) tests and any feasible plan needs χ. At k=32 the two counts are 63 and 112 versus 37 adaptive. More available waves can remove a gap that extra concurrent workers cannot.

**Several faults.** For 1≤d≤n possible defects the optimal fully adaptive cost is Θ(τ(K)+d log₂(1+n/d)), where τ is minimum cover. The zero path still forces coverage. The transcript count is at least both 2^d and binom(n,d). For an upper bound partition a minimum cover into disjoint legal blocks, test their roots, and recursively split each failing block into balanced halves testing both children. A block of size s with t>0 faults tests at most min(2^ℓ,2t) descendants at depth ℓ. The resulting O(t log(1+s/t)) terms sum by concavity to the claimed bound. This is an oracle count. Optimizing τ can itself be hard.

## Evidence, scope and replay

A fresh Sol reviewer independently gave the sequential partition proof, multi-fault argument and a different bipartite separation, then checked the transitive construction. A recursive oracle over all possible fault states and simultaneous probes covered all labeled graphs on 1…5 vertices and one three-way hypergraph, comparing sequential portfolios through n tests and the schedules (2,1),(1,2),(2,2) through four vertices. It matched 205,434 feasibility comparisons and 453,225 diagnoses including all subpools. It visited 238,993 states. Direct code and degree checks covered k=2…32 by doubling. An AND-only interaction defeating the premise first exposed an error in our expected alias. The second-stage query actually tested bit 2, falsely identifying bit 1. Corrected control and original failure retained. No assertion of real-world fault sparsity.

[Group Testing, §1.3](https://arxiv.org/pdf/1902.06002) describes the splitting method. [Set Labelling Vertices](https://www.sciencedirect.com/science/article/pii/S1571065317303219) studies adjacency equivalent to disjointness. Here disjointness is necessary only for conflicting vertices. The synthesis is a deadline characterization on arbitrary hereditary test families with a matched transitive separation. No priority claim.

Python 3.13.12, deterministic. Predecessor 576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a, Vepo saved 97c36aa42d125d7e8c3ab77bf54601332c80f230a245ae2cb416b40c2a5beef0, base d6036f206787580a4b0f6d8548b43e1579589ecf, CLI and MCP clean 2bb27f6. research/foundations/capacity.py matches the evidence copy. Checked exact saved bytes, nonexecutable mode, native syntax and CHECK_CHANGED_FILES=research/foundations/capacity.py vepo check on this revision. Formatting only. No Rust tests in that check. From F09-capacity run shasum -a 256 -c EVIDENCE.sha256 then python3.13 -B replay.py | diff - results.txt with pipe failure propagation. Manifest SHA-256 8fdc4a48c3ebf128efb98fb1f4c8ec1186a7887c399b0464a3f177221b34742b. Unknown per-agent inference costs.

Next test whether native Vepo receipts expose enough separate labels to remove the binary bottleneck. Measure configurations, source reads and parsing requests separately.
