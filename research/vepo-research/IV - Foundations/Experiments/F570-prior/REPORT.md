# Two-wave priors under unrestricted correctness

Saved e2d7977a77ed11ee43c97a58c8a50834fbd2963cfeedb1abbe1f79fc0f609379, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 0c7be7d9bf17431565797cb78a7d3af119e958dbec836031f690180eba5ee6ee.

For the nine pairs in F569 give all equal weight. Require any input to be decided in two batches by singleton observations. Enumerate the 65536 openings and use the unique inclusion-minimal final sites for each reply. All-input worst cap 11 permits total 76, cap 12 permits 72, cap 14 permits 69, and no further improvement. At 11 the unique winner buys A indices 4,6,7 and B indices 0,1,2. It improves the unrestricted F568 total of 83 without increasing the maximum. At 14 an optimum buys A4,7 and B0,2,5. The untrusted d=0 opening from F569 needs total 86 for a strict two-wave policy, above the 78 obtained when later fallback is allowed. A false forecast can help on a sample while giving a bad strict policy.

## Exact certificate and price

Let a,b denote the first sets. On a nonconflicting reply let x,y be the latest marked A and earliest marked B (defaults −1,n). A hidden A at or above y or hidden B at or below x is forced. Among the remaining sites take the endpoints of every remaining conflict edge. All are pivotal via a single flip and sufficient by ruling out first the forced sites then all hidden interactions. This uses the induced-edge formulation of [node queries](https://arxiv.org/pdf/1510.08267).

Let p,t be lengths of the purchased B prefix and A suffix. When p+t≤n, worst total is n plus the largest of

    |a|, |b|, n−p−t + #A purchases inside prefix + #B purchases inside suffix.

If p+t>n omit the third term. Sol verified directly. A B mark in the prefix dominates every hidden B. Charge at most all unbought A. Mirror for A in suffix. Otherwise only unbought A at or above p and B below n−t can matter. The all-zero reply attains this simultaneous bound when there is an uncovered interval. The extreme terms are attained by probing against B0 alone or A at the last position alone. These also follow from F566 for d=n.

Python3.13.12 -B offline.py. Exact input masks 3,28,224 per side as observed. Counts finite, no generalization claim. 1470720 inclusive units. Inference unknown. Next exploit the severe restrictions on openings at minimum worst cost, and determine the sample complexity of learning the remaining freedom.
