# Six edits break the tree rule for uncertain measurements

Suppose a compatible edit set M has m≥2 members. Stable scalar values are arbitrary apart from exact zero baseline and singletons and known exact F(M)=D. Intermediate subset S has a reading interval of width at most w_S. On an allowed split A,B (disjoint nonempty with A,B,A∪B available), a receipt requires that the intervals certify a strictly nonzero difference F(A∪B)−F(A)−F(B). No additional consistency constraints relate different latent values. The goal is at least one **particular** certified split. Full access is allowed, so the question is whether any amount of measurement suffices.

## Exact robust threshold

Use coordinates for all available nonsingletons. Write b_t=e_(A∪B)−e_A−e_B for split t, dropping singleton terms. Let c_t=(w_(A∪B)+w_A+w_B)/2 with exact sets having zero width. The guarantee holds iff |D|>τ where

    τ = min Σ_t c_t |λ_t|    subject to Σ_t λ_t b_t=e_M.

Infeasibility means τ is infinite. For a given signed identity it suffices to request all sets in its nonzero terms. If every split can still be zero, the reading centers x must obey |b_t·x|≤c_t. This implies |D|≤τ by the triangle inequality. Conversely maximize x_M over those inequalities. Linear programming duality gives precisely the displayed minimum by splitting signs. Every finite optimum is attained. Symmetry and scaling attain every D between opposite optima, and in the unbounded case every finite D. Use those centers with maximal allowed widths. Every split admits zero in some completion of the intervals, so no particular one can be certified. Those completions can differ. This is the geometry of weighted minimum ℓ₁ representations as in [Chen, Donoho and Saunders](https://epubs.siam.org/doi/10.1137/s1064827596304010), here applied to the verification of interactions.

A binary decomposition tree summing its defects once gives a feasible identity. Its cost is the sum of widths of the proper internal sets, since each appears twice. If coefficients are constrained nonnegative, every feasible identity is a fractional mixture of trees. Indeed start at M and choose a split at each internal set proportionally to its outgoing coefficient. Conservation at each proper nonsingleton says total outgoing mass equals the expected incoming mass. By decreasing set size the expected multiplicity of every split is exactly its coefficient. Thus the best nonnegative identity has the cheapest tree cost.

## Sharp breakpoint with all subsets available

For m≤5 even signed identities cannot improve the tree threshold. Let T_S be the cheapest tree cost within S excluding its root, zero on singletons. Take D=T_M. Give S the band with lower endpoint min(T_S,D) and width w_S. The parent lower endpoint is at most the sum of the two child uppers by the tree recurrence and truncation. For the reverse inequality every pair has lower endpoint zero. At most one child can have size ≥3. If there is one, its parent is either full or has size four immediately below the full set. In either case the parent upper endpoint is at least D since a four-set can be joined to the remaining singleton. Hence the child lower sum is at most the parent upper. Every split still allows zero.

For m=6 let pairs have width W≥3 and every other intermediate set width one. Every tree has four proper internal vertices, at least one pair. The chain realizes W+3. Yet **τ=6** for every such W. Write 123 for a set of three positions. Use these two chains, paying for the seven defects formed by the six indicated extensions and one split.

    123 ⊂ 1234 ⊂ 12345 ⊂ M
    456 ⊂ 1456 ⊂ 12456 ⊂ M

Add the six singleton-extension defects and subtract the defect for 123 and 456. The result is exactly D. Every intermediate band appears twice in absolute cost. At D=6 take pairs [0,W], proper sizes s=3,4,5 bands [s,s+1]. Each split still allows zero, by direct addition. This proves the signed result is exact. For W=50 the two guarantees are 53 and 6. The ratio is unbounded as W grows.

## Exact readings on restricted families

Even at zero widths, binary decomposition and repeated local inference can both fail. Keep only the singleton sets and the seven distinct nonsingletons in the two chains. Knowing that all defects vanish, repeatedly infer the third term of a split as zero when the other two are zero. There is no measured pair, so this rule cannot even start. Nonetheless the signed identity forces F(M)=0. The obstruction resembles the failure of iterative recovery on an erasure stopping set, where global linear elimination has more information.

Sol split_closure found this sparse example and the minimality argument. With at most five elements, every available pair is in the closure. In any available split at most one child is outside the closure. The number of outside terms cannot be one. If two, they must be parent and one child. Assign one to all outside terms and zero to all others. Every defect vanishes. Thus whenever the full set is outside the closure it need not vanish. The lead also checked a different overlapping construction using a sliding window of three positions.

## Evidence

Python 3.13.12, deterministic python3.13 -B verify.py, seed 70. Checked all disjoint splits for the primal interval constructions on 180 small weighted cases and every integer W from 3 through 50. Exact integer verification of two signed identities with 13 and 15 measured sets, for which closure reached only 6 and 7 sets respectively. No numerical LP solver needed. Reservation 98400 structural checks plus unused 60000 retry. Manifest 8214a83d4b0d6acf121c234240a017afc44da46adeab62630cef8697c3548a55. No source change, timing or model cost estimate. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 892dc615b001f893e6a7992b84385bfce26c6db97f27aae7d5a096b9b06c90ef, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Next ask whether these signed certificates can be searched in waves without first measuring every term and how to choose a certificate under both precision and probe budgets.
