# Reducing partial-target acquisition to covers and matchings

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Conflicts.Matching.optimum replaces the previous recursive certificate with a numeric formula minimized over vertex covers. The graph joins private labels distinguished by some target on their common domain. For a cover of size n, let h count its vertices having a neighbor outside it. Let p be the largest number of disjoint nonedges among the remaining unforced vertices. Pay

    max(ceiling((n+h)/2), ceiling((2n−p)/3), 2 if h>0 else 0).

This is the exact certificate price per cover by Matching.formula. The minimum gives the graph cost for one fixed list of Round 2 Target.observe requests with one visibly erased full reply, target-specific decoding and a guaranteed private change. It applies to arbitrary target index and value types in Type. Existence of a maximum uses finiteness of private labels only. The theorem supplies no executable optimizer for arbitrary predicates.

Matching.extract counts the pairs actually peeled, which is at most p. Each pair reduces the remaining size by two and leaves h unchanged. In the other direction schedule stops once the remaining cost can be met without further peeling. It chooses up to the remaining budget many light labels among the unforced ones. In particular, n=3, h=1, p=1 gives two requests. Using that pair first would cost three. Matching.exception checks the arithmetic. The maximum supplies a bound on how many pairs are available.

Compare [On zero-error source coding with decoder side information](https://scl.ece.ucsb.edu/sites/default/files/publications/d03_3_0.pdf#page=2) on confusability graphs and [function-correcting codes](https://arxiv.org/pdf/2102.03094) on output-sensitive distance. Here a symbol is constrained to arise from an actual query on a particular depth-three graph family, and the cost counts query attempts. No complexity or novelty claim.

Sol independently derived the count inequalities and a minimum sufficient number of pairs. A separate Sol confirmed the distinction between a fixed cover and the global minimum. Costs unknown. conflicts_control.py tested all 1,100 simple labeled graphs through five vertices against 4,202 multisets of canonical graph requests. It computed the response distances using a separate graph evaluator and compared the optimum to both the recursive price and the matching formula for each graph. The native disposable graph checks parent relations, lexical order and returned absence. Target promises, synthetic graph variations and erasures are model assumptions. In 408 cover instances exhausting a maximum matching before scheduling would be strictly worse. For 1,084 nonempty graphs the minimum strictly improves on identifying every label.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3343 from 2483b695a424a6dac6ffbe37912972b2d696652760332baea348a3b503d9b83c to e16342ebcac5afc9f430f307e71a4beaa6457b01b5ddb0b841e5f715c91eff0a. Sync and all 690 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 579 modules and 2,768 theorems. Overlapping dependencies propext 2,623, Classical.choice 2,405 and Quot.sound 2,497, with 143 axiom-free. Conflicts, matching and adaptivecover share a guarded revision and clean replay. Controls used shared fresh objects with adaptivecover_control.run first then conflicts_control.run with build=False. Separate replay commands below.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-matching/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/conflicts_control.py
    CHECK_CHANGED_FILES="$(vepo ls e16342ebcac5afc9f430f307e71a4beaa6457b01b5ddb0b841e5f715c91eff0a research/lean)" vepo check

Next compare the shared adaptive tree.
