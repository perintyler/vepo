# Sharp additional budget under incomplete occupancy data

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 16 Foundations SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

## Machine checked

Fix multiplicity cap k≥4 and m private states. Compare all ordered pairs of Nat-valued targets with the same Round 16 occupancy totals for b<k, equivalently equal expected distinct counts on uniform replacement draws when m>0. Under Round 2 Target.observe on the depth-three family, exactly one private change is promised. Give each target its own fixed list and decoder tolerating one visibly lost whole response.

Spread.Safe asks for a uniform allowance d such that every budget q feasible for the first target makes q+d feasible for the second. Spread.optimum gives the least such d. Put B=2^(k−2), M=kB, t=floor(m/M), r=m mod M and D=tB. Then

    d = floor((D+1)/3)  if r=1
        floor((D+2)/3)  otherwise.

The exception loses one from ceiling(D/3) exactly when r=1 and D is 1 mod 3. At cap four and sizes 16, 17, 18 the exact allowances are 2, 1, 2. Below M the allowance is zero. This is the worst absolute difference over all such pairs. A given forecast class can have much less ambiguity.

Spread.lower bounds the first pair count by half the mass of the positive part of the scaled alternating row. The coefficient c costs cM units of population and the pair counts differ by cB. Smaller coefficients cannot beat the last full block. At coefficient t, when r=1 parity forces the lower cost list to have exactly one unmatched label. Spread.attain builds both scaled rows with a common padding of q doubletons and r−2q singletons, q=0 when r=1 and q=(2r mod 3) otherwise. Price.tabulate realizes the lists as target maps. There is no requirement to retain the same queries. The lower and upper budget tests are existential about each list.

The Sol challenger independently derived the exception and suggested this residue-based padding. A fresh Sol checked the quantifiers and attainment. Costs unknown. Compare the moment method of [Wu and Yang](https://arxiv.org/abs/1504.01227). The discrete cost objective and graph realizability are specific here. No sampling, native forecasting or execution-time guarantees.

uncertainty_control.py compared 576 Lean widths with an independent search over scales and residual pair counts modulo three. It also checked 5,104 full profiles at cap four through size 36 by grouping on exact moments. Native disposable graph observations check lexical order, parent structure and returned absence. The synthetic populations and loss channel are separate.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3339 from b4fcf8d7a71fdf5df06e4fb48ae6d53489ec8a0e88a723b110d144499cab0090 to 2483b695a424a6dac6ffbe37912972b2d696652760332baea348a3b503d9b83c. Sync and all 672 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 563 modules, 2,729 theorems. Overlapping dependencies propext 2,587, Classical.choice 2,369, Quot.sound 2,461, 140 axiom-free. Uncertainty and commonlist share a guarded revision and clean replay. Controls used fresh temporary objects, uncertainty_control.run, compilation of CommonOrbit, CommonBudget, CommonDecoder and CommonSeparation in that order, then commonlist_control.run with build=False. Separate replay commands below.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-uncertainty/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/uncertainty_control.py
    CHECK_CHANGED_FILES="$(vepo ls 2483b695a424a6dac6ffbe37912972b2d696652760332baea348a3b503d9b83c research/lean)" vepo check

Next investigate reuse of a single list.
