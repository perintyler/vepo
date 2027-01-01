# Exact worst-case query count after a shared cache

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

PrivateQuery.optimum. Let m≥2. The family below has m retained labels and the same valid scored seed suite in every instance. Even to return just the complete set of minimizer labels at input zero, the least worst-case number of additional pure scored queries is m on this family. Words may have arbitrary length, repeats and adaptive choice. This matches the one-job-per-retained-label upper bound in the companion decoder for a bank with distinct owners. It does not price cache acquisition, bound native queries or assume arbitrary cached choices carry no information.

The visible inputs are 0 through m. Each label i from 1 through m is available just at 0 and i. The baseline costs are both two. Alternative i raises its cost at zero to three and lowers its cost at i to one. The common cache uses [0,i] at score four for each i. The baseline minimizers at zero include all labels, and alternative i removes exactly i. At m=1 the sole label would remain a minimizer.

A baseline answer can change under alternative i only if it names i. Indeed a different winner still has the same cost. If both columns are eligible all inputs must be zero, where i only grows more expensive. If a comparison was absent its eligibility cannot change. The oracle is represented extensionally by the winning pair predicate, empty for words shorter than two or with no common eligible target. Transcript.stable and count handle arbitrary well-founded deterministic strategy trees. Every alternative must be exposed somewhere along the baseline execution, so there must be at least m queries there. The matching strategy uses [i,i] once per label. Its score is four precisely for labels to include. This is a promise-family decision-tree result with an abstract predicate oracle. The general signed compiler is executable separately.

## Comparison and checks

Compare [Nisan's decision tree work](https://epubs.siam.org/doi/10.1137/0220062) on block sensitivity. The counting principle is classical. Here each possible word query, despite a rich answer space, can distinguish only one neighboring history from baseline, with all cache certificates fixed. Sol supplied the private two-input construction, improving our original near-m target. An independent Sol reviewed the lower and upper types and the length and m=1 caveats. Costs unknown.

querybound_control.py checks all 1,486 words of lengths two and three at m=2 through 7 against direct lexical scoring. Every detectable alternative is indexed by the baseline winner, and each alternative is hit. The decoder uses exactly m new requests and recovers the desired set for every tested instance. In the chain translation the later visible node has two retained labels for its singleton and selects itself. That checks the decoder on a real parent relation only. This family of tables lacks the unit-DAG diagonal constraint and does not yet force an identical scalar answer function.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3299 from 24fd345a514735091656f48e28f0e546cefbfc470192452838e064e966bb4fb7 to ec6036b180005cf893789c17f523c180a528b415f473d4bca9a1ffb08ce01258. Sync and all 547 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. Joint replay of 456 modules and 2,332 theorems. Dependencies overlap, propext 2,198, Classical.choice 1,993, Quot.sound 2,081, 132 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-querybound/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/querybound_control.py
    CHECK_CHANGED_FILES="$(vepo ls ec6036b180005cf893789c17f523c180a528b415f473d4bca9a1ffb08ce01258 research/lean)" vepo check

Shared check.log, controls.log and clean.log are in the sibling 20261219-pricing directory and included by hash. Also run python3.13 -B research/lean/pricing_control.py.

Next test whether an entire free scalar comparison function can remove the linear lower bound.
