# The cost of reusable independent verdicts

T=2^d vertices, d≥1. One record gives a vertex and up to two free coordinates, representing a subcube of size ≤4. Consistency means disjoint or identical for each pair, equivalent to extensibility to some tiling since every remaining vertex can be a singleton. This does not verify provenance or execution. Vepo reference cells31 871bfb34c3777eac96cbff4063d3a6e75b0b0d9380cdd6439c12641ade46f217. No randomized reuse gate.

One pass with ≤b records, b≥2, n=min(b,T). Atomic well-formed inputs, read-only nonuniform transition rules, unrestricted computation, memory measured by log₂ state count. No rereads or readable past outputs. Algorithm can revisit public coins, private coins require storing retained seeds. Pointwise error δ∈[0,1/4], division by zero means infinity.

* **Final verdict.** Is the whole stream legal? Take a=b/δ and c=1/δ.
* **Branch verdicts.** Given a promised legal stream answer q≥1 separate one-record compatibility questions against its immutable state, no edits. Require all q answers correct with probability ≥1−δ, even for questions chosen from previous verdicts. Take a=c=q/δ.

Inputs do not see the algorithm's coins. Optimal public state in bits up to absolute factors is

    n [1 + log min(T/n,a) + log min(d,c)].

To forbid false rejection of legal inputs set a=∞. To forbid false acceptance set c=∞. For private coins add log(d+1) outside the factor n. Thus at fixed confidence a dense global verdict can take Θ(T) bits whereas enough independent branch verdicts need Θ(T log d). The latter direction cost already applies with zero false acceptance.

## Upper bound

Expand each record to every covered vertex, attaching a free mask from U=1+d+binom(d,2) possibilities. At a common vertex matching masks are necessary and sufficient for identical subcubes. Store pairs of vertex and mask codes. Choose exact identities or random codes whichever needs less range. For range R require collision probability ≤1/R per distinct pair. Independent uniform assignments suffice. Round ranges upward.

For final consistency use vertex range 64nb/δ and mask range 4/δ. Reject permanently on unequal mask codes at the same key. Legal stream rejection requires a collision among ≤4n vertices. On an illegal stream fix one overlapping pair with different labels. If their codes differ, rejection is certain regardless of other collisions.

For branches use vertex range 64nq/δ and mask range 4q/δ. Keep all distinct pairs including those disagreeing at a coded key. A probe conflicts if any coded entry encounters a different value at the same key. Charge compatible questions only for probe versus prefix key collisions (≤16n comparisons per probe). Charge each incompatible question one witness as above. Union over q. Fix the chooser's coins and follow its ideal error-free transcript. A first error must occur on that fixed list. No claim against exposing codes to the chooser. Exact keys exclude false rejections, exact labels exclude false acceptances.

At most 4n distinct pairs suffice even on illegal final inputs since each key stores one code before rejection. For key range R and label range L index a subset of ≤4n pairs in O(n[1+log(R/n)+log L]) bits by the binomial bound or direct characteristic vector if RL≤8n. Take transitions directly on that index. U between d and O(d²) changes only constants.

On private coins for random maps from H elements use a fixed D-row table of range 4R where D is a power of two of order R log(2H). Independent entries give probability exp(−Ω(D/R)) of a pair colliding on more than 1/R of rows by a binomial tail. Union over pairs gives existence. Pay for retaining a uniform row. Vertex seed O(log n + log a + log(d+1)) is needed only when O(na) beats T. Label seed O(log c + log log(d+2)) is needed when O(c) beats U. These fit the bound. Read-only tables use O(HD log(2R)) bits per alphabet and can be prohibitive. Time and transition table size are outside this nonuniform state result.

## Reduction to a single message

Alice sends her state after a fixed-length prefix. Bob can test any continuation, or simulate any batch from that same message. Give both parties the coins with fresh continuation coins if needed. This only strengthens the algorithm. No simultaneously correct replies across different simulations are assumed. On each group decode one hidden symbol using a fixed list of simulations and a union bound. If k symbols in [L] have joint entropy E given free side information and recovery errors ≤p per symbol using message and coins, state bits are at least

    E − k[h₂(p) + p log(L−1)]

for p≤1/2. Condition on whether each decoder errs and sum the conditional entropies. Apply to bits separately when needed.

## Occupancy

Use T/2 disjoint edges in one direction. Give k=min(⌊b/2⌋,⌊T/4⌋) groups L labels apiece indexed by different edges, L≤⌊T/(2k)⌋. Alice inserts a singleton on the independently uniform chosen edge of each group. Bob's corresponding edge is incompatible just for that hidden label. For T≥4, k=Θ(n) and binary choices give Ω(n) by a single probe per bit. For T=2 distinguish singleton from edge with one edge test.

