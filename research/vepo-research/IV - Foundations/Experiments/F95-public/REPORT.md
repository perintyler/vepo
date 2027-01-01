# One public bit, private checks and the effect of observation cycles

Consider the F94 model of any number of aligned audits on n even paths, D=n−1. Each auditor uses the same policy given a discrete public seed C and independent private randomness. The policy works for every team size without changing its law. Each requires fair singleton savings n/4. Errors on fixed larger sets must satisfy p=n/(2D) per auditor and p^s for simultaneous errors on any s auditors. Alignment is 4 E overlap/n−1. Inputs may be arbitrary and correlated.

**Theorem.** To achieve alignment λ/D with 0≤λ≤1 requires at least h₂(λ/(1+λ)) bits of public entropy. Larger alignment is impossible. Local opening entropy conditional on C is at least log₂D. For n=4^d≥64 the common bound is sharp for every λ, and both are sharp together at λ=1. One realized opening then identifies the entropy-minimal public bit. Moreover all subteam guarantees are robust to input choice based on visible opening masks **if and only if** the visibility graph is acyclic. The latter assertion holds for every policy under the stated assumptions, with a worst-case choice of input rules.

## Public entropy

Each fixed larger input has conditional failure probability at most p almost surely. Otherwise replications of this input on arbitrarily many sites violate the product bound (take high moments). There are finitely many inputs. By maximum savings and the F91 pair average, every conditional opening is a balanced cut and all conditional pair separation probabilities equal p. For its sign vector z normalized to unit length, in the D-dimensional space perpendicular to constants,

    E[zzᵀ | C]=I/D,   E z=0.

The second equality is marginal fairness. Each conditional atom has mass ≤1/D by projecting along that atom. Let v_c=√D E[z | c]. Projection onto its own axis gives norm ≤1. Conditional independence gives λ=E ||v_C||².

Sol shared_bit independently proved the sharp entropy inequality in this relaxed moment problem. For an atom of mass a≥1/2 the zero mean bounds its norm by (1−a)/a, so λ≤(1−a)/a. Group the other atoms and use monotonicity of binary entropy on [1/2,1]. With no such large atom the min-entropy is already at least one. This proves the lower bound, including the constant seed when λ=0.

At equality for λ>0 the seed is binary with masses 1/(1+λ) and λ/(1+λ) and opposing means v equal to λe and −e for a unit axis e. The smaller atom forces √D z·e=−1 by zero variance. Under the heavier atom that projection has mean λ and second moment one. The probability of −1 is at most (1−λ)/2 by the one-sided variance bound. Thus Bayes misclassification from one opening is at most min(λ,(1−λ)/2)/(1+λ). At λ=1 the bit is recovered exactly. Entropy optimality matters. In the F94 uniform anchor construction one mask leaves n/2 possible anchors.

## Sharp construction

Use F92's Sylvester rows multiplied by the quadratic signs, indexed by nonzero binary words. Each orientation and its global reversal is a valid conditional law when rows are uniform. Indeed the triple and quadruple bounds use only absolute odd moment bounds and even products. When analyzing the global reversal include the reversed constant row, which never gives a single hit for two or more faults. Each oriented law has normalized mean of length 1/√D by orthogonality and second moment I/D.

On the smaller seed value take the reversed law. On the heavier value take the forward law with probability (1+λ)/2 and otherwise reverse it, using private draws. This attains the required means, conditional risk, fairness and public entropy. It also attains the stated Bayes error since both reverse components use identical distributions. At λ=1 each conditional menu consists of D equiprobable rows. These are Shannon bounds for exact distributions, without rounding to fixed-length binary strings.

## When proposals can adapt to disclosed batches

All opening masks are drawn in advance. An edge i→j permits j's fault set to be a function of i's opening, with the public seed always visible. No dependence on the local draw except through disclosed edges. Additional input randomness may be conditioned away if independent of the private draws. The contract is unconditional over those draws. With a DAG expose sites in topological order. Each selected input then has conditional risk at most p, so repeated conditioning proves every subteam bound. Learning the public bit does not break this proof.

For any directed cycle of length l choose three names and two doubles A={1,2}, B={1,3}. For each opening write U,V for their separation indicators. Given C, each has mean p and P(U=0,V=1)=p/2, since P(U≠V) equals the separation probability for {2,3} and their means agree. Choose A if the predecessor has U=1 and B otherwise. Conditional transition weights for a separation from predecessor bit (rows 0,1) to own U (columns 0,1) are

    [p/2   p/2]
    [ 0     p ].

By conditional independence the probability of all cycle separations is the trace of its l-th power, p^l+(p/2)^l. Each split forces a wrong answer via the singleton transcript. All other visibility edges can be ignored. Thus a cycle permits a strict excess even with only one incoming bit per site. The inputs are functions of masks, so no cyclic computation of the inputs themselves is needed.

Compare [Kumar, Li and El Gamal](https://arxiv.org/pdf/1402.0062) on the entropy needed to generate a specified joint distribution, and [Riis](https://www.combinatorics.org/ojs/index.php/eljc/article/view/v14i1r44) on guessing games. Here the joint law is a design variable constrained by work and verification, and a local choice selects a failure event rather than guessing an entire symbol.

Python 3.13.12, python3.13 -B verify.py. All labelled uniform four-path openings on chains and cycles of lengths one through six, both 64-path twists (triple peak 30/63), and five rational alignment fractions. At three sites the chain had 64 joint failures versus 72 on the cycle out of 216. Charged 144688 under 180000. Manifest ebeb0f4f3902d5c1c23d98a91ec3f171c92b858a52c233faa06bd83e4b993b44. No timing or inference estimate. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 4f65fc42da56f52d057c12b96bdc0e4122d29f4585b4cd6cc451685af65f02de, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

How much simultaneous error can arbitrary observation graphs create, and when can a planner eliminate it without imposing a global disclosure barrier?
