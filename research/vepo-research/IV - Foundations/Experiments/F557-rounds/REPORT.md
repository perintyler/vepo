# A third wave always suffices to reclaim the storage slack

Saved 70378de89d70d267a8677b21f20114e53df920a2ed4c8eaa97b4283b6ac1ff5a, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence e58cc2ed8baf4aaae5cfc7efcb7104670a1442a3060150c167e7366bd6b5228c.

For the disjoint chain hazard model of F553, minimum storage with three committed batches never needs more worst-case page reads than optimal two-batch inspection with unrestricted storage slack. On F556 the third batch simultaneously minimizes storage and reads even against unrestricted feedback. Thus a single additional feedback step can eliminate a linear read penalty.

## Construction

Use the F549 minimum-size layout. With capacity b and length L, let q=floor(L/b) and ρ=L/b−q. Buy the unconditional pages first. Short chains are complete. If either initial end of a longer chain has a mark, at most q+1 opposite pages suffice in wave two because each conditional end fits on one page. When neither has a mark only q full middle chunks on each side matter. F551 in two more waves costs q+ceil(q/3). These schedules can be executed in parallel. Fully aligned chains may start in wave one.

The total is bounded by rounding up once after summing 2ρ for q=0 and ρ+q+ceil(q/3) otherwise. For q=3k>0 this contributes 4k+ρ≤4k+2ρ. For q=3k+j with j=1,2 it gives 4k+j+1+ρ. Thus F553 dominates term by term. Its lower bound uses the [topological Hall method](https://arxiv.org/pdf/2511.04863). No assumption that the optimum two-wave layout is the same is needed.

More generally at r≥2 waves the same construction permits q+ceil(q/(2r−3)) after the unconditional wave on each long chain, or q+ceil(q/(2r−1)) if fully aligned. It meets F548 whenever q≤2r−3 for all unaligned long chains and q≤2r−1 for all aligned chains. Sol independently found the aligned recurrence and a packing obstruction if one always chooses the same end. F549's boundary-dependent split avoids it.

## Check

Python3.13.12 -B fixed.py reproduces second.txt. AMEND.md preserves the initial short-chain unpacking error. 845544 units including both attempts and replay. Exhaust local mark extrema on eleven layouts, compare independent worst-case sums, coverage, storage and the F553 price. For b=3 through 10 the F556 fixtures use exactly 4b−1 in the calculation. Inference unknown. Next implement a finite-deadline executor on the compact layout and test with actual page callbacks.
