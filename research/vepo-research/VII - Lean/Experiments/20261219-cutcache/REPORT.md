# Avoid repeated evaluation of representative changes

19 December 2026. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. Round 16 Computation SHA-256 4f3198a708ea654140cfadc7f2929ef50a991451c60f6c7114faa1987db65b6c.

## Machine checked

CutModel.Cached.build stores the old representative, new representative and phase difference on each successful component merge of the signed equations from cutbalance. A lookup traverses the stored bindings once to compute ID and phase together. BuildLaw preserves failure or the entire state of resolve. PrepareLaw and same give exact equality of the returned mask and network, and exact equality of optimizer outputs including ties and failure for any input and pin list. Optimal transfers the objective theorem.

Separation measures two explicit evaluators. Literal expands the original nested ID expression with no reuse. It evaluates both comparison operands and one selected branch. Measured traverses an already built book, charging one initial label and one unit per binding. For n disjoint equations at any queried coordinate the IDs agree. Counts are 3^n initial-ID lookups versus n+1 visited positions. UnitBound limits the latter by n+1 on every successful build. The costs exclude book construction and solving a cut. Actual compiler sharing and native performance are unknown. Compare expression sharing in [Peyton Jones and Lester](https://www.microsoft.com/en-us/research/publication/a-modular-fully-lazy-lambda-lifter-in-haskell/). Here changes are explicit data with an equality proof.

## Checks and limits

cached_selector_control.py replays the selector experiment that previously stopped without results. The revised resolver passes including the two-selector optimization. Old and new assignments match directly on all relevant coordinates at zero and one selector. The explicit disjoint lookup counts match through nine equations. This isolates a plausible source of repeated work without proving a cause for the interrupted run. No laptop benchmark. Sol flagged separate phase and ID traversals even with cached endpoints. A second Sol checked exactly what the costed evaluators and equivalence theorems say. Costs unknown. Synthetic two-site objective, no native correspondence claim.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3424 from f9c782c558cbce2f9772da98e403091cf7f5bc92b79a23326cc8bcd95b52b72f to b3274b05313e873e87a05bd6693ee2de43a93ac483e6396a419ee17ae0874f67. Sync and all 912 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. Two guarded additions. Op 3422 from ed9d192d5ec2a9d4548fc92ebb4e3789b88cf88f533e44ebe19b9280f4b5a7b7 to f9c782c558cbce2f9772da98e403091cf7f5bc92b79a23326cc8bcd95b52b72f added all nine Lean modules and the alignment control. All 911 paths verified and configured formatting passed. The first direct alignment replay started at that revision and finished after the follow-up, which only added the omitted solver control. The full combined replay is at the final ID. No other saved files changed. 779 modules, 3,507 theorems. Dependencies overlap, propext 3,307, Classical.choice 3,032, Quot.sound 3,157, 196 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-cutcache/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/cached_selector_control.py
    CHECK_CHANGED_FILES="$(vepo ls b3274b05313e873e87a05bd6693ee2de43a93ac483e6396a419ee17ae0874f67 research/lean)" vepo check

Next represent arbitrary integer two-site prices through record edits.
