# Random offsets asymptotically halve the redundancy

Saved e8621a9f541c29985d0952be6771b0356eb395ee08373a4e24bcb7ddd7e7b9f3, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence e9afc70fb25a7f1af765a4f370212e8fe444466a9ccba68aa175b105c118c71d.

Let R_r(n) be the optimal worst expected reads for the ordered hazard of F542 with private randomness, zero error and r≥2 committed waves. For arbitrary n,

    (n+1)/(4r−3) − 1 ≤ R_r(n) − n ≤ n/(4r−5) + 2.

Thus if r→∞ and n/r→∞ the overhead is asymptotic to n/(4r), half the deterministic overhead ceil(n/(2r−1)). At three rounds the upper bound already improves the fixed second depth of F542. The random shift echoes [random bidding](https://www.cs.ucr.edu/~neal/Chrobak06Online.pdf) but uses equal increments, complementary offsets and a terminal two-sided inspection.

## Lower bound from negative instances

Draw i uniformly among 0,...,n. Mark only A_i and B_{i+1}, omitting nonexistent positions. Every input is safe, and each requires the specific n zeros B at or below i and A above i, by sensitivity. Fix the coins. Follow the all-zero path and group these cuts by which of their marks is first purchased, breaking ties toward A. This gives 2(r−1) groups through the penultimate wave and a residual group of size m.

Within an A group of size a, the cut at i buys a wasted A at every group index ≤i, because that wave is committed. The group therefore pays at least a(a+1)/2 extra reads in total. The B groups give the reverse inequality in index and the same triangular count. The m residual cuts all share the entire purchase list, so it contains the union of their required zeros, at least n+m−1 sites when m>0. Total excess is at least ∑a²/2 + m² − m ≥ (n+1)²/(4r−3) − (n+1) by weighted Cauchy. Average over cuts and coins. The use of sensitivity requires correctness off the drawn family.

## Upper bound

Put b=2n/(4r−5), S uniform on (0,b). For h=0,...,r−2 reach cumulative depths floor(S+hb) from the A high end and floor(b−S+hb) from the B low end while all purchased bits are zero. These depths sum to at most n. On opposite marks in the same wave stop with a conflict. On one side's mark buy its extremal mark's remaining possible partners next wave, which suffices by dominance. If nothing appears, buy both sides of the remaining interval in the final wave. Its length is at most b/2+2. All choices can be implemented by sampling uniform subintervals cut at rational changes of the floors.

Use one-based depths. A unique first hit has excess at most one plus the real overshoot from that side's depth. A tie costs at most n. Write the two nearest depths pb+α and qb+β, with residues in (0,b], treating absence as infinitely late. For p<q, A always arrives first or ties. When both potential A waves are available, the overshoot is uniform over a length b interval starting at zero. If only the earlier wave is available, the offsets with a hit have length L=b−α and overshoots from zero to L. Their integrated overshoot L²/2 plus the terminal contribution (b−L)b/2 is at most b²/2 before the common rounding allowance of two. If no wave is available, use the terminal bound. Reverse for q<p.

For p=q with the earlier wave available, the two hit intervals S≥α and S≤b−β are at opposite ends. When disjoint, overshoots start at zero on each. On the gap both hit next wave or both defer to the terminal rule. Use the preceding inequality with L the sum of the two interval lengths. If the hit intervals overlap by G, the unique-hit tails have lengths L,R with L+R=b−G. Their integrated overshoot is (L+R)G+(L²+R²)/2≤b²/2. Ties only help. This proves the bound even on competing positive pairs.

## Integer check

For n=(4r−5)c+1, take b=2c and integer offsets S and b+1−S for S uniform 1 through b. The same calculation with triangular sums gives n+c+1/2, attained by A_n alone. Sol independently checked this version, including the terminal and overlap cases. Python3.13.12 -B offline.py reproduces first.txt, 412720 presummed units inclusive. Eight fixtures exhaust pairs of extreme marks and offsets. Inference unknown. Next determine whether the cut argument can exactly characterize randomized inspection without assuming prefix strategies.
