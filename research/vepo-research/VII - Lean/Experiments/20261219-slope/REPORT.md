# Uniform crossing capacity is exact

**The lower endpoint T+1 is always achievable.** For g≥1 groups of d≥2 paths and n total calls, an exact adaptive policy exists if and only if n>0 and g≤U(n−1,d). This settles the uniform adaptive question in Round 9 Foundations, SHA-256 a4c2f422442e02f32552452b67881b085dc5a69593149effdb6104d17983f312, manifest fff367a3f1dd0166e0c8ef9fd8c9d640107aca7a0b3add5b91035514e526a595. At d=128 and g=2^121, 165 calls are necessary and sufficient. Both the universal theorem and the large arithmetic instance now have kernel-checked proofs.

## Exact model and scope

FiniteCalls.GridCost uses the full product Fin g × Fin d and all rows and local paths once. A world has no failure or loses all paths except one within exactly one row. The survivor identifies the failed object. A call requests any subset, returning anonymous erasure if any requested path was lost and all requested stable Boolean labels otherwise. The goal is exact diagnosis plus all live labels for every independent assignment. Tree depth n counts total calls, with empty calls available for padding. FiniteCalls.crossingLaw includes zero via positiveCalls. largeGrid substitutes the released grid at every n. CapacityLaw.calls allows ambient types with additional paths, which is a different interpretation unless lists enumerate them. Use crossingLaw for the literal grid.

Proofs are existential. There is no bound here on compiler memory or computation, and no claim about native failure attribution. A named error, partial replies, retries with fresh data, prior label constraints, or a provider restricting subsets can invalidate this model. Boolean labels suffice as a lower-bound alphabet for unrestricted labels with two alternatives. The erasure-based construction can request arbitrary payloads, but the end-to-end Lean type uses Bool. No native Vepo model of these failures was identified. The previous milestone's disposable abstract provider expanded schedules on small grids. No new Rust experiment.

## Why the extra call disappears

Groups.u t i denotes U(t,i+1). The base U(t,1) is 2^t and U(0,k) vanishes for k>1. For t=s+1 and k>1 put C=2^s, A=U(s,k), B=U(s,k−1). Then U(t,k)=min(floor(2C/k),A+B). The prior crossing bound counts untouched groups on success, touched groups on erasure, and total volume. The old problem was fitting all the peeled singletons on success when there is no extra depth.

Pack t k g h represents h groups of size k+1 and g−h of size k. All cases require h≤g, h<k, g≤U(t,k) and kg+h≤2^t. The induction in Attainment.attainable permits h=0 unconditionally. If h>0 require k≥3 and either

* g+k²≤U(t,k), or
* g=U(t,k) and (k+1)U(t,k+1)+g>2^t.

Call the strict inequality the trigger. The second case accommodates a fully populated erasure subtree. It may lack room in its own volume bound for an extra whole group. What matters is room in the sum of its two child bounds.

