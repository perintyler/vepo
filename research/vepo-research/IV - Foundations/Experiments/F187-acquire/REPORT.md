# Producing one useful bit requires linear observation

Use t independent rows ab OR cd with full product inputs and a sound deterministic verifier limited to 3t private reads. A worker also has to read individual bits to choose its untrusted message from M alternatives. The verifier must succeed with this message, and never err on any message. Reads are charged separately even if both see the same bit. There is no feedback from verifier to worker.

* With unlimited messages the optimal worst-case worker cost is t. This allows fully adaptive workers. Simulate worker then verifier to get a deterministic total algorithm requiring 4t reads by F184. Conversely read b on each row and send it. When b is zero the verifier starts at b. Otherwise it starts at a. Finish that pair if needed and evaluate the other pair if necessary. Cost ≤3 per row for correct guidance.
* With a **fixed set** of A worker positions, every protocol satisfies ln M ≥ (max(0,2t−A))²/(4t). Hence o(t) bits require at least 2t−o(t) acquisitions even with unlimited verifier feedback. At exactly 2t, one bit suffices, and zero bits are impossible.
* If each row gets at most two fixed worker positions, A<t is impossible, and for t≤A≤2t the optimal advice length lies in [2t−A,2t−A+1] bits.

These results charge generation of the advice, unlike [string guessing with advice](https://www.sciencedirect.com/science/article/pii/S0304397514004307). The fixed-set converse does not settle arbitrary adaptive acquisition.

## Construction

For a doubly inspected row use b,c. Forward short-circuit evaluation reading a,b then c,d costs at most 3+c−b. If b=0, testing the first pair costs at most two. If b=1, either that pair passes or a zero at a discards it in one read. Reverse evaluation costs at most 3+b−c. Across all such rows use one bit giving the sign of the sum of c−b. If there are also singly inspected rows, send b separately on each as above. Cap every schedule before exceeding the work limit. The sign can also be computed by adding partial sums from disjoint observers. The claimed bit count is only for the final message, excluding internal aggregation.

## A counting bound uniform over placements

Let u,s,g count rows with zero, one, and at least three worker reads respectively. All others have two. Independently generate worker observations as follows. For each fixed message we can choose completions of missing bits adversarially while keeping these observations unchanged. All conclusive answers require certificates against the full domain.

* For untouched rows answer the first distinct read per pair with one, the second with zero. Four reads required.
* For a singleton give the inspected pair a uniformly oriented single zero. Force two reads in the untouched pair. This costs at least three plus the indicator that the verifier misses the zero on its first read of the inspected pair.
* For two reads in the same pair fix a single zero there and force two reads in the other. For split reads set the two observed bits to one. Of the other two answer the first queried with zero and the other with one. The latter pair then passes. It requires both its entries and the first unsuccessful query has already been spent, so the charge is at least three.
* For ≥3 reads give each pair an independent uniformly oriented single zero. Require at least two plus the number of misses on the two first reads.

Under a fixed message the s+2g first-read miss indicators are independent fair bits even with adaptive ordering. Complete the trials after stopping if necessary. The other answers use only previously revealed information. Thus success requires

    3t + u − g + Binomial(s+2g,1/2) ≤ 3t.

For every observation the worker's message must handle its particular adversarial completion. No common completion for all messages is needed. Taking a union bound gives M at least the reciprocal lower-tail probability, infinite when g<u. For g=0 feasibility forces u=0 and requires M≥2^s. Generally the downward deviation from the mean is s/2+u. The exponential bound gives ln M ≥ (s+2u)²/(2(s+2g)) when the denominator is positive. Use s+2g≤2t and 2t−A≤s+2u. The zero-denominator feasible case has A=2t.

## Checks

Fresh Sol learn_advice independently found a three-probe upper bound. Run python3.13 -B check.py for all pairs of fixed positions, showing the inner pair uniquely guarantees a combined worst cost ≤6 for the forward and reverse menus on a single row. Run bounds.py to compute minimum worst verification cost given a known worker projection but requiring full-domain certificates. The worst projected values by number of positions are 4,3,3,2,2 for every placement. It also checks elementary parameters through 30 rows. Counts 90+246638 structural states and iterations. Inference unknown. Saved e6ccdf727741e4c264d0cad5f7862b90160929104d2b41d473fe5881995e449c, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 7490121b7c11ea635b65f56d9509687cac457f4b122f4838708416ec79cad568.

Next determine whether concentrating reads on a few rows reduces communication, and whether adaptive acquisition escapes the fixed-set bound.
