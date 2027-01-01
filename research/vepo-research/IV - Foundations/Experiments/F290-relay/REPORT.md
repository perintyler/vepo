# Unbounded conflict size with seven chains and a fixed window

For every k≥2 there is a fixed feasible background of observations and short diagnostic replies with k proposed positive observations. Together the k are impossible. Every proper subset is realizable under the very same background. Seven chains suffice, every 14 consecutive actions must meet all chains, and the number of actions is 12(k+7). This is a compatibility test for proposals. A single truthful checker on one fixed order could never supply the contradictory union.

Thus arbitrarily high arity can be essential for exact compatibility. In particular even allowing a background of fixed positives was unnecessary for unboundedness as a lower bound on the size of some minimal obstruction. With only the negative background fixed, every conflicting subfamily of the displayed positives must include all k designated observations. This contrasts with the [Helly property](https://www.math.ucdavis.edu/~saito/data/tensor/bretto_hypergraph-theory.pdf#page=42) proved in F285 for positive observations alone and in F282 for two chains even with short explanations.

## Construction

Use n=k+7 blocks numbered 0 through n−1. The chain names are A B C M D F G. Positive cuts at local slots 7 and 12 of each block prescribe one of each chain in the first seven slots, followed by one additional occurrence of each of C M D F G. Thus the first occurrence of each chain in a block has a fixed global identity. Use the following strings for the first seven slots. In the explicit witnesses append CMDFG in that order.

    P  ABCMDGF
    R  CABMDGF
    S  MABCDGF
    T  DABCMGF
    U  FABCDMG
    Q  GABCMDF

Prescribe the whole first seven slots of block 0 to be P and of the penultimate block to be Q, by positive cuts. Add a cut after slot six of each block prescribing all except F, hence F seventh. The cuts of this last type at indices 4 through k+3 inclusive are the k variable observations. The rest are background.

Between adjacent blocks, on first occurrences, require A and B each to precede each of the following block's A, B and C by at most 14 ranks. For A to A and B to B this follows from the window rule. Also require C to next M, M to next D, and D to next F within 14. All seven cross-chain pairs per boundary can be reported simultaneously by distinct failed queries. Use F289's reference order construction on any one of the deletion witnesses. Each query omits its named earlier action and includes its later one on all witnesses. Each designated positive occurs on at least one of them.

## Why the union fails

Write X_i for the local slot of a first occurrence and e_i for min(A_i,B_i). Each edge gives a bound of the preceding slot plus two on its destination. In particular next A,B,C are all at most e_i+2. For i≤n−3 we have M_i≥3, since M_i leads to D and then to F two blocks later at slot seven.

Through block n−3 maintain e=1 or (e=2 and C=1). Initially e=1. When e=1 the next A,B,C fill slots 1 through 3. In the other case next A,B,C lie in slots 1 through 4 while next M is at most 3. If the next block is still within the induction, its M is therefore exactly 3. So A,B,C occupy 1,2,4. Both possibilities preserve the invariant. At the penultimate block Q has C at 4 and M at 5. The first case precludes C at 4, the second precludes M at 5. This proves impossibility without imposing any particular tail ordering.

## Why each observation matters

Drop the cut at block j. Use P up to but excluding block j−3. Then take R,S,T,U in blocks j−3 through j and Q thereafter. These transitions and repetitions of P and Q meet all required inequalities by the table. In particular the early occurrence moves from C to M to D to F in successive blocks. F is seventh everywhere except in U. The end blocks meet both fixed patterns. For C,M,D,F,G the repeated fixed tails put successive actions at gaps at most 12. A and B satisfy the adjacent bounds, with their first and last occurrences meeting the end windows. Thus these are actual orders, one for every deletion. The number of required chains and the span never change.

## Reproduction

Run python3.13 -B proof.py. It checks every deletion through the listed k=37 case (528 actions), windows, fixed pins, exact single exception and distinct failed queries. It also includes k=1 as a boundary control. Run search.py and bridge.py for the earlier unsuccessful finite permutation searches. The former exhausted selected small cases and hit planned limits on larger ones. The latter sampled relaxed boundaries with seed 290. Neither is used as evidence of impossibility. Sol relay290 suggested adding a third action to the two outgoing deadlines. The constructed instance then uses additional implications across successive blocks. Charges 620276+515000+86875=1222151, inference unknown. Saved 2eef28f6c6206be9aede28cad51eb77643ad6af7e5e7555d221ac8a783206793, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. EVIDENCE.sha256 digest 53e3cca648c43a4f1c6d6803731d09249bf411fcefa1ddbb3d37e1223676afc4.

Next audit by independent transfer equations and measure the implication for independent summaries of disordered subsets.
