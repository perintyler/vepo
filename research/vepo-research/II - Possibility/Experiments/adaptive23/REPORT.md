# First success determines adaptive diagnostic capacity

Round 6 transfer after manifest 644a4864b05f50366f87453d1f9cc53215f82aaef7390fcd143eecf8e4d9837b. Extend Foundations' fixed saturation theorem to adaptive requests and disjoint groups of paths sharing an outage. The capacity problem becomes an exact coloring problem. Even with two groups per label, deciding saturation is NP-complete. With disjoint label supports it has a closed formula and a linear-size code list.

## Contract and theorem

There are 2H=2^b−2 known groups, H=2^(b−1)−1, b≥3. A single persistent failure removes exactly one group or none. Each independent arbitrary static binary label has copies on a known nonempty subset of groups. Every group carries at least one label. A query requests a subset of groups. If any requested group is down the answer is a single erasure. Otherwise all their labels return. Determine the outage state and every readable label in at most b requests. With paths requiring one group each, expand requests to all paths in a group without changing erasures. This assumes preexisting certified supports. A shared parser projection cannot certify availability, mode or saved identity.

**Criterion.** Partition the groups into bins of sizes H, 2^(b−2), 2^(b−3), …, 1. Each bin contains at most one distinct group carrying a label supported only there. Every support of size at least two meets at least two bins. An adaptive policy exists iff such a partition exists.

**Necessity.** Fix all labels to zero. Write S for success and E for erasure. Pad early stops with empty requests. Every one of the 2^b−1 outage states requires a distinct word, since named successes on a zero assignment are determined by the policy and the word. The all-E word cannot occur. At least one readable label could be flipped without changing any observation. Thus all remaining words occur, with all-S for absence. Group the outage words by first S. This gives the bin sizes. In each bin the word with a single S reads nothing from inside that bin because every outage in the bin had to allow that very request to succeed. Any label supported entirely inside must therefore be unreadable in this world. Its only possible support is the single group assigned this word.

**Sufficiency.** Assign words in each bin arbitrarily, reserving its unique single-S word for its singleton-support group if present. Reserve all-S for absence. At each step request the groups outside the remaining candidates plus the candidates whose next letter is E. This realizes the code. First success reads every group outside its bin. It covers all labels except possibly the special group's private labels. A second success obtains those since the special group then either is excluded as a candidate or predicts E. Without a second success the special group, if present, is precisely the loss. This constructs queries in O(b 2^b) bit operations on words of length b with prefix state maintained, before payload expansion.

## Disjoint classes

For a partition with s singleton classes and m larger classes, the exact condition is

    s ≤ b    and    m ≤ H − max(0,s−1).

At most one singleton fits per bin, and every larger class needs one place outside the first bin. For construction put one singleton in the first bin if present, distribute the rest one per other bin. Every large class gets one first-bin slot and one slot outside. There are enough first-bin slots since with even one singleton at most H−1 large classes remain. Distribute spare slots arbitrarily. Compare Foundations' fixed condition m≤H−s+floor(s/b). Adaptation gains exactly one additional permitted large class when 2≤s<b, subject to the ordinary size constraints.

For b=3 classes (0),(1),(2,3),(4,5) use success words in group order SEE, ESE, SES, ESS, SSE, EES. The all-success absence word is SSS. This partition fails the fixed condition. The b=3 construction and fixed impossibility were both checked exhaustively. This separation concerns diagnosis only, with no extra named receipt or class discovery.

## Overlapping supports

For pair supports the bins form an exact-size proper graph coloring. Reduce from [maximum independent set on simple cubic graphs](https://par.cse.nsysu.edu.tw/resource/paper/2016/160607/Some%20APX-completeness%20results%20for%20cubic%20graphs.pdf). Given n vertices and threshold k≤n/2, take smallest b with 2^(b−5)≥n. Larger k is impossible by counting crossing edges. Add a disjoint complete bipartite graph of sides H−k and H−n+k. Total order is 2H. Each edge denotes a distinct label with copies on its two endpoints. Every vertex participates. The first bin can contain at most H−k padding vertices, hence contains at least k independent originals. Conversely assign k independent originals and the larger padding side to the first bin. Greedily color remaining originals with four colors by degree three. Bins two through five can each hold n vertices. Fill all residual places with the smaller padding side. This is polynomial since 2^b is O(n), and the coloring certificate is polynomially checkable. A single label per group instead puts us back in the disjoint partition case.

## Evidence and boundaries

The independent minimax oracle searches all subsets as possible next requests, memoizing remaining outage states, acquired label set and depth. On all-zero answers a missing readable label can be changed independently, so acquired support is necessary. Any winning all-zero schedule also works unchanged on arbitrary label values by ignoring them while choosing queries. All eleven partitions on six groups and 300 seeded overlapping-support cases agreed with explicit bin-color enumeration. Seed 507, 80,821 minimax states. Fixed codes checked separately on all eleven partitions. Constructive verification covered 393 profiles through b=6 and 16,735 outage or absence states. The padding size arithmetic passed 2,079 cases. Fresh Sol adaptive_support first interpreted the bins by erasure, then checked the first-success proof after clarification. Inference costs unknown.

This augments [adaptive group testing](https://arxiv.org/abs/1902.06002) with suppressed payload obligations. The erasure model differs from native named-failure observations. Multi-source requirements per path, two concurrent outages and changing label classes need separate treatment. Next ask what happens with correlated outages when the exact group partition itself is unavailable.

Unchanged private Delta 898b30bde1129ac05ee2c715f50d5d7e2a99cebdb1adfa90965b6039d8118894, base d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6. Python 3.13.12, no native rerun or build. Manifest ae9968887176338e09e51bca49e1978782fcbf0abdd1518105e4a1c0eb924340. Replay here with pipe failure propagation.

    shasum -a 256 -c EVIDENCE.sha256
    python3.13 -B oracle.py | diff - oracle.txt
    python3.13 -B construct.py | diff - construct.txt
