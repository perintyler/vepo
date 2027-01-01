# Two entry choices suffice and one can fail

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

LiteralTest.Menus.law removes all extension graph quantifiers from the literal history test. Keep the common bound, off-diagonal reach and completed pure winner-and-score test from literal. Replace Raw by agree on all valid lists containing an original input. Old items pay raw costs. Each fresh item offers two visible endpoints with positive integral prefix lengths, then the completed rows. Duplicate choices are allowed. Compare only winning IDs including no answer. The list length and prefix lengths remain unbounded.

From any graph word, thin keeps one route per occurrence supporting the first winner. Duplicating these routes ensures feasibility transfers if menus agree. Thin again retaining both winners' routes, one per history. Restricting competitors preserves each optimum and the tie order. The choices can differ even for repeated occurrences of one vertex. In reverse, realize builds private chains and binary tips above the common bound. It preserves previous paths and realizes all prices for candidates below that bound, uniformly for every bounded row relation. The required original input forces every feasible candidate below the bound.

## Sharpness and checks

Sol suggested a three-row obstruction. We merged an endpoint with the anchor. Visible 0 has costs 3 and 2 to hidden IDs 1 and 2. Visible 3 pays 1 to 0 and either (1,6) or (6,11) to (1,2). Other entries are missing. Sharp.sharp proves agreement on off-diagonal reach, completed pure winners and costs, and winner IDs on all lists made of old and duplicated-arm positions. On an old 0 and a fresh choice of 0 or 3 at unit prefix, both hidden IDs cost 5 in the first table so 1 wins, but 2 alone attains 5 in the second. Separate Sol audits checked the reduction and this separation. The latter suggested the strict variant with prefix 2 for endpoint 0. It gives winners 1 at 5 and 2 at 6 in the direct control.

literal_control.py compares graph traversal with direct prices on 23,298 mixed lists including 1,212 singleton checks. Restriction preserved both optima on 14,967 supported cases among 15,309 attempts. Cases with both answers missing need no witness. The private draft name MenuLaw collided with an older module. The preflight refused before copying. I renamed the new file MenuEquivalence, rebuilt both modules and dependents, and retained the prior source unchanged.

The Round 2 visible interface supplies the IDs, old rows, ordered inputs, lexical ties, missing paths and future parent choices. We vary the stopping convention only on abstract rows where a zero diagonal need not exist. All claims here are mathematical. A native self-path already gives the stop for free. See historytest for earlier disposable graph checks. No native implementation of the counterexample tables is asserted. [Erik Paul, Theorems 1–2](https://www.informatik.uni-leipzig.de/~epaul/MaxPlusTree_full.pdf) uses dominance in both directions for weighted automata. Here route restriction and legal realization must respect visible endpoints and fresh winners, and we compare ranked IDs including absence. Costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3463 from b38ce212a9fde81fe6544e80c88c7384708db7da422829fefad9b541ca22925e to 907c65f9919705c5dc710173e59db5b987d98f507dfffd7ec4a1db9e10f057fc. Sync and all 1001 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 857 modules, 3,761 theorems. Dependencies overlap, propext 3,551, Classical.choice 3,248, Quot.sound 3,385, 206 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-litmenus/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/literal_control.py
    CHECK_CHANGED_FILES="$(vepo ls 907c65f9919705c5dc710173e59db5b987d98f507dfffd7ec4a1db9e10f057fc research/lean)" vepo check

Next resolve unbounded prefix costs with finite symbols.
