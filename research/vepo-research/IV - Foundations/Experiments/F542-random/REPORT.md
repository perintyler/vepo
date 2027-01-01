# A strict zero-error benefit from random batch sizes

Saved e8621a9f541c29985d0952be6771b0356eb395ee08373a4e24bcb7ddd7e7b9f3, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 6184f2ebda84bebc1cf3a00337c5dc1032782552299fdf996fd6312e04a74d6f.

For arbitrary immutable A,B on n positions, flag some A_i=B_j=1 with i≥j. Measure maximum over inputs of expected individual reads, with private coins independent of the input. With two committed batches, three inputs force at least n+n/3. Indeed all A, all B, and all-zero respectively force at least n+X, n+Y, 2n−X−Y for first sizes X,Y. Average over coins. For three batches the deterministic optimum n+ceil(n/5) of F533 can be beaten by a linear amount.

## A random threshold

Fix integer T in [1,n/2]. Sample S≤T. Probe S highest A and S lowest B. If both sides have a mark, stop with a witness. If one has a mark, check all unqueried possible partners of its most extreme mark in the next batch. If neither does, extend both ranges to T. Apply the same stopping and partner rules, or buy both bits at all remaining indices if still no marks. Extremality justifies every decision for every input.

Let x be the smaller zero-based distance from either end to its first mark, or n for no marks. For x≥T the excess over n is n−2T. For x<T it is at most

    f(S,x) = (S if S>x else T) − x,

with equality for one mark at that distance. This resembles [online bidding](https://www.cs.ucr.edu/~neal/Chrobak06Online.pdf), here with additive overshoot, a fixed number of chances and an additional terminal cost.

Assign probability 1/(T−s) to s=1,2,... in order until one unit is reached, truncating the last mass at z. For T=1 take S=1. The worst expected overshoot is v=E S since successive differences equal −1+(T−x−1)Pr(S=x+1)≤0. This is optimal for fixed T in this policy family. Give the adversary a singleton depth with Pr(x<s)=min(1,(T−z)/(T−s)) for 1≤s<T, with x<T always. Relative to a single bid T the saving of choosing s is (T−s)Pr(x<s), maximized for every supported s. The adversary only uses depths 0 through z−1 where expected overshoot is equal. These are matching primal and dual strategies. Sol obtained the fixed-T result independently by summation by parts.

The harmonic sum gives T−z=T/e+O(1), e the base of natural logarithms. Summing E S gives 1+(T−z)∑_{s<z}1/(T−s)=T/e+O(1) with the sum starting at one. Choosing T nearest en/(2e+1) gives total n+n/(2e+1)+O(1). At n=16,T=7 the exact value 18.9 improves on 20.

## Replay

Python3.13.12 -B offline.py reproduces first.txt, 599304 units inclusive. Check both finite game certificates for T through 60 and all pairs of mark extrema on four fixtures. Inference unknown. This is an upper bound for general random strategies. Next allow the two depths to vary jointly.
