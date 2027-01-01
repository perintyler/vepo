# Exceptional small multiplicity bounds

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 16 Foundations SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

## Machine checked

Use the same fixed-list acquisition problem and ordered replacement-draw totals as forecastcost. Price.GraphConflict k m means two length-m output lists on the private states, each multiplicity at most k, agree on every b<k forecast but differ in feasibility at some graph budget. The lists are represented by Nat-valued maps. There is one guaranteed change and at most one visible lost reply. For positive m the forecasts are the Round 16 expectations D_b multiplied by m^b on both sides. Round 2 Target.observe returns the ordered maxima and both lexical winners over separated extensions.

* Price.trivialBound excludes conflicts for k≤1.
* Price.two gives conflicts exactly at m=2 and every m≥4. Compare all singletons with as many pairs as possible and one singleton if needed. At three labels every allowed task costs two. The prefix includes sizes zero and one, which reveal no frequency information at fixed m.
* Price.three gives conflicts exactly at m≥8. At six and seven, the two different histograms consistent with a colliding prefix both cost m−3. Price.between uses the alternating row and the mass constraints to force the two possible pairing credits and handle the peak. For m≥8 let i=m mod 2 and j=floor(m/2)−3. Use counts of singletons, doubletons and triples (i,j+3,0) and (i+3,j,1). The exchange preserves mass and second moment but changes the price. The top bound need not be achieved on both sides.

A first monolithic arithmetic proof ran out of deterministic heartbeats. Splitting the peak and cost bounds and normalizing the indices let Lean check it with the original limits. Joint Sol challenge recorded with forecastcost. A fresh type auditor confirmed the witnesses, m=0 interpretation and budget quantifiers. Costs unknown. See [Wu and Yang](https://arxiv.org/abs/1504.01227) for the support-estimation comparison. Here exact integer thresholds distinguish ambiguity of a histogram from ambiguity of the acquisition decision.

The shared forecastcost_control.py runs exhaustively through m=18 at these bounds. All cases agreed. The private-state guarantee, occupancy forecasts and erasure layer remain separate from the disposable native graph tests.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3335 from dd3052c5caa73e3257cf0203219908c2f9edc5db42214081bf7d61f33691da25 to b4fcf8d7a71fdf5df06e4fb48ae6d53489ec8a0e88a723b110d144499cab0090. Sync and all 660 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 553 modules, 2,695 theorems. Overlapping dependencies propext 2,554, Classical.choice 2,338, Quot.sound 2,430, 139 axiom-free. Forecastcost and smallforecast share a guarded revision, a fresh forecastcost_control.run and a clean replay.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-smallforecast/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/forecastcost_control.py
    CHECK_CHANGED_FILES="$(vepo ls b4fcf8d7a71fdf5df06e4fb48ae6d53489ec8a0e88a723b110d144499cab0090 research/lean)" vepo check

Next measure the largest cost difference at a common forecast prefix.
