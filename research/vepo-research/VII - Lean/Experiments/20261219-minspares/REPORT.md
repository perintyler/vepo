# Compute the minimum number of spare IDs

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Fixed.Jump.exact characterizes minimum returning some m as reachability with bound B+m and minimality over every extra budget. The endpoint parent maps must have their visible IDs and every edge below B. The selected mode applies to both endpoints, so DAG mode requires DAG inputs. Budget is observer-preserving single-edge reachability and budgetRows gives the same criterion for whole outgoing rewrites. The observer is the full ordered Round 2 separated-future observer. No relabeling is used. This optimum counts additional permitted labels above B, leaving dynamic allocation, peak memory and move count open.

Precheck equality of marked triples by Planner.check, then scan through B²−B extras. The earlier quadratic construction proves the cap sufficient whenever any solution exists. Jump.failure equates none with infeasibility at all extra budgets. Jump.unbounded equates this failure with absence of even an unrestricted Chain of pure outgoing rewrites. Jump.swap proves the exact answer one for either mode by the seven-step certificate and the four-ID impossibility, avoiding a large execution. The Sol challenge and joint type review with fixedsearch confirmed the scope and the allocation distinction.

Compare the candidate-edge filtering in [Mathieu and Zhou](https://arxiv.org/pdf/2112.04549#page=3) and directed terminal realization in [Chen and Tan](https://arxiv.org/pdf/2410.19246). Here the graphs have unit directed edges on an exactly fixed ID universe with complete rows from selected sources, including unreachable targets. We require realization and reconfiguration under these constraints. No novelty or performance claim. Costs unknown. Compared with [reconfiguration](https://arxiv.org/pdf/1404.3801), we optimize the permitted labeled graph universe with fixed observer at every step.

## Finite checks

boxsolve_control.py checks the Lean solver against independent graph search on 512 labeled relations including loops with three IDs. For all realized table pairs from one and two sources and both modes, there are 1322 comparisons. Probe agreement is sampled through length seven up to permutation. Additional controls test the empty box, duplicated input and edge, a visible mismatch, the 18-ID moving marked obstruction, an invalid diagonal and the four-ID swap at zero extra budget in both modes. Parent relationships, rank and maximal absence use a disposable Vepo fixture. Synthetic tests and proofs do not certify Rust.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3388 from aa4d4022f875b7446f308363f13782ed7d1619af233b2a01077b54351efe0e79 to b4f94756399cef97b784eb60a40009ae4a024dffa3ce89533665fd6368716cde. Sync and all 808 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 684 modules, 3,142 theorems. Dependencies overlap, propext 2971, Classical.choice 2736, Quot.sound 2841, 169 axiom-free. Fixedsearch and minspares share one guarded revision and clean replay.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-minspares/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/boxsolve_control.py
    CHECK_CHANGED_FILES="$(vepo ls b4f94756399cef97b784eb60a40009ae4a024dffa3ce89533665fd6368716cde research/lean)" vepo check

Next reduce the quadratic bound.
