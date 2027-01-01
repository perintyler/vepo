# Decide graph connectivity by planning table edits

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Planner.arcs interprets a parent list as a directed unit relation. Both endpoint graphs and all visible IDs must lie below the numerical cut B in the sense of Box. Planner.table searches walk lengths below B. tableLaw proves exactness by the simple shortest path bound, also with loops and cycles. compress relates the full walk row to its nearest-distance table. Visible reachability and repeated-word scores are preserved. sameLaw uses full to recover the Round 2 separated future observer. markLaw identifies graph Marks with the table planner's active cells and their values.

Planner.bridge equates table walk existence to equality of graph marks. Planner.law accepts a correct rational feasibility query. Planner.verified instantiates the certified local solver. Its Boolean check decides single-edge connectivity at cut B², preserving acyclicity if both endpoints are DAGs. The previous marked-triple theorem extends the decision to arbitrary extra IDs. The first Sol stressed visible reach and suggested testing triangle inequalities. Full and unit rows discharge reachability without a separate precheck. Independent Sol type audit confirmed the reduction and its limits. Costs unknown.

Triangle.result computes the two edits (1,2), (0,2) when going from 1→0→2 to 1→0 with only 0,1 visible. Triangle.exampleLaw proves that the first intermediate table is observer-equivalent yet impossible for any graph. Paths from 1 to 0 and 0 to 2 force reachability from 1 to 2. The returned shortest table walk therefore cannot be used directly as a graph mutation sequence.

Compare [reconfiguration](https://arxiv.org/pdf/1404.3801) and [incremental shortest paths](https://www.sciencedirect.com/science/article/pii/S0196677496900462) at abstract level. Our additional constraint is full Round 2 substitution at every transition, including repeated inputs, lexical ties and absence. No novelty, runtime or shortest graph schedule claim.

## Finite evidence

graphtrace_control.py invokes the Lean definitions on every pair of two-ID directed relations with both IDs visible, plus the empty case, a duplicate-visible case, the triangle, spare swap and earlier 18-ID DAG obstruction. It compares every computed distance to a separate traversal, checks finite winning triples and answers on lengths two through six up to permutation and checks every generated transition by set difference, all bounds, endpoints and conditional acyclicity. Among 261 pairs, 68 succeeded and 638 states were checked. The obstruction retains the same answers while changing the marked triples. The disposable Vepo fixture checks parents, lexical rank and maximal absence. Arbitrary inputs, helper construction and graph mutations belong to the model. No unrestricted Rust correspondence.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3360 from 640b7697608d81bc90a2b20df71e503bb320196820241cfcca61885dff00f9a7 to cb8c5486bed70ea91c3a80579e4cb34ca08f9e2b9ded479bd1ebbf0338530f66. Sync and all 740 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 623 modules and 2,933 theorems. Dependencies overlap, propext 2,771, Classical.choice 2,549, Quot.sound 2,644, axiom-free 160. Graphplan and graphtrace share a guarded revision and clean replay.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-graphplan/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/graphtrace_control.py
    CHECK_CHANGED_FILES="$(vepo ls cb8c5486bed70ea91c3a80579e4cb34ca08f9e2b9ded479bd1ebbf0338530f66 research/lean)" vepo check

Next generate a graph witness.
