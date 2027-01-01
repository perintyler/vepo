# Sharp cutoff at distance two with comparable inputs

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Decision

For d ≥ 2 visible IDs the exact uniform test arity is

    max(2d, d + floor(d²/4)).

Allowing comparable inputs increases the incomparable threshold only at d=2 and d=3, where four and six operands are needed. This is a worst-case bound across histories. The length includes repetitions. The sharp examples agree even under every common legal separated extension on all shorter requests. A score and rank check on old requests alone through the bound suffices.

## Lean map

Envelope.Shallow.Two has zero diagonals and no other zero cost, shortest finite visible-source costs at most two, antisymmetric visible reach, and propagation of reach through any visible intermediate to any target. There is no numeric triangle inequality. No bound on the length of individual nonshortest paths is implied. The upper theorem sufficient for Pure uses a covering list and these hypotheses alone. ShallowLaw.complete and history add an interface-only row domain and a common finite rank bound to characterize Substitutable by ExactTo and SameTo respectively. Same compares ordered maxima and the raw and reduced ranked winner IDs including absence. The fresh DAG need not have bounded depth two.

PivotRows.visible uses one copy of the source and three of its reachable visible target. A different choice pays at least three. Thus four-operand agreement already gives identical visible reach and shortest costs. Without a participating common target, all feasible costs on a mixed support are one or two. Apply the preceding quadratic packing result. A single repeated source picks itself.

If there is a participating common input x, antisymmetry makes it unique. In both histories the common targets are precisely those reachable from x. Fix any feasible candidate i on the left. If i=x use visible agreement. If x on the right is no costlier pointwise, it is strictly cheaper at x. Otherwise some y costs one to i but two to x. PivotFocus.focus uses x once, each other one-cost input twice and y one extra time. The length is at most 2d. Only x can pay zero, and that candidate loses by the three copies of y. Any other right rival doing at least as well cannot lose at a cheap input. At x its possible advantage is only one, while a loss elsewhere costs at least two copies. A loss at x when x is cheap cannot be offset anywhere. Each discarded source already costs two to i. PivotLaw.ordinary and anchored therefore carry the comparison back to the original word, including tie priority. Transfer in both directions proves the result.

## Lower graphs

ShallowTable.tiny uses visible labels 0,1 and optionally 2. Sink 6 can be isolated. Target 0 costs (0,2,1). Target 3 costs (1,1,2) for three inputs and (1,2) for two. Target 5 costs one except that 0 cannot reach it. Target 6 costs (2,1,1) when present. Vertex 4 supplies the private route from 1 to 0. ShallowGraph.ascending and shortest realize these exact minima by finite unit-edge DAGs. ShallowPrices.need uses target 5 to require at least one 0, target 0 to require strictly more than twice as many ones as zeros, and, for d=3, target 3 to require strictly more twos than zeros. Counts (1,3) or (1,3,2) attain the bounds. ShallowSharp.tinyLaw proves deletion indistinguishability exactly below each cutoff. sharp uses the preceding incomparable family for d ≥ 4.

A fresh Sol first raised the possibility of a seven-operand witness at d=3. It independently recovered the reach-propagation argument and supplied the main three-source pattern, changing the special route from one source only. The formal graphs add mask 5 for whole-column deletion. A second fresh Sol checked scope in four read-only commands and confirmed that the cap is on minima. Inference costs unknown.

The general LP method of [Jonsson and Bäckström](https://cdn.aaai.org/AAAI/1996/AAAI96-183.pdf) and the preceding guarded experiment yield decision procedures. This result addresses the separate question of explicit operand count and exploits the unique participating common input. No priority claim.

## Controls and caveats

shallow_control.py independently traverses the DAGs. Across 3,595 vectors it tests both thresholds, ten nonempty extension patterns and a deliberately invalid table. With visible costs (0,2,1) to 0, compare removing the last target of costs (1,1,2). Target 3 costs (2,1,1), target 4 costs one on 0,1 only, and target 5 costs one on 1,2 only. The first raw difference has counts (2,4,1) and total seven. Source 2 reaches 0 and 0 reaches 4, but 2 cannot reach 4. This finite counterexample shows why reach propagation matters even with antisymmetric visible reach.

shallow_fixture.py builds two disposable Vepo histories. It tries a bounded number of IDs to obtain the requisite rank inequalities, verifies the actual parent edges, extracts the seven-role profiles, and aligns IDs by role. The native histories have extra ancestry. Literal ID ranks can differ beyond the comparisons required by the proof. The initial drafts observed a change in conflict behavior and the subsequent fixture fixes all visible marker values at (9,1,0) and checks the five-operand control. All 360 ordered words of lengths two through five agreed by BFS on the complete stored graph. Both five-operand CLI tests with counts (1,3,1) had one conflict. At (1,3,2) the reduced winner remained 5 at cost two. With the special absent the raw winner was 0 at eight, and composition returned marker 1 cleanly. With the special present the raw winner was 6 at seven, and composition had one conflict and returned marker 0. The hidden nodes, their content and prior operations differ. This association does not isolate the cause of the conflict. It verifies neither arbitrary native continuations nor Rust conformance. A replay can fail explicitly if the bounded rank search is exhausted.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3253 from 4cf24e99951fe0eabd9e296bb134a89247c700b676c8714469c9e21665ca84da to 0bd206109775fd875a3e818ca832be2491e8c136dbf819cd7cb4d2a2101d7d6e. Sync and all 428 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-comparable/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/shallow_control.py
    python3.13 -B research/lean/shallow_fixture.py
    CHECK_CHANGED_FILES="$(vepo ls 0bd206109775fd875a3e818ca832be2491e8c136dbf819cd7cb4d2a2101d7d6e research/lean)" vepo check

Next test how general integer constraints embed at distance three.
Pinned Lean 4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36), Std. Clean audit checked 1,812 theorems in 354 modules. 108 axiom free, others within propext, Classical.choice and Quot.sound.
