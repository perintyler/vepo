# A vanishing share of workers shifts the transition

Saved 66b4bcda957573143e99c7c797dc681fef42260ab61777100a2c73c9a967da24, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 7723909a5932307c968ebe43a63348ce4d28c09e180137b511f254426123d132. Use the F406 two-round model and set n=log₂ L, m=n/log₂ n. For total workers W=n+λm+o(m), optimal capacity divided by L is

    n/2 + m max((λ−1)/2, λ) + o(m).

Thus the preferred second-round width switches around n−m total workers. For λ<−1 it is asymptotic to m. For λ>−1 it is asymptotic to n/2. For fixed W/n→z in (0,1) it is asymptotic to m and normalized capacity is (W−m)/2+o(m). The asymptotics concern unrestricted action menus. See F402 and [separating systems](https://www.sciencedirect.com/science/article/pii/S0166218X19304974) for context.

## Small second round

Let b denote second width, C its standalone capacity, a=W−b. If 1≤b=o(n), at least half of C words have total digit sum ≤2bL/C, hence C/2≤[e(1+2L/C)]^b by counting weak compositions. Consequently C<L eventually and C/L≤3e·2^(−n/(b+1))=o(b/n). Sol shift407 provided this bound. Thus normalized capacity is at most a/2+o(b) since only C(1+a) words can cost below two. When b≤(1−γ)m for fixed γ>0, C/L=o(1/n), and even the total number of words costing at most two is O(C(a+1)²)=o(nL). Capacity then falls to at most aL/3+o(nL). The same exclusion covers b=0.

Conversely set b=ceil((1+1/√(ln n))m). For any fixed K>0 the binomial per-coordinate cost at degree ceil(bn/K) exceeds L eventually by the product lower bound (ceil(bn/K)/(b+1))^(b+1). The two ratios in F406 thus give C/L≥(K−o(1))/n. Choosing K large enough permits the exact degree-two outer formula. The small branch therefore attains (W−m)/2+o(m) after dividing by L. The upper bounds force any small-branch optimizer to use b∼m.

## Large second round

By the strict interior comparison of F406, at W/n→1 any remaining potentially optimal subsequence must have b/n→1/2. Write H(x)=[(1+x)ln(1+x)−x ln x]/ln 2 and c₂(x)=x/H(x). For b/n in a compact neighborhood of 1/2 the Stirling estimate in F406 has O(log n) additive error in log binomial costs. The degree divided by b stays in a compact positive interval where the entropy derivative is bounded below. Inverting gives C/L=x+O(log n/n) uniformly for x=c₂⁻¹(b/n), using both neighboring layer ratios. Hence normalized capacity is (W−b)F(x)+O(log n).

At W=n this expression is bounded above by n/2+O(log n) by F406. Changing W by λm+o(m) adds λm+o(m) since F(x)→1. Taking b nearest n/2 attains the bound. Comparing both branches proves the claim.

## Checks

Python3.13.12 -B offline.py reproduces first.txt. Counts for n=128,512,2048,4096 compare a binary search for a sufficient small width with the half-width control. Only these candidate schedules are compared. At n=4096 and λ=−1 the respective normalized corrections in m units were −0.9521 and −1.0027, illustrating remaining finite effects. 5874 guarded comparisons including replay. Inference unknown. Next resolve the tied case after allowing the large branch to move away from half width.
