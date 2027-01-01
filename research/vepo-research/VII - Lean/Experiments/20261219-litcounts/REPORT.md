# Literal history equivalence is decidable on finite tables

Experiment started 19 December, checked 20 December UTC. 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Envelope.LiteralTest.Rays.Decide.run takes a visible list, a common target list and two tables mapping source and target to optional natural prices. RunLaw proves acceptance exactly for literal equivalence on the two induced histories. Entries outside the stated rectangle are ignored. Duplicates give redundant checks. No diagonal or triangle assumptions. CheckLaw is the external-row theorem with common upper ID bound, exact source list, coverage of both tables, exact shortest prices and reach at visible sources, and a global finite cost bound for present entries.

Use the completed table diagnostic with visible IDs added to the target list. On completed rows visible reach reduces exactly to off-diagonal raw reach. For mixtures use the finite alphabet of litrays with the larger maximum listed price or zero. Counts.Alphabet lifts the previous nonnegative integer elimination procedure to arbitrary finite alphabets with a default element and decidable equality. The index mapping can use the first of repeated identical symbols. Permuting inputs preserves all the constraints.

Seek c winning on one side and losing on the other. Enforce at least two actual items, at least one old input and each auxiliary support condition. A missing entry is detected by a positive count on symbols with that omission. Require c feasible and for each rival either a miss or an adequate cost margin, one unit when the rival is earlier. On the other side c either has a miss or is beaten by a distinct feasible rival. No-answer versus no-answer gives no separation. All comparisons are guarded by feasibility. Signed linear forms have nonnegative demands, so the existing scaling and elimination proof applies.

Extracted certifies count vectors for successful directional searches. The Boolean wrapper does not return a graph. Formula branching, expansion, and restored counts may be large. Sol confirmed both orientations are needed and proposed pruning unreachable competitors. A separate audit verified the guard, duplicate, tie and coverage scope. No efficiency claim.

## Controls

literal_counts_control.py checks all 256 ordered pairs for one visible ID, two targets, and missing or 0,1,2 costs. Independent enumeration uses 0 through 7 old and fresh multiplicities, total at least two. All comparisons agreed, 62 equivalent. The script checks 326 directional count witnesses independently at their actual multiplicities. Empty and absent controls passed. A disposable Vepo fixture verifies a three-vertex chain and assigns lexical ranks. With only the grandchild visible, suppressing the root target keeps the decision, while suppressing the self entry changes it. These are changes to the extracted model only.

The Round 2 visible interface supplies the IDs, old rows, ordered inputs, lexical ties, missing paths and future parent choices. We vary the stopping convention only on abstract rows where a zero diagonal need not exist. All claims here are mathematical. A native self-path already gives the stop for free. See historytest for earlier disposable graph checks. No native implementation of the counterexample tables is asserted. [Erik Paul, Theorems 1–2](https://www.informatik.uni-leipzig.de/~epaul/MaxPlusTree_full.pdf) uses dominance in both directions for weighted automata. Here route restriction and legal realization must respect visible endpoints and fresh winners, and we compare ranked IDs including absence. Costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3467 from 907c65f9919705c5dc710173e59db5b987d98f507dfffd7ec4a1db9e10f057fc to 280a6fce5c46d0cf49a1615dab599406513e87c5fd75954995f46483a2b12905. Sync and all 1024 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 878 modules, 3,848 theorems. Dependencies overlap, propext 3,638, Classical.choice 3,324, Quot.sound 3,462, 206 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-litcounts/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/literal_counts_control.py
    CHECK_CHANGED_FILES="$(vepo ls 280a6fce5c46d0cf49a1615dab599406513e87c5fd75954995f46483a2b12905 research/lean)" vepo check

Next connect fixed probes and linear decoding for Boolean profiles.
