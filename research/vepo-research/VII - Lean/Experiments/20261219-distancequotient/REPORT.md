# Quotient graph reachability by complete distances

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

For a fixed box, sources and DAG flag, Fixed.Jump.equivalent identifies Link on tables with Toggles between any specified eligible endpoint realizations. Jump.byRows also equates Link with single-outgoing-row rewrites. Link closes common realization and single insertion under composition and reversal. Each insertion must preserve Edits.Same, the full separated-extension observer with ordered results, lexical winner, price, repetitions and absence. Jump.observer transfers this test between tables and graph walks. Jump.insertLaw decides a single existential insertion via prescribed-patch feasibility. A graph move projects in one direction or its reverse. At joins, Jump.within uses the shortest same-table schedule to connect any two representatives needed by successive moves. This proves connectivity. A global executable search still needs a finite enumeration of representatives.

Sol independently proved connectivity by changing topological orders. Sol also supplied the failure of one-step lifting. With visible 0, edges 0→1 and 0→2, the latter can be dropped to make 2 unreachable. Adding 1→2 preserves the old table, but then two deletions are needed to make 2 unreachable. The table adjacency remains. Separate type review confirmed both endpoint hypotheses, conditional acyclicity and the distinction between single-insertion testing and full reachability.

Compare the candidate-edge filtering in [Mathieu and Zhou](https://arxiv.org/pdf/2112.04549#page=3) and directed terminal realization in [Chen and Tan](https://arxiv.org/pdf/2410.19246). Here the graphs have unit directed edges on an exactly fixed ID universe with complete rows from selected sources, including unreachable targets. We require realization and reconfiguration under these constraints. No novelty or performance claim. Costs unknown. Compare also [reconfiguration](https://arxiv.org/pdf/1404.3801). The extra constraint here is that rows at both ends must arise from the same underlying graph with a specified change.

## Finite checks

Shared jointgraph_control.py enumerates all 512 directed relations on three IDs, computes distances by independent BFS and compares 729 single-patch requests for one source. Of these 48 are feasible and 20 admit a DAG. All accepted DAG witnesses are checked directly. Five further controls include an empty box, both counterexamples, repeated patch entries and a patch outside the box. For one and two listed sources, it compares the Lean insertion relation with individual moves that pass probes through length seven. It finds 16 and 41 table pairs unrestricted, 14 and 15 in DAG mode. The direct graph components match the table components on 4632 loop-free endpoint comparisons, including the failure of one-step lifting. A disposable native fixture checks parent relationships, lexical rank and maximal absence. Graph changes and small observer enumerations are synthetic. No Rust certification.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3384 from 18454d83137588287c9fcd2da6d3f3df8dcf3846eca51229bf00d373e72a4991 to aa4d4022f875b7446f308363f13782ed7d1619af233b2a01077b54351efe0e79. Sync and all 800 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 677 modules, 3,118 theorems. Dependencies overlap, propext 2948, Classical.choice 2716, Quot.sound 2818, 168 axiom-free. Fixedjump, jumpdag and distancequotient share one guarded revision and clean replay.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-distancequotient/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/jointgraph_control.py
    CHECK_CHANGED_FILES="$(vepo ls aa4d4022f875b7446f308363f13782ed7d1619af233b2a01077b54351efe0e79 research/lean)" vepo check

Next search the quotient.
