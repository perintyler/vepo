# The price of generating compressed guidance

Each of t rows is ab OR cd. A worker observes at most A fixed bit positions and sends one untrusted message. A verifier uses at most 3t of its own reads, with unlimited feedback, to output all t results. It must never give a wrong result, even on fake advice. At least the message generated from the observed bits must work, hence it has to work for **all** completions of those observations. Count verifier reads separately from worker reads.

For integer t≤A≤2t let L=2t−A and

    P = max_{0≤k≤floor((A−t)/2)} Pr[Bin(L+3k,1/2) ≤ k].

The optimal number M of messages satisfies

    1/P ≤ M ≤ 2 ceil(2(A ln 2+1)/P).

The factor two outside the ceiling is for the sign on rows with two worker probes and the other factor two handles a failure of stochastic domination. This gives the exact bit cost up to O(log(t+1)). With H the binary entropy and h=min((A−t)/2,L/√5), set

    E = (L+3h)[1−H(h/(L+3h))].

Use E=0 at L=0. Then log₂ M=E+O(log(t+1)). When A/t ≥ 1+2/(√5+2), the expression is simply

    E = (2t−A) log₂((1+√5)/2).

Thus at A=1.5t the leading communication cost falls from 0.5 bits per row under a two-probe-per-row restriction to about 0.34712. Concentrating observations is profitable. These are fixed worker positions only. Below t observations feasibility fails even for adaptive workers, and at or above 2t one bit is sufficient and necessary.

## Why this is a lower bound

Use u,s,r,g,j for the numbers of rows getting 0,1,2,3,4 worker reads. Apply the F187 adversary. Untouched rows require four verifier queries. Singly inspected rows require three plus an independent fair error for each first guess at the position of a random single zero in the inspected pair. Doubly inspected rows require three by forcing the untouched pair to take two reads when both observations are in one pair, or fixing both observations to one and returning zero then one on the two hidden entries when they are split. For rows receiving three or four observations give each pair an independently oriented single zero. These require two plus two fair errors. Under a fixed message even adaptive interleaving preserves the independent first-guess law. The worker cannot discriminate the completions used to force the lower bounds when observations coincide.

Set k=g+j−u. The resulting success probability is at most Pr[Bin(s+2g+2j,1/2)≤k], so k≥0 is required. Writing A' for actual acquisition count gives

    s+2g+2j = (2t−A')+3k+u+j ≥ L+3k,
    A'−t = 2k+u+r+j ≥ 2k.

The probability is therefore at most P. For every worker observation some message must pass even its own adversarial completion, so summing the probabilities proves the converse.

## Matching construction

Take maximizing k and assign k rows three positions (a,b,c), L+k rows one position b, and the remaining A−t−2k rows two positions b,c. These counts consume exactly A positions.

On the double rows reserve one sign bit to select forward or reverse short-circuit evaluation for all of them. The costs are at most 3+c−b and 3+b−c, so the chosen direction costs at most three per row on average. For the other rows build a random schedule tuple, independent across rows.

On a singleton choose a or b first at random and evaluate the first pair, then the second as needed. For fixed b the worst cost over all unseen entries is stochastically ≤3+Bernoulli(1/2). On a triple give equal chance to the following, using a fresh uniform order in the first pair.

* Test the first pair, then c,d if needed.
* Test d, then c if d=1. Test the first pair if the second fails.

For a failing first pair, the four equally likely maximum costs over d are componentwise at most (2,3,3,4) after sorting. For a passing first pair they are at most (2,2,4,4). Direct inspection gives these lists. The second list cannot generally be replaced by the first. Fresh Sol three_seen showed that to cost two uniformly over d at 011, the strategy must start at d then take a on zero or c on one. At 101 it must instead take b on zero. Each class would need mass at least 1/4. On 110 with d=1 both spend four, contradicting a 1/4 upper tail.

Charge a baseline of three per singleton and two per triple. For fixed observations the remaining cost is dominated by L+3k fair bits where some disjoint pairs have been replaced by two copies of one fair bit. Start with independent fair bits. For each replaced pair independently duplicate a uniformly chosen member. Conditional on the original bits, the sum change has a symmetric distribution, so the new total is at most the old with probability at least half. Hence the probability of meeting the available extra k is at least P/2. Each schedule thus covers whole observation classes. Independent repetitions and a union bound over at most 2^A classes give the stated alphabet. Fix the resulting finite collection and let the worker send an index whose worst-completion sum fits. The verifier rejects before any overflow. This is a covering existence proof, and efficient encoding is open. Compare [adversarial source coding via type covering](https://www.ocf.berkeley.edu/~chechang/docs/isit07a.pdf). Here a simple coupled tail estimate suffices despite incomplete observations and a hard zero-error requirement.

## Optimization

The binomial tail has negative binary logarithm n[1−H(k/n)] up to O(log(n+1)) at n=L+3k by bounding the sum using its largest coefficient. Differentiating the continuous expression with q=k/n gives log₂(8q(1−q)²). It increases through zero at q=(3−√5)/4 for 0≤q≤1/3. Thus the minimizer is h, and substitution gives the linear formula in the interior. Rounding to adjacent integers costs O(log(t+1)) by the entropy endpoint bound, or the bounded change in log factorials for constant shifts. The L=0 endpoint has P=1.

## Evidence

Run python3.13 -B check.py. All eight robust cost lists, tail comparisons through 18 bits and every placement count vector through 24 rows agreed. At t=400,A=600, the maximizing k was 88 vs continuous 89.44 and the finite lower bound was 0.35719 bits per row. 126785 counted structural units. Inference unknown. Saved e6ccdf727741e4c264d0cad5f7862b90160929104d2b41d473fe5881995e449c, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 430312a7d8aa957fcb06da8e64f46b2453249a2b06f931d7a364798f143dfc72.

Next challenge the fixed-placement premise. Can a worker use the identities of the still-hidden positions to couple costs between rows?
