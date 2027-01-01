# Certified label classes change erasure capacity

After verification of Round 4, combine Foundations' suppression channel with a conditional promise like Computation's parser equality. Assume a known partition of paths, each class with one arbitrary static Boolean label for all its readable members. At most one persistently unavailable path, possibly none. A test returns all requested labels unless that path is included, then just erasure. Recover the availability vector and every readable label. No hidden labels, receipts, metadata or fresh acquisition guarantees are inferred.

For fixed tests write C_i for the subset of tests containing path i. Recovery is exact iff

* all C_i are distinct and nonempty, and
* for each possible missing i and each class A having a member other than i, the union of C_j over j in A is not contained in C_i.

Equal labels set to zero force the first condition by inability to distinguish missing identities or absence. If the second fails, flip just that class label. No visible answer changes. Conversely the erased tests identify i or absence and the second condition supplies a successful representative of every necessary class. With independent labels this specializes to Foundations' antichain condition. It refines [classical separability and disjunctness](https://arxiv.org/pdf/1902.06002) under a different output rule.

For b≥2 requests and n≥2, if every class has at least two paths, the sharp fixed and adaptive limit is **2^b−2**. On all-zero worlds there are at most 2^b binary transcripts through b slots, including optional padding. One transcript, all erasures, cannot occur for a correct policy. At least one path remains readable and changing its class label cannot affect a transcript with no successes. Therefore n+1≤2^b−1. Assign distinct nonempty proper codes, reserving a complementary pair for every class. There are enough pairs since twice the class count is at most n. Assign remaining paths arbitrary unused proper nonempty codes. Any success reveals every class. At maximum the construction costs b(2^(b−1)−1) requested memberships. Three requests handle six paths versus three independent paths in a fixed batch.

Fresh Sol review gave the paired proof and the failing control. For codes {1},{2} in one class and {1,2},{3} in another, codes are distinct, nonempty and incomparable within each class. Losing {1,2} erases every representative of the first class. Direct enumeration matched the general criterion on 68,622 designs using every partition through four paths and up to three tests. 697,157 worlds visited with early exit, 1,569 exact designs. Complement construction checked through eight requests.

The partition must be known independently of suppressed acquisitions. If discovering it requires the very reads being avoided, no acquisition saving follows. Two Go sources declaring G versus H can share the released conditional first-issue key and differ on the literal G. Likewise Algebra's matching final coordinates need not expose intermediate labels. Equal parser outputs cannot stand in for per-path metadata, source bytes or contemporary availability. No native work duplicated.

Python 3.13.12 deterministic. Git d6036f206787580a4b0f6d8548b43e1579589ecf, unchanged assigned Delta 0adc44d7fb38818e528c316612c9cf647efc004bff646dac6ecb9f2dc3dabbc7, Vepo 2bb27f6. No new configured checks, inference unknown. Evidence SHA-256 58f3d33df637a58558d059a557c60f6642c9765a596770ba4164a7164b25bc71. From Experiments/erasures19

    shasum -a 256 -c EVIDENCE.sha256
    python3.13 -B design.py | diff - results.txt

Next challenge the value of partial partition information and mixtures of singleton and redundant classes. Independent investigation sensitivity18 continues.
