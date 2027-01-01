# Atomic publication changes the scaling law

Saved 017e3d52cd8026593a0dfaf9e33f8126035c4c5f572ccc6bcb3379d12c7c746b, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 5299831eba2c1057f6fd6097b3f6052ba75fa007807a7feaf9aca291622508aa. Use F359, n≥3, from all L to only the first at R. A round advances at most P distinct modules one local edge each. Atomic publication requires a valid resulting selection. Robust publication requires every subset of these changes to be valid.

**Theorem.** With unlimited workers the atomic minimum is 4n−7 rounds and the robust minimum is n²+n−2. Two workers already attain the robust minimum. At finite P≥1 atomic depth is Θ(n+n²/P), while a single worker takes n²+3n−7 by F359. The difference comes entirely from the publication rule in this example. All constraints have constant local description and the endpoints differ in only one module.

## Lower bounds

Call B at i≤n−2 a mark, and A at n−1 a mark. Any intermediate state at i requires i+1 at R, since this is the only return past i without revisiting i. B additionally requires i+2 away from R.

First marks must occur from larger to smaller indices. Before the first mark of i, i must already have been at A with i+1 at R. Thus the preceding first mark of i+1 is at least two rounds earlier. After a mark at 1, module 2 must eventually return to L through its own mark, at least one round later. After the last mark at i≥2 it returns through A (for i≤n−2), so the next larger last mark is at least two rounds later. The initial and final outer marks cost at least one round each from the respective endpoints. Total ≥4n−7.

Under robust publication any pair of marks at i and i+1 is separated by at least n−i+1 rounds. Take the i mark first by time reversal. At i=n−2 the last module must go from L to R strictly after i leaves B and strictly before n−1 enters A. Changing either pair simultaneously would admit an invalid subset. Thus at least three rounds. For smaller i, i+2 starts away from R at the mark of i and must reach R before the mark of i+1. Its last pre-R state is its own mark, strictly inside the interval, since simultaneous departure from B at i and entry to R at i+2 would permit the forbidden two-cycle. Apply induction to the remaining interval. The outer marks each cost two rounds from the endpoints since n must switch separately. Thus the robust lower bound is 4 + 2 times the sum of n−i+1 over 1≤i≤n−2, or n²+n−2.

Any atomic round can be serialized by installing the changed entries in order of increasing final distance to the sink. Each new path is finalized before use. Hence work is at least the F359 distance, giving the extra worker lower bound.

## Matching schedules

Define marker state M_i with indices below i at L, then alternating the immediate predecessor of R in each local path at indices i,i+2,... and R at i+1,i+3,... . The last same-parity position uses L at n or A at n−1. The increasing parity chain thus turns back along the opposite parity of R pointers to below i or the sink. This is valid. More generally the necessary local conditions above suffice. Each A immediately returns below its index via its successor. Each B follows successive +2 steps until reaching L or A, then descends through the intervening R positions, all forced by the intermediate states.

Reach M_(n−1) in one atomic round or two robust rounds, last module first. Descend from M_(i+1) to M_i. Atomically use two rounds, setting the desired tail above i and i at A together, then moving i to B. Under robust publication first change the positions i+1,i+3,... to R in increasing order, then i+2,i+4,... away from R in decreasing order. Move i from L to A together with the second tail change, then i to B after all tail changes. Every old B loses its restriction before the higher entry it constrains changes, and every new B sees the required higher entries already installed. Moving i to A needs only the already installed R at i+1. Thus all subsets are valid. Cost n−i+1.

Reverse the schedule after M_1 keeping module one at R in place of L or A on the way out. Under robust publication first take B to R alone, then reverse the tail changes. Under atomic publication combine this step with the return to M_2's tail. The first R and L delegate identically. These schedules meet the bounds. To cap P split each atomic round in destination order into groups of size at most P, costing at most the original depth plus work divided by P. Total work O(n²).

## Evidence

Python3.13.12 -B offline.py reproduces first.txt, including exhaustive BFS for n=3..6, single-worker, two-worker atomic, unlimited atomic and robust. Sol pipeline360 gave an independent 6n sweep, checked through sixty. The exact formulas were fitted after BFS then proved. exact.py reproduces exact.txt verifying the schedules through forty, including every robust subset. 141078 units with replay. Inference unknown. [Arborescence reconfiguration](https://arxiv.org/pdf/2107.03092) supplies the fixed-root ordering used in serialization. Local path constraints and simultaneous publication create the depth separation. These are model round counts, with no claim of measured deployment times. Next implement local reachability and batch certification in the Vepo research tree.
