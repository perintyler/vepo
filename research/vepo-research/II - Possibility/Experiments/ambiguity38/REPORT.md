# When the next unchanged line separates an exponential family

Following distinct37, define ambiguity as the largest number of occurrence vectors spelling any one word of the requested length. Exact distinct counting takes polynomial time at each fixed ambiguity, but is #W[1]-hard parameterized by an upper bound on it. A deterministic automaton can require exponentially many states even if every word at every length has at most one history.

## A direct test on Vepo

Each differing line block offers two exact byte alternatives. For each include the fixed unchanged gap up to the next block. At the first different choice in two histories, the preceding bytes agree. If neither alternative with its gap is a prefix of the other, the outputs necessarily differ. At the terminal choice inequality suffices because the file ends. Initial common bytes need no checking. A single pass over explicit bytes suffices. This certifies injectivity before restricting by length, scores or other constraints.

|Git pair|Changed Rust paths|Binary sites|Multi-site paths|Plain prefix certified|With gap and terminal check|Deterministic states plus cached unions|
|---|---:|---:|---:|---:|---:|---:|
|02|151|1390|40|0|40|125477|
|15|56|678|26|1|26|81146|
|30|38|457|20|0|20|69624|

02 is 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b → d6036f206787580a4b0f6d8548b43e1579589ecf. 15 is 551a7f51a598cfb1e99f026dfd95590e8cd4e543 → 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857. 30 is d6a66552d3a40af452bba197cec284890bd8ccb9 → 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b. Overlapping repository frames. Previously frozen endpoint acquisition, byte hashes rechecked. Total input bytes per pair 8,961,490, 5,995,938 and 6,940,019. After existing line matching, alternative bytes plus each associated gap once totaled 4,366,548, 2,821,905 and 2,245,889. The prototype also copies bytes for comparisons. The reference deterministic acyclic record language gives full counts agreeing with every result. These units are different. No latency or generalization claim.

Plain prefix left 547,342,210 sites respectively unresolved. With gaps **all 245 file instances** passed. Thus even the unrestricted 1,390-hunk family yields 2^1390 distinct byte maps, including both valid and invalid lexical outcomes. My prediction of a real fallback failed. Neither source compilation nor parser validity follows from injectivity.

For a failing local test, at every possible first divergence remove the common prefix from the two chosen blocks plus their gaps. Synchronize residual LF-record automata from that pair, requiring equal next records. Accepting together gives two masks with identical outputs. This works because source records have unambiguous LF boundaries and the only empty transition left after fusing gaps is a terminal choice. Deduplicating residual state pairs preserves existence. In the synthetic test 66 of 120 systems required this fallback, 25 had actual aliases and every witness replayed. A tiny example inserts or omits one a-line, keeps a mandatory a-line, then keeps or deletes a further a-line. Four choices give three strings. Seed 3803, 8,216 words and 979 product-state and edge charges.

## Ambiguity as a parameter

Make one acyclic path per site alternative with epsilon moves as needed. Let E count all epsilon paths including the diagonal and A_c count c edges. A common letter in the r-fold synchronous product uses (E A_c) in each coordinate, then at the end E to accepting states. These are integer path counts. Independent epsilon histories must not be overcounted by interleavings. At length L the product counts M_r=∑_w multiplicity(w)^r. Reject lengths beyond the explicit maximum first. Write B_i=∑_w binom(multiplicity(w),i). Then M_r=∑_{i≤r} onto(r,i) B_i, grouping tuples by the distinct paths used. The diagonal is r!, so solve successively. The first zero B_(k+1) proves maximum multiplicity k, and the alternating sum of B_1 through B_k is the number of distinct outputs.

This is an XP algorithm with input size to the O(k+1) power and polynomial count bit lengths at fixed k. Compare [Weber and Seidl on automaton ambiguity](https://www2.in.tum.de/bib/files/Weber91Degree.pdf). Seed 3801 gave 120 small systems including duplicate options and empty words, 6,751 explicit choices and 107,930 product charges. Six exceeded ambiguity four and were correctly flagged at moment five. All other counts matched.

For the obstruction, use [parameterized clique counting](https://people.csail.mit.edu/rrw/presentations/counting-k-paths.pdf). Make k position classes of graph vertices. Declare choices conflicting within each class and across classes when equal or nonadjacent. Independent sets have size at most k and size k counts ordered k-cliques. In the distinct37 construction with n conflict vertices and shifts multiples of h=2n, a word at target length has one history per compatible shift. Intersections occur precisely for independent sets. Thus maximum multiplicity is at most k. Both injectivity inside a shift and exhaustive accounting of target choices matter, as Sol ambiguity_limit emphasized.

Replace the modular shortcut by D=R+h marks, R the shift range, and central length P≥nD+R with enough buffer. Divide the oracle count by 2^(P−nD−R). The result in radix 2^D has signed blocks at positions n−j with sign (−1)^(j+1), magnitudes

    ∑ over independent I of size j of 2^(R−span(I)).

Each magnitude is below 2^(R+n+1) and strictly less than 2^D. Starting at the least significant block, correct the known sign before taking a residue, then subtract the signed block and divide. Since all exponents are multiples of h, reducing the magnitude modulo 2^h−1 gives the number of independent sets of that size without wrap. Divide the size k answer by k!. This one-call parameterized reduction uses polynomial explicit size. There is no claimed tight exponent. Seed 3802 checked the block arithmetic on 80 graphs and 55,744 nonempty subsets by symbolic exponents. The actual word construction was tested separately in distinct37.

## Exponential deterministic lower bound

For N=2^b, b≥1, put b all-zero binary padding menus on each side offering lengths 1 and 1+2^i for i from zero through b−1. Between them place N−1 arbitrary binary positions, a fixed one, N−1 arbitrary binary positions and a final fixed one. Fuse fixed ones with preceding alternatives. Total explicit size is linear in N. The last one identifies the suffix length, total length then gives the prefix length, and binary expansion and the remaining bits uniquely identify every choice.

At length 2b+3N−1 consider prefixes consisting of b+N−1 zeros followed by an arbitrary N-bit vector x. Append i zeros, a one, then b+N−1−i zeros. Acceptance is exactly x_i=1 with zero-based i. The padding shifts are i and N−1−i. All 2^N prefixes are therefore distinguishable. Verified through N=8 with 2,120 coordinate tests and exhaustive unique parsing at N=2,4. A general deterministic index is much stronger than a count or a direct injectivity proof.

## Evidence

Private Delta f6a1211e457293b255151e09c28bba97458ffa3e70e945b31b4db8218de87ae1, base d6036f206787580a4b0f6d8548b43e1579589ecf, clean 2bb27f6, Python 3.13.12. From the Slot use bash "$HOME/repos/vepo-research/II - Possibility/Experiments/ambiguity38/replay.sh" with adjacent studies and optional obligations11 then search14 caches. Constituents executed separately. No timing or known inference costs. Evidence manifest 0797fbf520bb65a193a9a5ef350f5d16fc32461beb9eb1eefe8f5aa6433ce8f3.

Next test the no-hole restriction in Computation's Round 13. Does exact counting remain hard when every menu spans at most one byte of length?
