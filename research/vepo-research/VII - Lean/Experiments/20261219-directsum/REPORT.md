# Exact costs for a batch of acquired identities

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee, Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea. Round 3 Possibility d3048497eba2ff815377d533027efd21e480e2b998e4f890cd2bf31f33b17ff7, verified manifest 36735966b29d3b5867576d31bf6f77ac4232aea5caab6d1b1ba7e2c11ef8abd8.

## Machine checked

Fix a list of externally acquired successes and errors. Each successful identity x has a stable hidden QueryDAG variant and target F_x. A planner can interleave arbitrary Round 2 observation requests tagged with one identity apiece. It must return every prescribed output in order, preserving the full error payload at every failed acquisition. Local workspace is unrestricted. Let r_x count private indices where F_x differs from its baseline value. DirectSum.optimum gives the exact worst-case number of observations as the sum over distinct successful identities of ceiling(r_x/2). Two odd remainders cannot share one request. The all-zero history combination forces this price.

DirectSum.contract specializes to complete semantic keys for a per-identity policy. The charge for each identity uses the union of its ready requests. Refusal diagnostics and acquisition errors can have different types. Duplicates require a stable identity and fixed computation for that identity. The list and success information are supplied, with no inference that a later acquisition is safe to omit. This is offline and unlike a resident cache has no eviction or memory constraints.

## Why the assumptions matter

DirectSum.fixedOthers simulates a planner with all identities except one fixed to baseline. Each remaining call corresponds to one trace entry with the selected tag. DirectSum.effect proves that a single changed successful identity changes the entire ordered output iff its own target changes. The one-history lower bound therefore applies separately, and disjoint bounds the sum by the trace length. The upper strategy scans once per distinct identity and restores the full list. DirectSum.gathered proves both exact cost and semantics.

DirectSum.sparse weakens product independence. It suffices to allow the all-zero world and, for each successful identity, its single-identity deviations that change its target. No simultaneous changes are needed. This is sufficient only. DirectSum.coupled formalizes a counterexample to dropping all such restrictions. On a list containing two distinct identities, a repeat and an intervening error, force both hidden bits to be equal. One observation suffices where independent states require two. An empty successful set costs zero.

Compare [Jain, Klauck and Santha's direct-sum theorem](https://arxiv.org/pdf/1004.0105). The projection argument is standard. Here the common hard input permits the smaller promise, and we charge distinct complete identities with output reconstruction across repeated successes and independent errors. The per-input query count itself comes from the extension graph oracle. A fresh Sol proposed the baseline projection and emphasized early exits and correlations. A second Sol checked projection, error types, the sparse condition and the coupled example. Costs unknown.

sum_control.py optimized paired-test decision trees on 672 tasks spanning 5,984 worlds. Two identities have arbitrary binary output maps through m=3 under full and sparse promises. A coupled bit drops the optimum to one. The finite optimizer is restricted to pair tests. The formal result permits arbitrary single-identity extension observations. A disposable native chain supplies a small rank and parent replay with a repeat and a supplied error. Neither the tagged oracle nor stable cross-event acquisition is certified for native Vepo.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3320 from 818cb88fb500938e06abfbf0b8fdee2d1a4a38d6afe8501ad187ad3da94291d8 to 60a7d1ca41fc11d8a14ed9a786d2d9c42d01d9b3995e3cc7ab62ec2208b90f9d. Sync and all 614 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 515 modules, 2,566 theorems. Dependencies overlap, propext 2,427, Classical.choice 2,214, Quot.sound 2,307, 137 axiom-free. Jointcost and directsum share one revision and clean replay. Both controls used the same fresh temporary Lean objects via sum_control.run followed by jointcost_control.run with build=False. Separate commands below also allow independent replay. Verify the Round 3 manifest with python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 3 as well.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-directsum/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/sum_control.py
    CHECK_CHANGED_FILES="$(vepo ls 60a7d1ca41fc11d8a14ed9a786d2d9c42d01d9b3995e3cc7ab62ec2208b90f9d research/lean)" vepo check

Next characterize the joint query power and cost on arbitrary promises.
