# Three different ways of counting a contribution

Continue [F34](SYNTHESIS-34.md). Across the last seven studies the units of value change. Completing every task, controlling the worst incident on a recovery list, and generating a new byte string can give different predictions for the same worker count.

## Information has an operating range

With four required tasks and eight anonymous workers in two iid waves, first fixing one task deterministically and then spending seven draws on the other three attains 602/729. No one-bit broadcast can improve this. [Partial bounds and failed sorting argument](Experiments/F35-uniformity/REPORT.md) and [completion by a finite certificate](Experiments/F36-tag/REPORT.md).

At h tasks and h(ln h+z) workers, fixed z and h growing, a bit is strictly useful. At z=0 the optimal limits move from 0.367879 to 0.455580. The optimal sender can exploit two equal parts. [Proof and exact curve](Experiments/F37-bit/REPORT.md).

With more signals, insisting on disjoint groups saturates at 2/e at z=0. Just 66 overlapping options on 12 parts do better. [Optimal large-menu failure exponent](Experiments/F38-overlap/REPORT.md). In fact replacing a bound on total options with the same bound on how many can serve each task preserves this exponent. If B is the natural log of that bound and N ln N=B then −ln failure is B+(z−1)N+O_z(B^(3/4)) in the successive limits. [Incidence proof and constructive modular dispatcher](Experiments/F39-incidence/REPORT.md). Modelled reliability requires correct identification of first-wave omissions.

## Text diversity and acceptance are separate

R13 asked how much ambiguity costs in length-balanced families. Even two distinct consecutive lengths per site allow #P-complete distinct counting, while the R13 universal byte-mask test admits linear checking. [Short explicit menus](Experiments/F40-outputs/REPORT.md). The independently released R14 small menus impose different constraints. Capping multiplicity at k still gives parameterized hardness for exact counts and exact expected distinct returns. Yet sampling histories and counting the multiplicity of the sampled texts costs O(min(k,b) ε⁻² log(2/δ)) expected samples at batch b for relative error ε, error probability δ. [Proof and prototype](Experiments/F41-diversity/REPORT.md). A collision statistic alone fails already at three draws. Use this for uniform independent proposals conditioned on length. Applying it to real agents would require a calibrated proposal law and a separate model of acceptance.

## Evidence

[Recheck](verify-through41.py) in the assigned Slot with python3.13 -B. [Log](verify-through41.log) validates F08–41 frozen artifacts, 102 ledger rows at inspection, 15 original seals, 14 public releases within the program, all 47 immutable files in research/foundations at 7e91f4ee34c074d57f009e387b5376fa4c246ae62143e6036ca4047f4d6a1bd3, and 34 selected offline replays. Selected replays exclude large certificates and capped failures. No new Rust suite, native trial, cost or latency inference. The next step is to connect adaptive verifier acquisition to the representation width in R14.
