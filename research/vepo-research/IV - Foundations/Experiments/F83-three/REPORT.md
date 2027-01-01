# Compressing three waves into two

On a common finite prior and binary deterministic test menu, write A and B for the maximum transcript entropies with three and two feedback waves respectively. The total number of tests on any path is at most k. Logs are base two. Over instances with positive A,

    inf kB/A = 2 log k + log log k + O(1).

The second term reflects that a two-wave planner can reserve early work to investigate several alternative continuations before the first answers arrive.

## Construction

Set l=log k. A context is uniform among m=ceil(k l) choices, an exit independently uniform among k choices. Use a=ceil(log m) identifier tests for the context. Within each context use b=ceil(k/l) tests encoding the exit by distinct binary words of weight two. Select the k pairs by successive cyclic distances on b positions, taking all translates at each distance before starting another, always below the antipodal distance for large k. Each position occurs at most Δ=2 ceil(k/b) times. Such tests are zero outside their named context. The remaining k−a−b fair payload bits each have a test gated to each context-exit pair, zero elsewhere. Three waves read context, exit and payload. Entropy is at least k−O(k/l).

For two waves charge log(mk) for context and exit together. Conditional on both labels, only correctly addressed payload tests contribute entropy. Consider a fixed first list. For each context mark the exits at which a context-specific test could return nonzero in this list, including any exit named in a payload test. There are at most kΔ marked pairs. Their total probability is at most Δ/m, so all payload entropy on these events contributes at most kΔ/m. On every other pair the first replies depend on context alone. The second list is fixed given context, so summing over the uniform exits gives at most k/k=1 additional bit on average there. This bounds B by 2l+log l+O(1). Giving labels to the analyst in the entropy chain rule does not give them to the planner.

## Two-wave strategies against an arbitrary three-wave tree

Spend the original first batch and let K be the remaining budget, L=log K. First replies have probabilities p_i and entropy H. Conditional on i, the two remaining waves have entropy A_i and start with b_i=x_i K tests. Write R=Σ p_i A_i/K, q_i=p_i A_i/(KR). Assume K sufficiently large and R>0. Then A=H+KR for an optimal tree. H≥R H(q) by entropy concavity since A_i≤K. The case R=0 is immediate.

**Fixed continuation.** On branch i a fixed list of at most ceil(7K/8) tests extracts at least

    (A_i/K)(L−O(1)+c L x_i)

for an absolute c>0. To see this, reserve floor(K/16) slots for some final payload and up to floor(13K/16) for selectors. By averaging over subsets one retains at least fraction α=min(1,floor(13K/16)/b_i) of selector entropy h, taking α=1 when b_i=0. The averaging fact follows by expanding entropy in any fixed order and conditioning only on preceding retained variables.

Put P=A_i−h. If P>0 the selector distribution tilted by conditional payload entropy has entropy at most h d/P, with d any upper bound on the remaining length K−b_i. This follows by the same mixture argument as F82. Some branch thus contributes at least P·2^(−hd/P) in expectation. Retain at least 1/17 of its final tests by averaging. This contribution adds to the retained selector entropy since conditioning on the full selector only reduces payload entropy.

Choose d=αK/(1+x_i/16), which is at least K−b_i for large K. With z=hd/P the combined guarantee is at least

    (P/K)(1+x_i/16) [ z + K·2^(−z)/(17(1+x_i/16)) ].

The bracket is at least L−O(1) by differentiation. If h≥3A_i L/K, the selector contribution alone suffices. Otherwise replacing P by A_i loses O(L²/K) inside the bound. This also handles zero payload.

**Advance work.** Let M be the maximum q-mass of any subset of branches with Σ x_i≤1/8. Run their second stages with the original first batch. After the reply, a selected branch can retain at least 7/8 of its entropy by taking a suitable fraction of the last batch conditional on its selectors. Other branches use the fixed continuation. Extra observations may be ignored. Chain rule gives, for some constant c>0,

    B/R ≥ H(q) + L + c L E_q x + K M/2 − O(1).

Separately, advancing just one whole branch and using all of its continuation yields B/R≥K max q_i.

## Entropy of the branches

Suppose B/R≤3L, as otherwise the desired bound already holds. Thus max q_i≤3L/K and M=O(L/K). Set M'=max(M,1/K). Among x_i≤1/8 call an index exceptional if q_i>16M' x_i. If their total size exceeds 1/8, a subset of size in (1/16,1/8] exists by taking one large item or accumulating small ones, contradicting the definition of M. Therefore they fit in one bin and have mass at most M.

For other small indices,

    −log q_i + c L x_i ≥ log(1/M') + log L − O(1)

by minimizing −log x+cLx. For larger indices the same follows from q_i≤3L/K and x_i>1/8. The exceptional weight costs O(ML)=o(1). Finally log(1/M')+KM/2≥L−O(1). Hence B/R≥2L+log L−O(1).

Since B≥H, the ratio A/B is at most 1+K/(2L+log L−O(1)). This is eventually increasing in K≤k, and inversion absorbs the extra one into the bounded remainder. Bounded K gives a bounded ratio by flattening the last two waves using F82. This completes both directions.

## Evidence

Sol wave_collapse showed why binary routing bits for k contexts are too easy to prefetch and independently obtained a weaker construction with more contexts. Sol prefetch_audit supplied the selector averaging argument and the cap on log(1/M'). This extends F82's entropy-weighted mixture to a common-instance comparison with an explicit choice of which continuations to start early. See [Yang, Dang and Fischer](https://eecs.wsu.edu/~zdang/papers/entropygain.pdf) on information in test trees and [Kirsch et al.](https://arxiv.org/pdf/1906.08158) on choosing batches by joint information. No priority claim.

Python 3.13.12, seed 83. The original python3.13 -B verify.py checked eight cyclic constructions from k=128 to 16384 and then halted at its structural guard during the initial profile grid. Keep first.txt including that failure. python3.13 -B remainder.py checked a reduced fresh grid of 392 profiles by exhaustive subset search and 1160 selector patterns on 19 positions. No claim that the original 560-profile run finished. Charged 125000 conservatively plus 53552 of the reserved 60000. Manifest baf7db019d57098213800601e3d1defb5cfda181ccb8587313175cc82ba17ca7. No timing, source change or inference estimate. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 7e0f059064c524195011f10cbef00cbbd1d5a4321231bc38daf29e06caeee52a, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Can the cost of eliminating one feedback wave be computed at every fixed depth?
