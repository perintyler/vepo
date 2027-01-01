# How much of a pending audit can be disclosed safely?

Uniform half-panel X of n=2m≥4 paths. Inspect X first, stop and report seen faults if exactly one hit, otherwise check the rest. Release a randomized signal before the fault set is fixed. For any adaptive choice of at least two faulty names the risk of exactly one hit must be at most p=m/(n−1). We optimize two different utilities, mutual information about X and expected overlap of X with a half-panel of names prepared on the strength of the signal. No setup action certifies correctness.

**Characterization.** For almost every signal, all pairs must have separation probability exactly p and every triple and quadruple must have single-hit probability ≤p. These conditions suffice. Indeed on each signal the average pair risk is p by balance. An adaptive adversary chooses a worst set, so the maximum must equal p almost surely. With pair moments fixed the sign sum T over k names has E T²=k(n−k)/(n−1). For k=5 use T²≥1 with value nine on a single hit. For k≥6 use k/(k−2)²≤1/2. This proves sufficiency. Independent local mask-signal pairs let any team see everyone's signals before fixing inputs, even with cyclic visibility. Conditional on all signals the remaining draws are independent and each single-site bound holds. Separate marginal conditions alone would fail under correlated residual draws, e.g. identical openings at every site and no signal.

## Information

Conditional entropy is at least log₂(n−1) by F91 applied to each posterior. At every power-of-two n the exact maximum mutual information in bits is

    log₂ C(n,m) − log₂(n−1).

Expose a uniform permutation of path names, then privately choose a uniform nonconstant Sylvester row in that labeling, using the anchor orientation. Marginally X is uniform. Equivalently one may sample the signal given X by the reverse conditional law. The signal need not be economical to transmit. Each specific pair-separation bit is independent of it. At most one actual inclusion bit can be fully predicted at any given signal, because two deterministic bits would fix their separation. The anchor construction identifies one excluded path.

## Half-panel preparation

Let Y be the prepared set, j=|X∩Y| and t=4j−n. Conditional on the signal, pair separation fixes E t²=v=n²/(n−1). Let a,b be adjacent values of the nonnegative lattice of possible t bracketing √v. Except at the five even sizes below, the **exact** maximum overlap equals

    n/4 + (v+ab)/(4(a+b)).

The upper bound is the lattice interpolation in F93. To attain it choose Y uniformly, then choose t from a,b matching v and sample X uniformly given its overlap. The signal is Y. For small exceptional sizes take the following distributions instead. The three weights correspond to the three listed j values.

| n | j | weights | maximum | dual coefficients |
|---|---|---|---|---|
| 6 | 1,2,3 | 3/10,3/5,1/10 | 9/5 | 3/4,1/16,1 |
| 8 | 2,3,4 | 4/7,8/21,1/21 | 52/21 | 4/3,1/24,4/3 |
| 10 | 2,3,5 | 0,25/27,2/27 | 85/27 | 5/6,1/24,10/3 |
| 12 | 3,4,6 | 10/33,15/22,1/66 | 41/11 | 3/2,1/32,10/3 |
| 16 | 4,5,8 | 0,224/225,1/225 | 376/75 | 8/5,1/40,28/5 |

For verification, write f_j(r,s) for the probability a sum of independent hypergeometric counts equals one. Their populations have size m with j and m−j successes respectively, drawing r and s names. These are the conditional single-hit probabilities on r names in Y and s outside it by symmetry. For arbitrary posteriors they are obtained by averaging over all sets with those counts at fixed overlap. Each exceptional dual (u,w,h) has h≥0 and satisfies j≤u+w t²+h f_j(0,3) for every j, giving the upper bound u+w v+h p. Direct rational checks verify all constraints and equality.

Under the adjacent law all pairs have the right separation probability by exchangeability within halves and the prescribed moment. For n>512 and any k=3,4 given Y,t, coupling the two without-replacement draws with replacement costs at most C(k,2)/m in total variation. Replacing their hit probabilities by 1/2 costs at most k(1/√(n−1)+4/n)/2. The total is below 1/8 for triples and 1/4 for quadruples. Their independent unbiased probabilities are 3/8 and 1/4 respectively. Remaining cases are covered by the exact checks through 512. The n=16 outside triple has probability 15/28 under adjacent interpolation, exceeding 8/15. Sol signal_utility independently obtained the overlap bound, asymptotic construction, linear program and this obstruction.

Both utilities can be near-optimal simultaneously. At n=4^d≥64 use the F92 twisted rows instead of the anchor in the information construction. Conditional mean signs are (±√n−1)/(n−1) with the positive Walsh sign occurring (n+√n)/2 times. Assign positive setup signs to any n/2 of those names. The expected overlap is n/4+n/(4(√n+1)), attaining the leading gain while maximizing information.

Compare [Rassouli and Gündüz](https://arxiv.org/pdf/1712.08500) on information release under independence constraints. Here the protected variables are all individual pair separations, coupled with additional higher-order inequalities. Joint independence of the entire vector of separations from the signal is unnecessary.

Python 3.13.12, python3.13 -B adjacent.py and python3.13 -B dual.py. Charged 6120+4260 under 180000. Manifest 39dcc8f3fc5ad55dbbd75e10dd10a4b2a0e630cc9e63ac55f835b6d47c9f951a. No timing or inference estimate. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved b364fe6a7e67d5bce4a3d3a4e7584c61e454582a901feea7952ce95005b8b509, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

How many bits must the signal itself consume, and can a deterministic coarsening of an existing batch reach the information limit?
