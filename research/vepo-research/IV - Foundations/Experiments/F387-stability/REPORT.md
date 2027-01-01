# Approximate local matching can amplify error by nearly the panel size

Saved 7ecf843dc7e93673e915b732af7d8a3d3eaaa37cf0035a47b61cc422f90faa20, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 7a72683f4bd9d3dd91d4578d27029d5dbb43f519f894865e94a09ab8ff5576b0. In F384 with n<2^k, suppose every k-row projection of two arrays of n columns has a matching with maximum entrywise discrepancy ε. Then some global matching has discrepancy at most (2n−1)ε. Near the support threshold a loss of order n/k is necessary, including for positive probability rows. The exact worst factor is open.

In each row pool the 2n values. Split the sorted sequence at gaps larger than ε. Every local matching preserves these component labels. Apply F384 to the label columns, giving a single permutation preserving all labels simultaneously. A component spans at most (2n−1)ε. This transfers exact reconstruction to the [bottleneck matching metric](https://drops.dagstuhl.de/storage/00lipics/lipics-vol189-socg2021/LIPIcs.SoCG.2021.57/LIPIcs.SoCG.2021.57.pdf).

## Normalized construction

Sol noise387 supplied the marker-and-height construction. Use two special columns with no marker, at heights 0 and 2L in A versus L,L in B. Include in both arrays a column for each marker i=1..k at each height 1..2L−1. Thus n=2+k(2L−1). Encode height t as (1+t)/D with D=n(L+1), and marker row i by (1+L times its indicator)/(n+L(2L−1)). All rows are positive probability distributions.

Dropping height gives identical arrays up to permutation. Dropping one marker merges that marker group with the two unmarked columns. Within this merged group sorted heights can be matched with difference at most one, leaving everything else fixed. Thus ε=1/D suffices. Globally the zero-height column is at least L/D from every B column because any marked one changes a marker by at least L/D. Matching corresponding markers and pairing the unmarked ones attains that bound. Taking maximal L with n<2^k proves the claimed growth. This is error in likelihood matching, without any conclusion about operational loss after optimal statistical simulation.

Python3.13.12 -B offline.py reproduces first.txt. Exact rational certificates at k=4..10 through n=1012, global amplification up to 51. 528088 units including replay. Inference unknown. Next ask whether local decision values are linearly stable even for a fixed tiny array.