1. For every k≥2, if U(t,k) is below its volume floor then (k+1)U(t,k+1)≤(k−1)U(t,k). This is Slope.slope. Consequently a trigger forces equality to the volume floor. To propagate the inequality, write b=U(s,k), c=U(s,k−1). Below the floor the new value is b+c with k(b+c+1)≤2C. The prior slope for c, or the floor lower bound on c, gives (k+1)b≤(k−1)c and shows b is itself below its floor. Add the prior slope for b. Growth.enough and lots justify the rounding bounds in this step.
2. For t>12 a trigger gives U(t,k)+k²≤A+B. In Reserve.near, k²A+C≥kC follows from the previous slope or the floor for A and the trigger. Then B must attain its floor, since the contrary slope would force kA+2B≤kB, inconsistent with that lower bound and (k−1)B≤C. Combining A≥C(k−1)/k², B>C/(k−1)−1, and U(t,k)≤2C/k gives a surplus greater than C/(k²(k−1))−1. The large regime uses C≥k^6. Widths beyond the diagonal have zero capacity. Threshold.firstLayers verifies the small arithmetic base for s<32 by kernel reduction, independently of Python.
3. For a mixed case with this reserve in A+B, send y=max(h,g−B) whole groups left including all larger ones. If y=h, Diagonal.tiny and the reserve force s≥k+1. The h larger groups fit as a uniform problem by edgeLow. Diagonal.exponential gives C≥2(k²−1), enough to peel all remaining groups. The corresponding uniform case y=0 just peels everything.
4. Otherwise x=B groups go right. The left count y is at most A and retains the k² reserve if mixed. Keep e=max(0,ky+h+B−C) groups intact on the right, peeling the other B−e. Left volume before peeling is at most kA. The right volume fits by the parent volume bound and (k−1)B≤C. If e>0 then kA+B>C, exactly the trigger at width k−1. Thus B attains its floor and e<k−1. Positive e is impossible at width one or two. Apply induction to both sides and fill the left spare leaves with the peeled singleton states. This is Enriched.promoted and Attainment.splitMax.
5. Boundary.initial handles triggered states lacking the reserve below depth 13. Ten width-depth pairs have positive available remainder. An eleventh plan at depth 10 and width 5 is a dependency. The explicit plans reduce h from its maximum by shrinking groups. At depth 9, 85 sixes with two upgraded to sevens expose a failure of always sending the larger groups together. That rule would require two sevens at depth 6, where only one fits. Boundary.detour keeps one seven on success and peels the other at depth 7. The resulting right state is one six and seven fives. Keeping the six and peeling the fives completes the repair. This extra mixed case is stronger than the uniform parent needs.

CapacityLaw.capacityLaw combines existence with Crossing.uniform. Uniform.exactCost and the previously verified loss-mask shift convert damaged-world identification to full acquisition. Arbitrary mixed profiles are still outside the theorem. The earlier (3,4,4,5) obstruction survives.

## Checks and independent challenge

The scalar regression checks 28,920 cells through depth 240 and the failed same-side rule. boundary.py emits candidate terms for small cases. The kernel checks every term and coverage of the exceptional set. No Python computation is trusted in the theorem. A draft diagnostic loop printed after descending below zero and was interrupted. The retained test uses bounded steps. Early arithmetic drafts used a false diagonal estimate U(1,1)≤1, corrected to include the singleton case. A first exception predicate forgot to restrict to insufficient reserve and was rejected by the kernel. Sol independently checked the reserve induction, including the need to charge h in establishing the trigger. A separate Sol audited types against the release, flagged ambient-product and zero-call caveats, and confirmed the finite specialization. Inference costs unknown.

[Nikpey, Sarkar and Bidokhti](https://arxiv.org/abs/2412.17751) use a prior on correlated hypergraph states and analyze adaptive group tests. This result gives an exact worst-case threshold on one specific family, with independent label acquisition and no prior. No priority claim outside this comparison.

## Replay

Slot 29, owner ~/repos/vepo, base d6036f206787580a4b0f6d8548b43e1579589ecf, clean CLI and MCP 2bb27f6. Guarded op 3131 on vfr-1219-lean changed 0a236da5b60a8e998c30180514893f64b3969503bb818701f78156dc4ebdbdae to 23677c252245e2ecc1a98baf37bd1a46657dac002f75b9242528ce97c0337904. All 96 paths checked by mode, bytes and full revision. Scoped Vepo check selected cargo fmt only with inherited host lock advisory. No Rust tests selected.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 9
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-slope/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/slope_control.py
    python3.13 -B research/lean/boundary.py | diff - <(sed -n '/^theorem at4x3/,/^def special/{ /^def special/!p; }' research/lean/Proofs/Boundary.lean)
    CHECK_CHANGED_FILES="$(vepo ls 23677c252245e2ecc1a98baf37bd1a46657dac002f75b9242528ce97c0337904 research/lean)" vepo check

Lean 4.37.1 fresh replay audited 67 modules and 426 named theorems. 46 have no axioms. Overlapping dependencies are propext 380, Classical.choice 335 and Quot.sound 355. crossingLaw and largeGrid use precisely these three standard axioms. The arithmetic frontier and firstLayers use none. boundaryCheck uses the same three standard axioms. Next test whether fixed schedules also admit an exact threshold by reserving one singleton per local path before applying the set-pair bound. Round 11 of the public Exchange verified.
