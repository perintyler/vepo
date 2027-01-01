# Adaptive acquisition is a vertex-cover problem for partial targets

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

AdaptiveCover.Legal permits one deterministic tree shared across every target. An attempt returns the correct reply or a visibly missing reply spending one of e erasures. At a leaf the output must be acceptable for the actual private label. The output can depend on the erasure pattern. deterministic proves that some fixed choice of acceptable output per label is achievable without losses at the truncated budget k−e exactly when the original relational task is achievable in k attempts. Burn the first erasures for necessity. Repeat interrupted questions for sufficiency.

For the Round 2 depth-three family under arbitrary separated Target.observe queries, relational says every label needs a possible answer and some default must be acceptable outside at most 2·max(0,k−e) labels. This requires a default even on an empty input domain. For a family of functions with individual domains the leaf is an answer vector over targets, constrained on each active coordinate. A common vector exists precisely when no two surviving labels disagree at any common coordinate. Thus optimum gives feasibility iff the conflict graph has a vertex cover of size at most 2·max(0,k−e). No edges means zero cost. Otherwise the cost is half the minimum cover size rounded up plus e. arbitrary realizes all symmetric irreflexive graphs. This characterization counts attempts and allows classical choice.

The Sol challenge identified a sharper limit for general relations. In other, each of labels 1, 2, 3 accepts either of the other two numbers. Any pair has a common answer. No answer works for all three. pairwise and obstruction verify that e+1 attempts are necessary and sufficient. A fresh Sol checked the common-tree quantifier and the promise distinction. Costs unknown.

Compare [On zero-error source coding with decoder side information](https://scl.ece.ucsb.edu/sites/default/files/publications/d03_3_0.pdf#page=2) on confusability graphs and [function-correcting codes](https://arxiv.org/pdf/2102.03094) on output-sensitive distance. Here a symbol is constrained to arise from an actual query on a particular depth-three graph family, and the cost counts query attempts. No complexity or novelty claim.

adaptivecover_control.py solved 3,300 adaptive games using recursion on surviving labels and the remaining erasure budget. It covered all simple graphs through five vertices and e=0,1,2 and checked the three-label obstruction. Independent graph observation code supplies replies to the canonical queries. Native Vepo controls check disposable parent data, lexical order and absence. The loss process and activation model remain separate.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3343 from 2483b695a424a6dac6ffbe37912972b2d696652760332baea348a3b503d9b83c to e16342ebcac5afc9f430f307e71a4beaa6457b01b5ddb0b841e5f715c91eff0a. Sync and all 690 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 579 modules and 2,768 theorems. Overlapping dependencies propext 2,623, Classical.choice 2,405 and Quot.sound 2,497, with 143 axiom-free. Conflicts, matching and adaptivecover share a guarded revision and clean replay. Controls used shared fresh objects with adaptivecover_control.run first then conflicts_control.run with build=False. Separate replay commands below.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-adaptivecover/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/adaptivecover_control.py
    CHECK_CHANGED_FILES="$(vepo ls e16342ebcac5afc9f430f307e71a4beaa6457b01b5ddb0b841e5f715c91eff0a research/lean)" vepo check

Next allow relational targets for fixed lists.
