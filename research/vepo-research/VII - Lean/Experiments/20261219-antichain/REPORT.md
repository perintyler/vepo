# How much does maximal reduction cost?

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1. Verified round-002 manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Uses the two private unit arms of the preceding depth experiment, lengths d>0 and d+1, visible leaves of ranks 0 and 1, common old root ranked 2.

## Sharp threshold

Compare just the winning ID after stable maximal reduction. With m≥2 survivors the least number of new vertices needed to expose the extra edge of depth is

    m + floor(md/(m−1)) + 1.

This counts every fresh vertex in the graph, including inputs, unused names and disconnected components. The extension is shared and must avoid both histories. Fewer than two survivors cannot witness a change. The lower bound permits arbitrary degree. The witness needs at most two parents per fresh vertex and works by strict scores. At d=1 the two-input comparison needs five new vertices. In the previous full observer, repeated and comparable inputs allowed a three-vertex extension.

## Lean map and proof

Envelope.Arms.Reduced in ReducedSharp.lean compares the two Picks predicates on the reduced lists. Every query uses visible tips or fresh IDs. The old histories enumerate actual unit walks. PrivateArms.compare discards private candidates dominated by their own leaves. ShallowBlind.maximaEq ensures the surviving lists coincide. FreeInputs.freeMax gives distinct, pairwise incomparable survivors and fixedMax gives the converse. Nonroot path feasibility and costs transfer between the compressed rows. Thus if winners change, one is the root and the other a common nonroot target. This also handles the case of missing answers.

FreeInputs.inputs shows that each input must be fresh. A visible input reaching the nonroot target would be that target and comparable to the others. The root therefore costs at least m(d+1) in either history. TraceRoute.traceRoute records the fresh sources of all edges on a path to a nonroot target. Their ranks strictly decrease. Only the first vertex can be a query input, and the target itself is excluded.

RouteTable.charge counts incidences in these lists. A vertex on every list would itself be a cheaper common candidate by at least m. Thus with j=M−m spare names the winning nonroot cost is at most m+(m−1)j. An old target ranks before the root, so the root must beat it strictly in the opposite history. A fresh target instead consumes a spare name and the upper bound decreases by m−1. Either way ChangeCost.necessary forces md < (m−1)j. None of this assumes connectivity to an old tip for every fresh component.

For the converse set r=m−1 and j=floor(md/r)+1. StarInputs.fan gives a chain of j fresh vertices leading to 0, an anchor pointing only to 0, and r distinct ports pointing to the chain's far end and to 1. No port is an ancestor of another input. FanCosts.fanCosts gives the competitive totals m+rj for 0 and m+md or m+m(d+1) for 2. The anchor excludes 1 and the chain. Since md<rj<m(d+1), fanSwitch is strict at both depths. reducedSharp lifts the resulting iff to the unit histories.

## Adversarial checks

A fresh Sol critic proposed a disconnected chain that supposedly beats the threshold. All inputs point to its head and to one of the two tips. The head beats the proposed chain endpoint. The staggered version at d=4,m=2,M=8 also fails because the second chain vertex is common and cheaper. A second independent Sol type audit confirmed the quantifiers, branch degree by inspection, tie argument and exclusion of both shortcuts. Cost unknown. The first critic's proposed d+3 optimum is already impossible for d=1 by reducedSharp at every m.

antichain_control.py checked 13,312 comparisons covering all forward extensions with three fresh vertices in one fixed rank order, d=1, and all input subsets of size at least two. It also checked 400 switches and 400 one-short controls including duplicate and dominated inputs for d=1..25 and m=2..17, plus 800 disconnected controls. The two detached designs always chose their earliest shared vertex.

reduced_fixture.py made two disposable native repositories, independently read parent edges and reconstructed distances for the minimum pair construction. At depth one BFS picked the old root with total four. Composition reported one conflict and preserved marker 0. At depth two BFS picked the first leaf with total five. Composition was clean with marker 2. Both orders agreed. An early assertion expected the first input marker on conflict. Inspecting the stored result corrected that fixture expectation. Native IDs align by role across these runs. The strict totals avoid relying on controlling their lexical order. The observed marker and conflict changes are empirical correspondence only. They do not certify the implementation or the lower bound for other rank conventions.

[Princeton's shortest common ancestor specification](https://www.cs.princeton.edu/courses/archive/fall23/cos226/assignments/wordnet/specification.php) describes the two-input total distance problem on a rooted DAG. The result here concerns the smallest distinguishing extension for a reduced, arbitrary-arity ranked query, allowing disconnected components. No claim of priority.

## Replay

Slot 29 vfr-1219-lean, owner ~/repos/vepo, base d6036f206787580a4b0f6d8548b43e1579589ecf. Clean CLI and MCP 2bb27f6. Guarded op 3209 from 0a5582dca1ab32fc7c7b48896246a3c0e3d27b474bde5004883323ac3ca9852e to b0bb2db9091e013797c4fb0b270d3c8e264555b39e506463cd2775c122ee6f2d. Sync and verification of 279 paths by revision, bytes and mode. Configured cargo fmt passed with host lock advisory. No Rust tests selected. No recurring Vepo failure in usage review.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-antichain/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/antichain_control.py
    python3.13 -B research/lean/reduced_fixture.py
    CHECK_CHANGED_FILES="$(vepo ls b0bb2db9091e013797c4fb0b270d3c8e264555b39e506463cd2775c122ee6f2d research/lean)" vepo check

Next determine the exact cost of limiting the number of vertices with multiple parents and of choosing the arity freely.

Pinned Lean 4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36), Std. Clean audit checked 1,220 theorems in 228 modules. 94 axiom free, others within propext, Classical.choice and Quot.sound.
