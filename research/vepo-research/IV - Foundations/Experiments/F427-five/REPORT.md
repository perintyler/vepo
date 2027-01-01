# Five members force the full logarithm

Saved e834a50666ba34435ccfd0cf2e4f54222eb27c30a38e85c01499c6e62a633c46, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 2848f09385aa694b3c7116a37979dd7ad9b6d4256f4aabc959652af0fb322038. F426 model with any fixed group size d≥5 and d lanes. Partition n labeled sites uniformly or demand worst-case correctness. For any one-batch scheme with sufficiently small c(d)n log2 n worst-case probes, even randomized, probability of getting every group rainbow tends to zero on uniform input. O_d(n log n) suffices deterministically. At d=5 two batches suffice with O(n) probes by finding extrema then applying F425 to each interior triple simultaneously.

## Local ambiguity that survives global decoding

Start with three rows of five paths each.

    000 001 010 011 1
    000 001 01  10  11
    00  010 011 10  11

Give every occurrence a distinct ordered binary ID by padding and appending a unique suffix. Each row forms one group and is a complete prefix code. Permute occurrences of each identical path independently among rows. Every site keeps its exact set of first-differing coordinates with other members, namely every position through its path length. Choose one representative for each of 000,001,010,011,10,11. Every pair can co-occur in some permutation, so a coloring valid on that observation would need six colors. For each further member, prefix all paths with 0 and append a new path 1 to each row. A representative of that path can occur with every previously selected site. This gives a clique of size d+1 on a block of B=3d sites. Sol five427 independently found a 20-site example for d=5.

## Polynomial-size pattern lemma

For each fixed finite ordered full binary tree T, every K-edge-coloring of a sufficiently large ordered complete graph contains an order-preserving copy of its leaves where edge color depends only on the lowest common ancestor. The needed size is polynomial in K+2. To see this let u=K+2 and induct from one leaf. Suppose both child patterns need at most u^a leaves each, and the left pattern has r leaves. Take consecutive halves of size L=u^(2r+2a+2). A most frequent cross color has density ≥1/K. Pick 2r independent uniform right vertices with replacement. Their common left neighborhood in that color has expected size ≥L/K^(2r) by convexity. Expected number of r-subsets within it with fewer than u^a common right neighbors is at most L^r(u^a/L)^(2r)≤1. Delete one point per bad subset. Some outcome leaves ≥u^a points. Embed the left pattern there, then the right pattern in the selected leaves' common neighborhood. This is [dependent random choice, Fox and Sudakov, Lemma 2.1](https://kam.mff.cuni.cz/~matousek/cla/paper-dependent-random-choice.pdf) applied recursively on ordered halves.

Apply the lemma to the compressed trie of the B actual IDs, which has a split at each required prefix. On light sites with at most floor(2c log2 n) probes record both directed inclusion vectors as a pair color in increasing ID order, padding by zeros as in F426. K≤n^(4c). On the embedded leaves each site's answer is the bitwise OR of directed vectors across its occupied sibling subtrees. Each such cross vector is fixed by the ancestor and the site's side. All permitted row permutations retain exactly those occupied subtrees. Hence arbitrary nonadaptive pooled probes on the entire input still cannot distinguish the constructed partitions. Distinct ancestors need not have different colors.

## Typical-input lower bound

Write M≤(K+2)^A for the size from the lemma, A fixed by d. Choose c>0 sufficiently small that M^B≤n^(1/2) eventually. At least half the sites are light. Among any pool of ≥n/4 light sites at least 1/binom(M,B) of its B-subsets contain the pattern, by averaging over M-subsets. Randomly block the whole input into B-sets, with residual multiple of d, then independently partition within each block uniformly. This gives a uniform partition by symmetry. Throughout the first floor(n/(4B)) block draws, the next has conditional probability ≥Ω_d(n^−1/2) of a light pattern. Even given block membership after probing, success on each such block is at most 1−1/P, P=B!/((d!)^3 3!), by the clique ambiguity. Independent block observations give a product upper bound on optimal joint success conditional on blocks as in F426. Iterated expectation gives exp(−Ω_d(√n)), also after fixing and averaging random tapes. Constants can be extremely small. This does not price a tolerance for a few failed groups.

Conversely a disjunct probe family over all partner identities identifies ≤d−1 partners at each site in O_d(log n) probes. Choose independent rows of density 1/d and union-bound over one required identity and up to d−1 exclusions, as in F426. Sort each recovered group. Thus one-batch decision and full identification have the same growth here, despite the much smaller information needed to describe an acceptable output.

## Evidence and next test

Python3.13.12 -B corrected.py reproduces second.txt. For d=5 through 12, every required pair has an explicit partition witness with identical level signatures. Raw pair views distinguish the different partitions. At d=5 this used seven views to cover 15 edges. F426 supplies the d=4 control. The initial padding test compared unordered pairs in inconsistent orders. Preserved original, amendment and exact accounting. 409241 charged units including replay and first attempt, within 412272 reserved. Inference unknown. Next quantify extra lane capacity that avoids the logarithmic cost.
