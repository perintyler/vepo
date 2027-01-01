# Exact verification cost over all revision windows

Saved c8fb2c268c39350d68144470902b1b88f8ea9a3c5cee12e3185429b841573520, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 4197521afa17dfdaa2e6f78484fc26a3b797b5239731750318285c829d4e42cb. Let n=3k+1≥7. Take n events indexed from zero each introducing three new sites, then one event changing two sites of the last triple again. Assume no reversions. Use F465's objective, distinct group and paired records for sites written simultaneously, and the F463 two-batch model after exact counts. Across all nonempty contiguous windows, the minimum sum of conditional worst-case extra reads is

    (10n²+16n−8)/3.

The group supports of all minimizers consist of blocks of three consecutive events supplying three identical supports per block, plus exactly one consecutive block of four events supplying all four three-subsets. The four-event block may occupy any of k aligned positions. No uniqueness of the internal site assignment or XOR graph is claimed.

## A gap in total mixed groups

Ignore the last event alone, which always costs four by F463 and direct recovery. The other windows consist of ordinary windows plus duplicated suffixes. Write N=n+2 and M for the total number of mixed groups. A group with event positions a<b<c contributes xy+yz+zx using cyclic gaps x=b−a, y=c−b, z=N+a−c≥3, by F465. Consecutive groups cost 2n+1. Span three costs n−2 more. For spans s=4 through n−1 use xy≥s−1 and concavity of s−1+s(N−s) to get at least 2n−6 more than baseline.

Let M₀=n(2n+1)+2(n−2). Demands in the residue classes modulo three are n+2,n−1,n−1, and a consecutive group supplies one of each. At least one nonconsecutive group is needed. If only one, it consists entirely of multiples of three. All gaps are at least three, so cost at least 6N−27. This gives M−M₀≥2n−12>n/5. With three or more nonconsecutive groups the gap is at least n−2. With two including a span larger than three, the gap is at least n−4. All these strict gaps exclude optimality since the lower bound on reads is 5M/3, and the construction below uses (5M₀+n)/3 before the final isolated correction.

## Counting the rounding cost

The remaining case M=M₀ has two span-three groups. Both must have their two equal-residue events in class zero, with one extra event in each other class. Write them as (i,i+1,i+3) and (j,j+2,j+3), with i,j multiples of three. The counts x_a of consecutive triples starting at a are forced by

    x_a = 3 − d_a − x_(a−1) − x_(a−2),

where d_a counts the two exceptional groups containing a and out-of-range entries vanish. If j<i this gives x_(j+2)=−1. For i<j the counts before i repeat 3,0,0, then at i begin 2,0,1, followed by ones up to j−1. At j they are 0,2,0 followed by repetitions of 0,3,0, truncated at the last possible start. This follows by substitution, including the adjacent case j=i+3.

Let h_c count groups crossing cut c before event c. It equals x_(c−1)+x_(c−2) plus the number of exceptional spans crossing the cut. Thus when i<j its residue is 2 exactly for i+3≤c≤j+1 and zero elsewhere. There are L=j−i−1≥2 such cuts and Q=n+1−L≥6 others. For two ordinary cuts at distance at least three, the mixed group count m is the sum of the two h values since no group crosses both. Each inside cut has at most three outside cuts within distance two. Hence the sum of m mod 3 over windows is at least 2L(Q−3)>L+Q−1=n, already without duplicates. Sol cuts466 supplied the same cut test independently. Since ceil(5m/3)=(5m+(m mod 3))/3 this exceeds the target.

If i=j the unique recurrence solution is precisely the block layout in the claim. For each three-event block any partial window mixes all three groups. For the four-event block selecting one or three events mixes three groups, selecting two mixes four. There are exactly n windows selecting two. In the cyclic cut list for its four successive positions the gaps are 1,1,1,N−3. Opposite gap products sum to N−2=n. Thus the sum of residues is n.

## Construction and evidence

Apply F465's fixed triangle addresses on each three-event block and its complete four-group graph on the exceptional block. Each active block uses its own triangle whenever possible. At most one mixed group is left outside the chosen triangles. F462 runs them together in two batches with direct reads on the remaining group. Every window reaches the F463 bound. This includes the isolated final pair. The result concerns independent record access, without a latency or throughput claim.

Python3.13.12 -B offline.py reproduces first.txt. Every ordered pair of defect starts from n=7 to 37 in steps of three, all feasible windows and all rejected reverse orders, 380732 units including replay. Inference unknown. The n=10 value 384 matches F465's trace. Next characterize the second residue case and the implications of a growing history.
