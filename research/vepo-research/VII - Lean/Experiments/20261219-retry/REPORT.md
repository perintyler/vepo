# What a visible erasure costs an adaptive observer

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Retry.Robust charges one attempt for a question. The two branches are the exact deterministic answer and, with positive remaining erasure budget, an explicit missing response that spends one unit of that budget. A stop is free. Retry.exact says that a uniform deterministic strategy for any promise on 0 through m and budget k exists iff a noiseless strategy exists for the truncated budget k−e. The first e replies can all be lost, or the strategy may already have stopped. Following this path gives the lower reduction. Repeating each interrupted request constructs the converse with bounded fuel. No probabilistic independence or distribution is required.

In the Round 2 depth-three family, Target.observe gives the ordered maximal word and full and maximal lexical winners, including their absences, for arbitrary separated extensions. Retry.optimal instantiates the promise formula. With N legal states and L in the largest legal output class (the class of zero if zero is legal), let n be ceiling((N−L)/2). The answer is n+e for positive n, zero otherwise. Even two distinct possible answers with one noiseless request need e+1 attempts. An empty or constant assignment refutes unconditional addition. Erasing a transient reply is a new hypothesis. Permanent errors that belong to the target remain distinct. No undetectable lies, state changes, or guarantee that actual retries are transparent.

[Hamming's distance framework](https://zoo.cs.yale.edu/classes/cs323/doc/Hamming.pdf) provides the static comparison. Compare also the [adaptive search literature](https://www.sciencedirect.com/science/article/pii/S037837580500296X) at abstract level. The reduction uses known erased coordinates and the earlier exact graph simulation. A fresh Sol identified the matching first-loss and retry arguments. A second Sol confirmed the adaptive and fixed statements and the cost separation. Costs unknown.

retry_control.py optimizes the small games by successor state sets. All 5,456 binary promise tasks through m=4 and e=0 through 3 matched. The disposable native marker graph checks parent distances, ranked IDs and absence. Simulated losses and the single-switch oracle are mathematical controls only.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3328 from 49b1f0992cab246aa67296f0fff3e8ad27bff30030d0cf69c037a2860972bc27 to fe5703e50e3ad538752847b3bef61d661d28b32ea3dd006dee00dc15e8c36974. Sync and all 638 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 534 modules, 2,627 theorems. Dependencies overlap, propext 2,486, Classical.choice 2,271, Quot.sound 2,364, 139 axiom-free. Retry, static and guaranteed share one guarded revision and clean replay. Controls used shared fresh temporary Lean objects with guaranteed_control.run first followed by loss_control.run and retry_control.run with build=False. Separate replay commands below.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-retry/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/retry_control.py
    CHECK_CHANGED_FILES="$(vepo ls fe5703e50e3ad538752847b3bef61d661d28b32ea3dd006dee00dc15e8c36974 research/lean)" vepo check

Next analyze fixed lists.
