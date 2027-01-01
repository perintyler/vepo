# Exact local cost of a three-lane schedule

Saved ed18fa0a1505264445eac3783d4698d18a47120b63fdae2e2b832645bc480744, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 31d95f1a1283fe6b10d370ad44f72c9f4515b63e2b68d25dbaab126c770b9d36. On n=3m labeled sites partitioned into unknown triples, each site has a fixed local binary decision tree. Its output depends only on its own answers and fixed design. Require three distinct lanes in every triple on every input. For a uniform partition the minimum expected total number of questions is

    2n−3−3m (1−binom(2m,3)/binom(3m,3)) = 35n/27 + O(1).

It is also the exact minimax expected price with zero error and shared randomness. Two adaptive batches of partner-pool OR attain it. The one-batch deterministic minimum is exactly 2n−6. With arbitrary local feedback the optimal deterministic worst-case total is 5n/3+O(1). Lower bounds allow arbitrary binary tests of a site's partners. They exclude global pooling of replies.

## Proof

Every lane may be absent from the possible outputs of at most two sites. Otherwise put three such sites together. Across all sites the sum of missing lane counts is at most six. In a one-batch protocol with two, one or zero questions the missing counts are at least zero, one or two respectively. Hence at least 2n−6 questions.

For feedback assign each site a preferred output. A tree using all three labels has at most one terminating label by depth one. Choose it if it exists and any preferred label otherwise. A site with two possible labels prefers its more frequent label under uniform input. A constant site prefers its sole label. Expected depth is at least two minus preference success probability minus half the number of missing labels. For a two-label site the right side is at most one, and for a constant it is zero. This sharpens Sol budget439's bounded-exception argument. It is the three-symbol coding constraint underlying [Huffman coding](https://web.stanford.edu/class/ee398a/handouts/papers/Huffman%20-%20Min%20Redundancy%20Codes%20-%20IRE52.pdf) combined across sites.

Each triple satisfies at most the number of distinct preferences represented. With counts a_i, its expected bound is the sum of 1−binom(n−a_i,3)/binom(n,3). Discrete concavity maximizes it at three equal counts. Sum the depth bounds. For a deterministic worst-case input group each preference into as many homogeneous triples as possible. At most two residual triples remain, so at most m+4 preferences succeed. A pointwise version of the depth inequality subtracts the full missing count, yielding ≥2n−m−10.

## Attainment

Use F438's cyclic preference, x modulo three, ordering each class by x. The first site in each class always wins and asks nothing. Every other site asks whether a partner of its own preference is earlier. On yes only it asks whether a later same-preference or a partner preferring c+2 occurs. Return c on first no, c+1 on second yes and c+2 otherwise, modulo three. Every represented lane has exactly one winner. Thus the first questions cost n−3 and the second cost n minus the number of distinct preferences summed over triples. In one batch ask both questions at each of the n−3 nonconstant sites. In two the transcript on each site and its output determine each other, which attains F438's entropy improvement also for local transcripts. Total cost never exceeds 2n−3−m. A public uniform relabeling sends each fixed input to the uniform law. Averaging deterministic lower bounds on that law over tapes gives the matching minimax claim.

## Checks

Python3.13.12 -B offline.py reproduces first.txt. All triples for the eight listed sizes through n=60 passed. All partitions through n=12 matched the exact expectations and worst costs for this construction. At 24 sites the mean is 6993/253 versus 42 nonadaptive. 727384 units including replay. Inference unknown. Next add this rule to the offline placement tools and price synchronized batches.