With final decisions Bob can append L/2 edges from one group whose label has a given bit set. This tests the bit if L is a power of two ≤2(b−k), giving Ω(n log min(T/n,b)) up to the baseline. Also try all L edges in separate simulations for L≤1/(4δ). All answers are right with probability ≥3/4. This supplies the log min(T/n,1/δ) term. Taking the larger recovers log min(T/n,b/δ) within a factor two. Round down and use the baseline whenever bounded.

For branches take L≤q/(4δ) and partition candidate labels into ⌈L/q⌉ batches. Error for recovering the symbol is ≤δ⌈L/q⌉. If δ≤1/8 this is ≤3/8. Otherwise take L≤q, losing only a constant factor in L. Simulate each batch anew, padding by repeating a query as needed. This holds even with a history-dependent evaluator reset to initial saved state per simulation. With no false rejection both models allow full L since the true label alone may trigger rejection and does so with probability ≥3/4.

## Direction

Use h directions among those available with h≤1/(4δ) for final decisions and h≤q/(4δ) (or q when δ>1/8) for branches. Test each candidate edge incident to a known matched vertex. Only its true mate is compatible. The same batching bounds give decoding error ≤3/8, now with all directions allowed if false acceptance is forbidden. For n<√T and large d, pick ⌊n/2⌋ centers at distance ≥3 by deleting balls of radius two, each costing O(d²) vertices. Alice inserts one edge per center in independent uniform directions, with all d available. Other centers cannot interfere.

For n≥√T use a subcube of N vertices, largest power of two ≤min(b−1,T). Its dimension is Θ(d) for large d. Take h at most that dimension. Choose a uniform matching of m=N/8 edges using these directions and fill the remaining vertices by singletons. Each greedy step leaves at least Nh/4 edges. Divide by m! to obtain at least (2h)^m matchings. Give away which even-parity vertices are matched at entropy cost ≤N/2. Their m direction choices in canonical order determine the matching. Remaining entropy is ≥m log h−O(m), enough for Ω(m log h) state when h grows by the recovery inequality. This avoids needing a perfect matching count. The binary occupancy bound handles bounded terms. Taking the maximum yields the sum within constants.

## Private coins

Use T/2 possible singleton prefixes on distinct parallel edges. Bob's corresponding edge test separates each pair of state distributions in total variation by ≥1/2. For M possible states, round probabilities down in steps 1/(4M). Distinct rounded vectors are necessary and at most binom(5M,M) exist by summing their integer entries. Thus M=Ω(d), requiring Ω(log d) bits. The branch review's proposed one-star packing alone has only d choices and would yield Ω(log log d). Using T/2 parallel edges repairs that estimate.

## Scope and evidence

This synthesizes the one-way [sparse disjointness](https://arxiv.org/pdf/1304.1217) and [approximate membership and retrieval](https://arxiv.org/pdf/0803.3693) constructions. The contribution here is the combined state law for geometric records, two verdict contracts, and separate one-sided error controls. No priority claim. Two fresh Sol paper reviews checked the final model and the branch extension. CHALLENGE.md has a damaged initial display from escaping. Its plain-text proof is retained. BRANCH.md suggested immutable evaluator assumptions for a canonical list argument. The fixed partition into simulations avoids that dependence. Independent chooser and algorithm coins remain essential. The localized witness, batch reduction and matching entropy via side information are Lean candidates.

From this directory use python3.13 -B verify.py | diff - first.txt with 3.13.12. Enumerate all 9 square subcubes with normalized anchors and all 16 binary-linear two-bit mask maps. Among 81 length-two streams 41 were legal. Among 729 triples 153 were legal. Exact keys gave zero false rejections and at most 4 of 16 false acceptances on any illegal stream. Among 41 legal two-record prefixes queried on all nine possibilities, 16 prefixes had 7 erroneous tables and 25 had 10. One singleton and the three conflicting larger cubes already give joint error counts 4,7,10 as questions accumulate. Exact labels with two different illustrative key identifications showed 0 versus 2 false branch rejections, never a false acceptance. These key controls deliberately omit confidence scaling. The small domain has no storage win from two-bit codes. Four cells of presence and two-bit labels take 12 bits plus a final rejection bit, or 10 bits indexing all partial maps and rejection. Explicit code table 128 bits plus private selector 4. Python sets are reference representations. Charged 105516 of 300000 decision, table and expanded entry units, including early-exit reservations, excluding generation, internal comparisons and assertions. No timing, native check or inference cost claim.

The most useful next question for an exact endpoint is whether the records of one actual parser always induce the promised tiling, or whether conservative certificates overlap and require splitting.
Evidence manifest SHA-256 ee649f334424dd7121485aabb44071e8572395c42042c3c4a19e1e216d46ff10.
