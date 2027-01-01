Sun Dec 20 07:24:26 UTC 2026
Search directly for a six-label Ready-leaf obstruction to simultaneous depth and leaf optimization. Rival every cost at this size has a joint minimum. Predict depth three versus four. Search deterministic sparse Boolean functions on six labels by subsets of size 1 through 4 in lexicographic order up to 100000 tables, then bounded variants if needed. Compare all partial assignments through shared cache.
Round 16 Possibility, all assignments, switched pairwise leaves. Local deterministic checks capped at one million tables. Fresh Sol challenge and independent type audit. Costs unknown.
Sun Dec 20 07:24:51 UTC 2026
Use bit translation to put the first point at zero, skip all other translations, retain lexicographic ranks on these representatives. Up to 4 positives now covers all tables at those sizes.
Sun Dec 20 07:25:25 UTC 2026
Test 30000 random complete depth-three trees with each leaf zero with probability 2/3 and otherwise a conjunction on two remaining bits. Seed 1219. Stop at first witness.
Sun Dec 20 07:25:47 UTC 2026
Try 30000 collections of 3–8 random conjunctions of 3–5 bits with random signs using seed 1307. Screen by eliminating all live residual terms of degree above two, ignoring cancellations and flips. Check first candidates against actual tables.
Sun Dec 20 07:26:37 UTC 2026
Solve homogeneous restrictions for a depth-four spine plus up to two internal nodes and a complete depth-three tree. 6000 samples with seed 206. Screen using pairwise alone. A strictly submodular quadratic background can remove switch inconsistency.
Sun Dec 20 07:27:05 UTC 2026
Try four sparse signed quadratic backgrounds for 20000 such systems with the same seed. Check both pairwise and flip conditions on each candidate leaf, then full search.
Sun Dec 20 07:27:24 UTC 2026
Minimize discovered terms via thirty shuffled deletion orders, require conflict at depth 3.
