# Counting every consequential edit in one paired search

For a single indexed line in a file assembled from binary choices of complete line blocks, even with repeated bits, we can count **all** verdict-changing flips and return a smallest original-mask witness per bit. For n bits, t blocks and R the lesser of rank r and one plus total explicit lines, the method uses O(n(t+1)²R²) arithmetic steps after input labeling for n≥1. Separate paired computations cost a factor n more in the worst-case bound. This does not assert a factor n improvement on every file.

## Proof

Consider ordered pairs of suppliers of rank r. A supplier specifies a block and variant, or the end sentinel for an absent line. It guards its owner's value. Accumulate two lengths j,k strictly before the suppliers. At a sentinel count the entire file. Lengths ≥r invalidate that supplier. At the end read offset r minus the prefix in each chosen variant. A sentinel is valid with any surviving length. Accept exactly two valid unequal P/F/U labels.

For bit i, ordinary edges assign 00 or 11 and a marked edge assigns 01. Each adds both length contributions of all earlier occurrences and obeys both guards. Keep multiplicities even for coincident edges. For each reachable all-ordinary prefix, multiply its path count by the count of accepting ordinary continuations *from the marked edge's destination*. Charge that product to i. Sum across both lengths and supplier pairs. Every differing pair has a unique marked bit, pair of suppliers and path. No equal verdicts are accepted. Counts range from zero to 2^(n−1). Choosing the least prefix and suffix mask independently also minimizes their sum, since bit positions are disjoint and bit i starts clear.

There are at most (2t+1)² supplier pairs, n layers and R² states per layer with constant outdegree. Memoizing continuations once per pair shares them across all possible marks. Prefix contribution vectors use O(nt) cells. Peak additional storage is O(nR²) cells per pair, each count or mask O(n) bits. The implementation uses recursion, explicit resource limits and Python integers. Counts change after alternative edits, so this implementation rebuilds. The method is closely related to [Darwiche's differential inference](https://arxiv.org/pdf/1301.3847). In a path polynomial giving marker i weight z_i, the derivative at all zeros isolates that unique marker. Here the two supplier guards and unequal-output test encode unsigned changes including abstentions, which a difference of first-order verdict marginals can miss.

A subtle error is restricting the suffix to states reachable by ordinary prefixes. For rank 2 take one bit choosing empty or P in block one and FP in both variants of block two. Both answers are in block two. Their prefix pair (0,1) is absent from all ordinary states, yet the answers P and F differ. A fresh independent Sol reviewer supplied this counterexample and the closed-form check below. We query suffix states lazily from marked destinations.

## Two sound filters

First discard a supplier if the rank cannot fall inside it under owner-conditioned minimum and maximum earlier lengths. Discard the missing sentinel if total minimum length reaches r. The second filter was designed after hitting the first run's cap. For every bit take the smaller and larger of its two ordinary contributions to j−k. Sum the minima and maxima. A single mark can drop the lower limit by at most the greatest positive difference between one minimum and its marked contribution. Likewise it can raise the upper limit by at most the greatest marked excess over one maximum. If the resulting range misses [1−a,b−1], with a,b the two candidate lengths clipped at r (r for missing), the two suppliers cannot cover the rank. Also skip constant-equal labels. This check costs O(n) per pair after collecting label sets. Passing the filter gives no guarantee of feasibility.

## Evidence

95 full truth tables, 34,142 masks including controls and repeats. No discrepancies in counts, minimum witnesses or support versus exhaustive concatenation. All positive witnesses checked directly. A separate reconstruction from immutable endpoint bytes checked all 16 witnesses for the two brace-line queries. On 24 of the 95 small cases, sharing before the second filter took **more** transitions than separate per-target counts. Sharing has overhead and these tiny tasks often end early.

| Rank | Prior support only | Separate counts with first filter | Shared without filters | Shared with first filter | Shared with both |
|---|---:|---:|---:|---:|---:|
|408|711118|18322|342504|10368|8976|
|482|745614|8572|342504|4904|3512|

These are attempted transitions. For the final method also charge 96 and 36 bound terms, 288 and 108 guard tests, and 687 and 697 peak suffix entries respectively. The large apparent gain against the original support search comes mostly from the first filter. Full-suite transitions were 937,860 for separate counting with that filter, 305,218 for sharing with it and 56,070 after the amendment. No runtime or peak-RSS claims.

In the hidden weighted bit family from rank02, the original shared method reached six million attempted transitions at n=32 and aborted. The amended method used 190,715 at 32. At 64 it used 1,591,803 transitions plus 524,224 bound terms and 48,576 guard tests. Of 127² candidate pairs, 253 remained. Peak suffix cache was 2,080 entries. For n≥3 each bit is pivotal 2^(n−2) times. At other-bit weight s≥1 the ordinary count is twice binomial(n−3,s−1), because bits s and s+1 must differ. Replace it by binomial(n−2,s−1) at i=s and binomial(n−2,s) at i=s+1. Pascal's identity cancels the two corrections for interior bits. For i=1 the missing correction comes from weight zero. The last bit needs no adjustment. Exhaustive n=1,2 give (1) and (2,0) respectively, correcting a reviewer's initial answer at two. Larger full-dimensional results use that identity and direct witness checks, without exhaustive enumeration.

## Reproduction and limits

Private experiment pivot03 uses rank02 at c79b78c288302b3704439df8ea4c6734a1cd63fc8156aa15ddedcca960e8c7ae, base d6036f206787580a4b0f6d8548b43e1579589ecf and endpoint 576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a. Python 3.13.12, Vepo 2bb27f6 clean. Code and results private in the experiment directory. No additional repository changes. Five direct tests passed. Inherited repository checks tracked separately under gates02. Evidence manifest SHA-256 679c7acac7a0fb65507994d5b131e6f2c50cd827f483035d008a88589774898f. Requires unchanged rank02 and cut01 evidence.

    E="$HOME/repos/vepo-research/II - Possibility/Experiments/pivot03"
    (cd "$E" && shasum -a 256 -c EVIDENCE.sha256)
    bash "$E/replay.sh"

This synthesis gives a precise unsigned sensitivity statistic for a fixed observation. A nonzero count need not imply that selecting that edit improves a project. One position at a time leaves a larger question. Can several individually manageable line checks be combined safely without multiplying all their supplier states?
