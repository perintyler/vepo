# Two equality tests for each ordered observation

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

The two oracles on the one-switch QueryDAG family can simulate one another exactly. PairOracle.oracle answers whether the hidden index equals each of two specified private indices. An out-of-range index always gets false, including zero. Target.observe uses ordered maxima and two lexical winner IDs including independent absence, with the full separated Round 2 append convention. PairOracle.toBits and toWords preserve the output of every deterministic decision tree in each world and map its actual query trace pointwise. PairOracle.equivalent gives identical feasibility for every constraint on state, final answer and realized query count. A decoder knows the family and index range. The adapters need not be effective or efficient.

PairOracle.simpler assigns a possible change index to each of the full and maximal comparisons. In the absence of a reported change the corresponding baseline reply is enough. If the bit is true the exact state is known and its reply can be reconstructed. Target.hit, together and joinLaw justify this even for interleaved fresh IDs and tied minima. The converse adapter clips invalid positions to one for query construction and ignores them on output. The two-index word identifies the changed private index when tested and defaults to zero otherwise. Repeated indices are permitted. At m=0 an empty-word request pads the tree so that counts remain exact. This is an equivalence of observations on a specified graph family. It has no implication for hidden inspection, payloads or native availability.

Compare [Nowak on generalized binary search](https://nowak.ece.wisc.edu/GBS_arxiv_v4.pdf). Instead of choosing tests greedily, this result identifies the precise menu of paired equality tests sufficient to reproduce any legal extension strategy and proves the converse cost-preserving reduction.

A fresh Sol flagged the need for padding and equal-index probes. A second confirmed type scope and exact statewise depths. Both reviews also covered the promise application. Costs unknown. oracle_control.py tests Lean bit replies and generated words against independently computed ordered observations on 2,249 cases, including clipped indices, repeated entries and empty queries. For synthetic questions, response changes are checked against baseline winners. A disposable native chain separately checks ordered maximal absence. All underlying graph hypotheses remain empirical obligations for native use.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3323 from 60a7d1ca41fc11d8a14ed9a786d2d9c42d01d9b3995e3cc7ab62ec2208b90f9d to 49b1f0992cab246aa67296f0fff3e8ad27bff30030d0cf69c037a2860972bc27. Sync and all 622 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 521 modules, 2,586 theorems. Dependencies overlap, propext 2,446, Classical.choice 2,233, Quot.sound 2,326, 138 axiom-free. Simulator and promise share one revision and clean replay. Both controls used the same fresh temporary Lean objects via promise_control.run followed by oracle_control.run with build=False. Separate commands below also allow independent replay.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-simulator/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/oracle_control.py
    CHECK_CHANGED_FILES="$(vepo ls 49b1f0992cab246aa67296f0fff3e8ad27bff30030d0cf69c037a2860972bc27 research/lean)" vepo check

Next solve arbitrary promised targets.
