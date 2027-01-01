# One bit of safe advance information

Take n=2m≥4 and a uniform balanced opening X. Before the faults are fixed send a single bit, possibly randomized. Choose a half-size setup Y using only that bit. For each observed value the probability of exactly one hit on **every** set of at least two faulty names must be at most p=m/(2m−1). Maximize E|X∩Y|.

**Theorem.** For j₀=floor(m/2)+1 the optimum is

    n/4 + j₀² C(m,j₀)² / [m C(2m,m)]

except at n=6,8,10 where it is respectively 9/5, 256/105 and 1165/378. A deterministic encoder attains the optimum except at n=4,8,10, where no deterministic encoder can do so. The asymptotic gain is √(2n/π)/4 by Stirling's formula. Thus one bit already captures a fraction √(2/π) of F98's unrestricted leading gain.

## Reduction and exceptional optima

For any fixed channel the two posterior vectors of inclusion probabilities minus 1/2 are antiparallel, since their weighted sum is zero. Choose their m largest coordinates for each output, resolving ties to make the two setups complementary. Degenerate channels have no gain. Thus setup choices can be taken to be fixed halves A,B. Without risk constraints, disclose which half has the larger overlap. If K=|X∩A| then P(K=j)=C(m,j)²/C(2m,m) and gain is E|K−m/2|, giving the formula by telescoping

    j² C(m,j)²−(j+1)² C(m,j+1)² = m(2j−m) C(m,j)².

By averaging over permutations preserving or exchanging A,B together with the bit labels, one can assume equal bit probabilities and within-half symmetry. All constraints remain linear after multiplying by the relevant bit probability. For each j>m/2 the posterior probabilities of overlap j and m−j with the reported half sum to 2P(K=j). The middle probability stays fixed. Conversely such probabilities define a channel by symmetry.

Majority assigns each such mass to j. To reduce risk on a triple outside the reported half one may move probability to m−j. The risk coefficient at j is (m−j)C(j,2)/C(m,3). Per unit of sacrificed overlap, the reductions for j from j₀ to m are respectively

* n=6 → 1,0
* n=8 → 3/8,0
* n=10 → 3/10,1/5,0.

The majority risks 9/10, 3/5 and 25/42 all exceed p. Moving probability 3/10, 4/105 or 25/189 respectively at j₀ saturates exactly this constraint at minimum loss. The other triple inequalities hold by direct rational substitution (revised.py). Each such channel has complementary opening pairs producing opposite output probabilities, so separations are unchanged. For any set of size at least four the risk is at most twice its unconditional value, bounded by p since the one-hit probability decreases with size and twice its value at four is ≤p.

## Majority feasibility

With fair tie breaking, only triples remain by the same argument. Sol binary_disclose independently found exactly the three exceptions by a central-binomial summation. Here is a second verification. Condition on the reported half, then the overlap j has the law of max(K,m−K). Couple three draws from within the two halves to draws with replacement at cost ≤3/m. Changing their hit probabilities to 1/2 costs at most 3 E|2j−m|/(2m)≤3/(2√(2m−1)) by the variance of K. Thus each triple probability is ≤3/8+3/m+3/(2√(2m−1)), below 1/2 for m≥129. Exact hypergeometric enumeration through m=128 is in verify.py. For a triple with a members in the first half, sum the probability of one success from independent samples of sizes a and 3−a in populations of size m with j and m−j successes.

## Deterministic channels

For even m≥10 break ties by reporting the first half exactly when one designated name in that half is in X. Complementation exchanges output labels, hence pairs and sets of size ≥4 remain covered. For triples this can raise any conditional risk by at most half the tie probability. The latter probability is C(m,m/2)²/C(2m,m)≤4/(3√m), by the elementary bounds 4^r/(2√r)≤C(2r,r)≤4^r/√(3r+1) for r≥1 (induct using the ratio). The preceding estimate plus 2/(3√m) is below 1/2 for m≥257. Both orientations through m=256 are checked in revised.py. For odd m and safe majority no ties arise.

At n=16 on ties choose by the parity of the selected count in three fixed members of A and two of B. Report A on odd parity. Complementation still exchanges outputs. The worst triple probabilities are 1108/2145 and 1058/2145, both below 8/15 (parity.py). This parity rule fails at n=12.

At n=12 tied openings give two independent uniform triples, one in each half. Label positions 0 through 5 in each. In A assign positive sign to triples

    345 245 014 015 023 135 025 034 124 123

and negative sign to the others. This sign reverses under complement, and is balanced conditional on any single membership because every position occurs five times. In B give positive sign to any five complementary pairs of triples, negative to the other five. This sign is balanced and invariant under complement, hence also balanced conditional on any single membership. Use their product on ties. Each triple test touches at most one name in one of the halves, so its conditional risk is exactly that with fair ties.

At n=6 give output A for X=A={0,1,2}. From each complementary pair of nonpolar openings choose the one with two A members for output A, except reverse the three having A members 0,1. Give the opposite output to complements. This realizes the optimum by det6.py, which checks all triples in both directions. At n=8,10 multiplying the optimum by C(n,m) gives a noninteger, impossible for a deterministic rule with its best setup. At n=4 any nonconstant safe deterministic signal must split the six equally likely masks into two triples by the pair cap 2/3 and exact separation. Each class must contain one mask per complementary pair (each cut is the unique one leaving a specified pair unsplit). A three-edge selection of this form is a triangle or a star. One class is a star, whose central name belongs to every mask, causing failure on the other three names. Only a constant deterministic signal is safe.

Compare [Li](https://arxiv.org/pdf/1805.00533) on sign information about Gaussian projections. The coefficient √(2/π) is familiar. Here the finite law, simultaneous verification constraints and deterministic exceptions arise from a balanced finite panel. No assertion of absolute novelty.

Python 3.13.12. Run verify.py, ratios.py, revised.py, tie.py, parity.py, six.py, det6.py separately with python3.13 -B. tie.py preserves a failed product rule and parity.py preserves the n=12 failure. First version checked only one orientation of the designated tie, corrected in revised.py. Charged upper bound 139046 under 180000. A Slot sync invoked from the experiment directory reported no active Slot. Calling from the assigned Slot confirmed the same saved ID and lifted zero. Manifest 54352b34a20c91b988183c67746f73bf81d31ac1a94b32e0aa7ec5e50b3d0f8b. No timing or inference claims. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved b364fe6a7e67d5bce4a3d3a4e7584c61e454582a901feea7952ce95005b8b509, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

What is the marginal utility of a second disclosed bit when posterior second moments must remain fixed?

