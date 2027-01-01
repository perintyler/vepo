# The price of a shared observation

Fix independent finite atomic inputs under a common product prior. Their entire Cartesian product is legal, including any zero-mass values. Each task i must output a local function of a fixed set E_i of atoms. A verifier may read individual atoms in R adaptive batches. It can reject but never return an incorrect result. Each atom is charged at most once across the whole computation. Define V as the maximum expected discounted success of one joint strategy, with each read a multiplying factor 2^{−λ_a} for λ_a≥0. A transcript is successful only if all outputs are forced.

Choose w_i>0 with Σ_{i:a∈E_i}w_i≤1 and nonnegative local prices λ_{ia} with

    Σ_{i:a∈E_i} w_i λ_{ia} ≤ λ_a.

Tasks can also be omitted. Let V_i be each local optimum at those prices and the **same marginal product prior**. Then

    V ≤ ∏_i V_i^{w_i}.

This covers arbitrary global routing and coordination between waves. It requires the declared scope constraints, not just a bound on realized reads in each transcript.

## Proof

At a fixed transcript the unobserved atoms remain independent with the original prior. Each task has its own restriction. With zero waves remaining, the forced-output indicator of all tasks is bounded by the weighted product of local indicators. For a given next batch, its global discount is bounded by the product of discounts on the intersections with E_i raised to w_i by the price inequality. Use the inductive bound after the batch. The local optimal continuation values depend only on their own incident answers. Apply the [fractional matching form of generalized Hölder](https://proceedings.mlr.press/v76/wang17a/wang17a.pdf) to the product over this batch of independent observations. This bounds its expectation by the product of the local expectations to those powers. Multiplying in the local discounts and optimizing the local batches separately yields the claim. Repeated probes can be replaced by local storage.

For M messages and a cost cap B at a common per-read price λ, coverage implies

    log₂ M ≥ Σ_i w_i (−log₂ V_i) − λ B.

As in F176, analyze each fixed message under the original product prior before the union bound. The argument combines fixed-scope fractional matching with [discounted query scores](https://arxiv.org/abs/2512.08268).

## Split the price as well as the overlap

Suppose t tasks each need the parity of one common bit and a distinct private bit. Every output requires both inputs so exactly t+1 reads are necessary jointly. With w_i=1/t and equal local prices λ the exponent gives just two reads. Instead charge every private bit tλ in its own task and retain λ on the shared bit. The bound becomes exact. Thus the unweighted version can lose an arbitrarily large factor in the predicted work. At each observed restriction the same argument can also be restarted on the remaining essential coordinates.

## Failure for separately optimized hard distributions

Let v denote the maximum over mixed strategies of their minimum discounted success over inputs. Substituting separately minimized hard priors in the product inequality is invalid.

Sol overlap_pressure supplied three conjunctions on six bits, (¬a,b,x), (¬b,c,y), (¬c,a,t), where each tuple denotes an AND. Each individual worst score is z³ at discount z per probe. Each true conjunction certifies the two others false. If none is true one falsifying literal per conjunction suffices. A uniform three-subset of the six atoms therefore certifies every input with probability at least 1/20. At z=1/10 this gives v≥z³/20>z^{9/2}, contradicting the putative half-weight bound in just one wave. Under the common uniform input law the fixed-scope bound holds.

Even agreement on every overlapping marginal is insufficient. Give every edge of the complete graph on t≥5 vertices a bit. Its endpoints read it in opposite polarities. Each vertex must report all its incident readings and also a private p-bit vector if all those readings agree. A local hardest prior can choose a fair common local reading and fair private bits. These priors agree on each pairwise intersection, a single fair bit. Local worst scores with at least two waves are z^{t−1+p}. Half-weights would predict joint cost at least binom(t,2)+tp/2.

Yet at most two vertices have all their readings equal, since any two such vertices must have opposite common values. Two can be active. Read every edge, then only the active private vectors. The exact worst score is z^{binom(t,2)+2p} since an input with two active vertices forces all those reads. For p much larger than t² the ratio of the invalid predicted cost to true cost grows like t/4. The joint states are ordinary independent coordinates. It is the independently chosen hard priors that cannot coexist.

## Evidence

Run python3.13 -B verify.py and signed.py. Exact adaptive optimization on the triangle at z=1/10 checked both price rules through three waves and all 64 three-subset certificate counts. The second script checked all edge assignments through six vertices. Charge 150497+202008 structural units. Inference costs unknown. Saved 0e32fb7627a509676a8ce8e10098e1386f7f6e6e7bf3a248d7229ccb4a145d4a, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. No Slot change. EVIDENCE.sha256 digest 22a410b0269241120ce71b9de5be18ca90c3f364c04814513e3d81b246f96fda.

Next ask how to recover a genuinely global verification rate when neighboring tasks share inputs but the interaction graph can be split at low cost.
