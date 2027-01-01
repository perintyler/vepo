# What has to be learned to compute a target?

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

For the depth-three QueryDAG family every private index i=1..m has a possible alternative i to baseline 0. At most one alternative is present. The target F is any fixed function of that index, taking values in any Lean type in Type. Let r be the number of private indices for which F(i) differs from F(0). Target.optimum and Target.withoutAdvice establish an exact ceiling(r/2) bound for worst-case deterministic adaptive requests. This includes m=0 and constant targets. Collisions between outputs are allowed. The same budget is optimal with the common seed book and the full extension optimum-score relation freely available or without that advice. For m=0 the scan is empty and no book property is needed. Target.identity specializes to recovery of the hidden index.

Each request may use its own legal finite extension followed by a visible or fresh word. The ordered maxima and two separate full and maximal minimum-sum winner IDs are returned. Illegal requests have a fixed empty reply. Short words and infeasible comparisons are handled independently as in Round 2. No scores appear in the response. The optional total relation includes absence. Target.Allowed replaces the cut of DoubleQuery.Allowed with exactly the baseline separation condition. Target.change transports this to every variant using reachability and unchanged source support. No fresh-ID ordering assumption survives. Ties are resolved by rank as always. Fresh-to-fresh parents respect a strict topological order, which need not be lexical.

## Proof and limitations

Pool.liftLoss handles the low-ID cases through preservation of fresh path sums on common extensions. A changed scored winner still requires that the affected sink previously won. Target.simulate splits each observation into two such comparisons since ordered maxima are common. The trace on baseline must distinguish each alternative with a different target value. Target.lowerBound uses the resulting coverage argument. Conversely, sort each chosen pair by rank and use DoubleQuery.answers to test both independently. An odd singleton uses the pair (i,i), legal for the list of parents in this model. Repeating a parent adds no new destinations. The scan returns F of the detected index, defaulting to F(0). Active-set selection may use classical equality of arbitrary outputs. This is a decision-tree theorem with no efficiency or effectiveness assumption on local work.

Compare the centered disagreement pattern in [Hanneke and Yang on active learning](https://web.ics.purdue.edu/~hanneke/docs/2014/hanneke14a.pdf) and [Valiant on parallel comparisons](https://www.cs.cmu.edu/~guyb/paralg/papers/Valiant75.pdf). The special fact here is a restriction on every possible extension response on the baseline, coupled with a legal request realizing every needed pair. A fresh Sol independently identified the baseline count and flagged singleton tests and common eligibility of tied fresh labels. A second Sol confirmed full separation, arity, collisions and equal-parent use. Costs unknown.

target_control.py optimizes finite decision trees over the paired tests for every three-valued target through m=5. All 1,092 target functions match. The optimizer enumerates a restricted menu, while the proof handles arbitrary legal extensions. Forty additional tie comparisons use a common fresh root with branch lengths two, three and three. Against total eight a root at 3*N masks the change while one at 4*N lets the old winner show it. A disposable native chain checks ordering and duplicate treatment separately. Graphs and extensions are synthetic. No native implementation or payload theorem follows.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3317 from b6e69a121540c6a1bd4272dcfb61dcab4b1d2eb0f5382fd2a5d1b7ecbe5b5e41 to 818cb88fb500938e06abfbf0b8fdee2d1a4a38d6afe8501ad187ad3da94291d8. Sync and all 600 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 503 modules, 2,526 theorems. Dependencies overlap, propext 2,389, Classical.choice 2,176, Quot.sound 2,269, 135 axiom-free. One guarded revision, shared clean replay and shared test logs for double and functions. The two Python controls ran with the same fresh temporary Lean objects, target_control.run first and double_control.run with build=False. Commands below permit separate clean reproduction.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-functions/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/target_control.py
    CHECK_CHANGED_FILES="$(vepo ls 818cb88fb500938e06abfbf0b8fdee2d1a4a38d6afe8501ad187ad3da94291d8 research/lean)" vepo check

Next derive the price of the complete key for shared decisions and failures.
