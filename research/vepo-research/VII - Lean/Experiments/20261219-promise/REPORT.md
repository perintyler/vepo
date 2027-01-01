# Exact price with arbitrary promises, including an absent baseline

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Restrict the depth-three single-switch family to any subset P of 0 through m. The target F can have arbitrary output type in Type. Let N count permitted states. If zero is allowed, let L count permitted states with F equal to F(0). Otherwise let L be the largest permitted output-class size. The least uniform worst-case budget is ceiling((N−L)/2) requests. The formula includes the empty promise at zero cost. Promise.existsLargest constructs the required extremum by minimizing the number of exceptions. Promise.formula and exactPrice establish both directions. As in the simulator report, the oracle gives the complete ordered Round 2 observation with arbitrary separated appends on the family.

A false step would be to bound the all-negative path by the budget when the baseline is illegal. Instead, prune the tree at the legal budget first. This preserves every legal answer and bounds the artificial path. Its output is the default y. Any permitted index returning another answer must occur among the paired positions on this path. This proves the lower bound including a possibly fictitious baseline default. For the converse, assign y to the excluded indices. The previous all-world solver now pays only for the required exceptions. If zero is admissible the default constraint follows from the actual answer there.

Compare [Nowak on finite query menus and adaptive identification](https://nowak.ece.wisc.edu/GBS_arxiv_v4.pdf). This exact computation uses the paired point-query menu proved equivalent to arbitrary legal graph extensions. There is no assumption that the output function identifies a unique state or that output equality is computable. The Sol challenger emphasized stopping at an infeasible branch. A separate Sol confirmed pruning, the forced default and the zero cases. Costs unknown. These are the joint reviews recorded with simulator.

promise_control.py independently optimized all three-valued functions on all promised subsets through m=4. Of 9,330 tasks, 4,665 excluded zero and 1,692 strictly improved on retaining the default F(0). The original finite solver has a nonempty input assumption and failed on the first empty promise. The new control handles that boundary explicitly and uses the unchanged solver elsewhere. A separate disposable native chain checks the ranked parent relation and singleton absence. Neither the promise nor the oracle is claimed as native behavior.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3323 from 60a7d1ca41fc11d8a14ed9a786d2d9c42d01d9b3995e3cc7ab62ec2208b90f9d to 49b1f0992cab246aa67296f0fff3e8ad27bff30030d0cf69c037a2860972bc27. Sync and all 622 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 521 modules, 2,586 theorems. Dependencies overlap, propext 2,446, Classical.choice 2,233, Quot.sound 2,326, 138 axiom-free. Simulator and promise share one revision and clean replay. Both controls used the same fresh temporary Lean objects via promise_control.run followed by oracle_control.run with build=False. Separate commands below also allow independent replay.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-promise/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/promise_control.py
    CHECK_CHANGED_FILES="$(vepo ls 49b1f0992cab246aa67296f0fff3e8ad27bff30030d0cf69c037a2860972bc27 research/lean)" vepo check

Next measure the cost of visible erasures.
