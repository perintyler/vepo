# Executable budget from output frequencies

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

On the same Round 2 Target.observe family with one guaranteed private change, a fixed query list and one visible whole-reply erasure, Histogram.optimum equates budget feasibility with comparing the executable cost on the private output list to the budget. Assume decidable output equality. No finite alphabet or canonical representative is needed. For each distinct value y let c(y) count its occurrences. Set r=m−max c, taking zero for the empty maximum, and p=sum floor(c(y)/2). Evaluate the smaller of FixedLoss.need r 2 and Classes.packed m p, as proved in classes.

Histogram.remove proves that removing any legal matching pair decreases the sum by one. A largest matching cannot leave a residual equal-output pair. Histogram.maximum computes its size without searching. Histogram.frequent allows ties and takes F(0) as a witness for an empty domain. Histogram.price proves minimization over defaults. This computes the budget, with classical decoder existence inherited from the previous theorem. It makes no complexity guarantee.

The Sol challenger found class sizes (3,3,1,1,1) and (3,2,2,1,1). Histogram.collision and interferes verify identical total 9, number of classes 5 and maximum 3, yet only the second admits five requests. The first needs six. A separate Sol confirmed the counterexample and assumptions. Costs unknown. Compare the output-dependent separation criterion in [Lenz et al.](https://arxiv.org/pdf/2102.03094). The paired-query graph constraint is responsible for the within-class counts.

histogram_control.py compared Lean's pairing count and budget with independent recursive matching and default enumeration over all set partitions through seven positions and the two nine-label cases, 1,158 in total. A disposable native graph checks parent data and absence only. The target mapping, synthetic change guarantee and loss channel are separate.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3331 from fe5703e50e3ad538752847b3bef61d661d28b32ea3dd006dee00dc15e8c36974 to dd3052c5caa73e3257cf0203219908c2f9edc5db42214081bf7d61f33691da25. Sync and all 650 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 544 modules, 2,659 theorems. Overlapping dependencies propext 2,518, Classical.choice 2,303, Quot.sound 2,395 and 139 axiom-free. Classes and histogram share one guarded revision and clean replay. Controls used shared fresh temporary objects, histogram_control.run first then classes_control.run with build=False. Separate replay commands below.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-histogram/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/histogram_control.py
    CHECK_CHANGED_FILES="$(vepo ls dd3052c5caa73e3257cf0203219908c2f9edc5db42214081bf7d61f33691da25 research/lean)" vepo check

Next connect this price to exact finite-batch forecasts.
