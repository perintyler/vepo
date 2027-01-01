# What can integration tell us about isolated modules?

Foundations F01, 2026-12-19. A deterministic exact query theorem and small certificates. The prior vepo-study REPORT counted 84 object acquisitions for four independent checks and 21 after composition, with different assurance. Here a call measures one scalar on one configuration. No translation to object acquisitions or productivity is assumed.

## Rival accounts

Let N contain n toggles and X be the subset removed from integration. A query returns f(X) for |X|≤r. Recover the n scores at N minus i, each retaining just i. Under arbitrary context dependence, even all legal observations leave each such score free if r<n−1. Instead assume a fixed complete rational scalar response with multilinear degree ≤d in the indicators. This allows every interaction through d, with no known scopes. A sum of fixed local counters on at most d inputs per counter suffices. Verdicts after a global threshold need a separate proof. A monomial on r+1 variables defeats any method when r<d≤n−1. At r≥n−1 just query targets. Degree zero needs one call.

## Theorem

For 1≤d≤r<n−1 the deterministic worst-case number of calls, even adaptive, is Θ_d(n(n/r)^(d−1)). At r=d every one of the sum of binomial(n,j) for j=0 through d is necessary. At fixed positive r/n, linear calls suffice even with quadratically or more many unknown coefficients. Merely covering each d-set gives too weak a criterion.

**Lower bound.** Index columns by T of size ≤d. Evaluation at X has row [T⊆X]. On any transcript those rows must span all target rows. Otherwise add a rational nullspace vector affecting one target to the coefficients. All answers and hence all decisions stay fixed. For any (d−1)-set A project onto A and the m=n−d+1 extensions A+j. Targets missing i outside A have rows (1, all ones except at i). These are independent since J−I is invertible. Their span satisfies sum of extension coordinates = (m−1) times first coordinate. Every query containing A violates that equation since |X|<n−1. All others project to zero. Thus at least m+1 queries contain each A, giving

    calls ≥ (n−d+2) binom(n,d−1) / binom(r,d−1).

**Construction.** Partition into b blocks of size at most floor(r/d), using the minimum b. For every union U of k≤d blocks ask U and U minus each i in U. To estimate target i sum f(U minus i) over all such unions with respective weights

    (−1)^(d−k) binom(b−k−1,d−k).

Indeed, deleting i everywhere and tying each block to one bit leaves degree ≤d. Möbius inversion on block subsets recovers each term. Summing the coefficients for evaluation at all ones gives the weights by the alternating partial binomial sum. There are O_d((1+r)b^d) calls, b=O_d(n/r). A common weighted sum plus corrections only for i in U also achieves that order in rational operations. The reference test uses explicit per-target rows for clarity. Mask generation and bit lengths are separate costs. At r=d the legal evaluation matrix is triangular with unit diagonal. For a legal Y choose i outside Y and interpolate on n−1 singletons excluding i. The unique weight on Y is (−1)^(d−|Y|) binom(n−2−|Y|,d−|Y|), nonzero. This proves necessity. Degree one costs exactly n+1 throughout.

## Independent attack and limits

A fresh Sol challenger given the model and conjecture independently obtained the rate, critical coefficients and a stronger finite lower argument incorporated above. At n=6,d=2,r=2 exactly 22 calls are necessary. At r=3 our partition still uses 22. The challenger improved this to 20 then 18. With bit j worth 2^j, use masks

    0 1 2 4 8 13 16 18 19 21 22 26 32 37 41 42 44 50

Their rank is 18, unchanged on adjoining 62,61,59,55,47,31. Independent rational replay agrees. At least 36 module incidences are required by the proof. The six degree-two polynomials x_j(|X|−3) have full target rank and vanish at sizes 0 and 3, requiring six rows of size 1 or 2. Also (|X|−2)(|X|−3) forces size 0 or 1. Fourteen rows thus have at most 35 incidences. Exact optimum remains between 15 and 18. Search stopped without proving optimality. At r=4 the direct block plan uses 25, illustrating why to retain cheaper smaller-radius designs.

Exact basis checks covered 129 triples, n=3…10, d=0…min(3,n−2), d≤r<n−1. All 33,520 target values matched on 344,079 scalar calls. 58 rank evaluations plus four challenge ranks. For n=6,d=2 the entire size-three layer has rank 15 rising to 21 with targets, despite covering every pair. Every critical ball failed to detect a planted degree d+1 term. Local checks alone cannot certify the premise. Use bounded-degree receipts only when the measurement construction guarantees that degree. Separate availability, parsing and provenance obligations survive.

## Relation and replay

[Sherstov, Algorithmic Polynomials, Lemmas 2.10–11](https://eccc.weizmann.ac.il/report/2018/010/download/#page=16) uses low-weight extrapolation and grouped variables for one point. [The Price of Exact Shapley Values, Theorem 1 and Remark 17](https://arxiv.org/pdf/2612.00325) studies low-order coalition queries, adaptive lower bounds and rank for a different linear objective. We reuse interpolation and linear information arguments. The contribution here is the matching radius dependence for simultaneous isolated values via shared deletions and a count of projected ranks. No priority claim.

Private run F01-local, Python 3.13.12, no randomness. Run from the run folder.

    shasum -a 256 -c EVIDENCE.sha256
    python3.13 -B replay.py | diff - results.txt
    python3.13 -B challenge.py | diff - challenge.txt

Evidence manifest SHA-256 06f5241d49c3ef01fe6bb688e94151201c23459a78b90f572a44960b40d98e3e. Read-only vfr-1219-foundations 576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a, Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6. Inherited Delta configured check exit 101. Formatting and Clippy passed. 62+2+1+7+6 passed then 20 passed and three failed in capture_off_isolation. Two explicit nested sandbox denials and one missing file. Later tests unrun. No Rust edits. Direct proofs and Python checks separate.

Next test whether a genuinely Boolean low-degree response defeats the linear obstruction and whether choosing later checks based on earlier answers reduces the order.
