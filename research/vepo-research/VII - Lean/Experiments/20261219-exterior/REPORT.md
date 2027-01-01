# A matching leading exponent for history arity

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Scope of the checked result

Write d for the length of an exact enumeration of the visible IDs. Repeating IDs is allowed and may inflate the estimate. Let K≥2 bound both histories' shortest costs from those IDs to all reachable old targets. Assume the shared finite ID bound in Envelope.Bound. Then Substitutable holds iff all SameTo tests through this many operands agree

    max(2, d floor(sqrt((d K²)^d))).

HistoryDiameter.lean, Envelope.Diameter.history, counts operands with repetition. SameTo quantifies over legal separated future extensions without any depth bound. It compares ordered maxima and raw and reduced winners. Limited bounds shortest old costs, allowing missing entries, with no diagonal or transitivity assumption. Diameter.pure gives the cost-and-winner version on the old interface with Valid shortest-cost tables and Listed coverage. These specialize the Round 2 Foundations observations and Algebra's lexical minimum on repeated operands as in History, Envelope, Duel and Length. No claim about unmodeled continuation APIs, storage equality or certification of Rust. Deciding the bounded universal quantifier by enumerating every extension would still be an infinite task. Duel.history factors it into visible reach and old Pure.

For fixed K≥3 and d=2n, n a nontrivial power of two, milestone 47 forces at least (d/2)^(d/2) while the present bound is at most d K^d d^(d/2). Taking logarithms gives ½d log₂ d + O(d) for worst-case arity on this subsequence. This last comparison is elementary interpretation of checked finite bounds. It leaves an exponential factor and makes no claim of an exact worst case at each dimension. At d=8 and K=3 the two numbers from the respective formulas are 341 and 214,990,848. The upper bound is useful for bit lengths even where it is a poor enumeration strategy.

## Proof map

* ExteriorDefs through ExteriorEnergy construct integer exterior multiplication and contraction by recursively splitting coordinates on a bit. Adjointness and the mixed anticommutator give the sum of squared norms of wedge and contraction as the product of the input squared norms. Iteration bounds the top component squared by the product of squared row norms (hadamard).
* ExteriorDegree kills products above dimension and derives cramer for a vector perpendicular to the shared rows. ExteriorCofactor and ExteriorBasis represent the first-row determinant functional by its unit evaluations, check normalization, alternation and the normal direction. ExteriorBound.cofactorBound projects away the column occupied by the unit row. This improves the squared base from (d+1)K² to dK².
* RationalPivot, ActiveRows and SmallRay keep a positive scale coordinate and a nonsingular completion of the tight rows by free rows. Delete a free row, choose a cofactor direction decreasing some nonnegativity constraint and use the minimum slack/decrease ratio, by integer cross products. A zero step can add a tight row. The number of free rows decreases. At the end the oriented cofactor vector is feasible by proportionality.
* CountColumns and CountDeterminant lift each ordinary inequality a·x ≥ b to the row (−b,a), keep all coordinate nonnegativities and then drop the positive integer scale. This requires b≥0. Exterior.Packing.solve bounds each replacement count by floor(sqrt((d K²)^d)) when K≥1 bounds coefficients and demands. The sum follows. The theorem is existential and leaves the earlier elimination routine's output size open. Packing.formula chooses one true disjunct per clause first. HistoryDiameter.compress applies it to liveness, then a strict tagged winner in either direction suffices to expose any failure of Pure. The outer floor of two retains reach tests.
 
The determinant estimate is classical [Hadamard, 1893](https://maths.nuigalway.ie/~padraig/Docs/HadamardTranslation.pdf). Compare the small-integer-solution theorem and determinant generators of [von zur Gathen and Sieveking, 1978](https://ii.uni.wroc.pl/~aje/WordEq2015/papers/VonZurGathen.pdf). Here nonnegative demands permit rescaling one generator directly. The contribution is a self-contained Lean Std derivation and transfer to bounded history observations with a matching leading obstruction. No priority claim.

## Criticism and controls

Sol independently identified the ratio argument and column projection. A fresh Sol type audit (four read-only commands) confirmed the finite hypotheses, the arity scope and the absence of a solver-output guarantee. Costs unknown. With demand five and coefficient one on one count, ignoring demand size gives the false bound one. With signed demands, 2x≥1 and −2x≥−1 have the rational solution ½ and no integer solution. Empty dimension, identity and repeated rows are explicit checks.

exterior_control.py compares all 19,683 signed ternary 3 by 3 matrices against the elementary six-term determinant and the squared norm product. 7,875 were singular and 192 attained equality with nonzero determinant. A first reader assumed Lean lists never wrap. The corrected control emits one large cutoff per line. All d=0 through 16 checks passed. The script also reruns the disposable M47 native parent fixture, using its four by seven projected sink costs to check K=3. The ancestor above those sinks is outside this projection. Native BFS and CLI composition remain empirical checks. The two CLI marker reads agree despite the boundary raw switch.

## Replay

Lean 4.37.1 Std pinned by the wrapper. The clean run checked 378 modules, 1,972 theorem declarations. Standard dependencies only, propext 1,850, Classical.choice 1,671, Quot.sound 1,749, axiom-free 120. See clean.log for individual statements.

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3261 from a4ee55ba865b2055703a93e784dc16b66e7816b4172735e353cc0423426f6aed to 91a496dbab3d2b072ff62a7ac3f11ae019e350e9aae03a7d6f0e2d05d1bc7503. Sync and all 455 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-exterior/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/exterior_control.py
    CHECK_CHANGED_FILES="$(vepo ls 91a496dbab3d2b072ff62a7ac3f11ae019e350e9aae03a7d6f0e2d05d1bc7503 research/lean)" vepo check

Next test whether these bit bounds eliminate support search entirely via a single rational feasibility query.
