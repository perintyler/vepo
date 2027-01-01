# Discovering an inverse when learning the support itself is hard

Let f(x)≥0 count paths spelling a length-L word in an explicitly given layered automaton. Use rational linear word representations, an initial row, one matrix per layer and letter, and a final column. Width is maximum row dimension. Write w for the width of f after incorporating any acyclic epsilon closures. Let R be the minimum width of any rational representation g satisfying

    f(x) g(x) = 1 whenever f(x)>0.

No condition is imposed on other words. Neither R nor g is supplied.

**Theorem.** Exact support counting, even with arbitrary later byte masks, and uniform unranking take deterministic time polynomial in the input and R. The algorithm can stop early on a verifiable certificate. No bound on the size of a witness g's rational coefficients is required. Under RP≠NP a similar theorem parameterized just by the minimum support width is false even at width two for general layered graphs.

The starting point is [Beimel et al. on learning multiplicity automata](https://languagelog.ldc.upenn.edu/myl/ldc/morph/beimel.pdf) and [linear equivalence tests and Hankel rank](https://lmcs.episciences.org/908/pdf). The step here is replacing an unavailable full equivalence oracle by a weaker one for a different function, with an independent rank bound on the total function used for membership queries.

## A learner with a one-sided check

Pointwise products tensor the layers, multiplying widths. The canonical reciprocal u is 1/f where positive and zero elsewhere. It has a membership oracle by graph evaluation. Crucially u=f g² for **any** witness. Thus u has width at most wR² even if g behaves arbitrarily off the support. The matrix H_i(p,s)=u(ps) of length-i prefixes and complementary suffixes consequently has rank ≤wR² by factoring through the cut. Denote these ranks by r_i.

Given a candidate h for u, find a word witnessing f²h−f ≠ 0. This rational series has width ≤w² width(h)+w by tensor and direct sum. For each layer keep independent actual prefix rows, extending only these for the next layer. Linear transitions preserve spans. At the end, some basis row has nonzero final output iff a witness exists. Such a witness is necessarily accepted and is a genuine error for u. Conversely a successful check certifies f h=1[f>0] **everywhere** since f already vanishes on rejected words. Thus the oracle may stop learning early without ever certifying h on rejected words.

## Explicit refinement

Empty support is handled by reachability. Otherwise take an accepted word a. Initially at cut i keep the prefix and suffix of a as singleton lists P_i,S_i, so A_i=H_i[P_i,S_i] is invertible. For each letter b extending cut i define

    M_i(b)= [u(p b s)]_(p∈P_i,s∈S_(i+1)) A_(i+1)^(-1).

Take initial scalar one and final column u(P_L). The endpoint bases remain singleton. Test this hypothesis using the oracle. On a counterexample x, at some position i with b=x_i and remaining suffix y after b there must be a row p∈P_i such that

    u(p b y) ≠ M_i(b)[p,:] u(P_(i+1) y).

Otherwise substitution backwards gives h(x)=u(x). Add pb and y to the lists at cut i+1. The difference is the new Schur complement, proving invertibility, so neither row nor column was present. Only membership queries are needed. The number of counterexamples is at most Σ_i (r_i−1). All matrices use widths at most wR². Summing the verified product transitions over permitted bytes gives exact counts. Prefix self-reduction or a suffix table then gives lexicographic ranks as in F60.

Each path count has polynomial bit length in the graph description, including binary edge weights. Membership denominators have the same bit bound. Clearing all denominators of each learned table uses at most the sum of their bit lengths. Determinant bounds on minors then give polynomial bit sizes for entries of the learned matrices. Clear denominators per layer again for propagated products, counting at most exponentially many summands of polynomial bit length. Exact rank calculations can use fraction-free elimination on actual prefix rows. This reasoning depends on canonical values only. If R is huge the guarantee may be impractical. A rank cap hitting a limit is inconclusive.

## Why the choice of target matters

For a CNF formula use a path per falsified clause. Choose the clause and check falsification while scanning the assignment. This gives a polynomial nonnegative graph. With zero or one satisfying assignment its support is either all words or all but one, representable even by a deterministic width-two layered machine. Its size distinguishes those cases. By [Valiant and Vazirani isolation](https://ics.uci.edu/~vazirani/ValVaz.pdf), a polynomial algorithm on that promise would give RP=NP. Use the promise bound as a cutoff for off-promise calls. A unique assignment can be recovered by testing restrictions, which preserve the promise in the isolated case, and verified directly to exclude false positives. The test f(c−1)=0 alone would accept the constant-one candidate c in every case. An inverse certificate escapes this obstruction. Sol partial_inverse independently identified the same barrier while leaving the full inverse question open.

This argument concerns general layered graphs. No transfer of this hardness to independent menu concatenation is assumed. A low support width says little about inverse width. On two n-bit halves with integer values x,y use f=1+x+y, computed by tracking the constant and an affine running sum at width two. Support is full but the middle inverse matrix has rank 2^n. A vanishing linear combination of its rows defines a rational function Σ a_x/(1+x+y) with 2^n zeros and numerator degree at most 2^n−1 over the common denominator. The numerator vanishes identically and evaluation at each pole after clearing denominators forces every a_x zero. Conversely f equal to the product of distinct primes for the positions containing ones has 2^L levels but R=1. The two examples separate this criterion from the level count of F60.

## Evidence

Python 3.13.12, seed 61, deterministic replay python3.13 -B corrected.py. The first attempt verify.py failed a truth-table assertion. Its pivot iterator read entries from the old vector after replacement. FIX.md gives the correction and reserve. All 40 random binary systems passed after correction, five empty, 63 total refinement passes over nonempty cases, at most five per case. Checked pointwise support and masked counts. Cauchy examples through n=3 needed middle ranks 2,4,8. The 16-position product used 17 cached distinct membership evaluations and a single refinement pass plus initialization. Verification still processes the explicit graph. A hand case (1,2,3,0) passed with inverse width one despite a nonzero extension on the rejected word. The accepted entries determine that extension's missing entry by rank one. No correctness assumption on that value was used.

179000 structural units reserved inclusive of correction, cap 185000. Manifest e5d8a472562f6b86f714f6e82d8295a3e573e067786cec642123f842f46af66f. No timing or model cost estimate. No source change. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 8e803cecd7ea9e0d259cc4434c230cb8a58860c8e0bc1f773266c8b4942b4d7b, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Next question is how to exploit the certificate on real byte graphs without constructing a square of the entire graph or depending on every possible byte.
