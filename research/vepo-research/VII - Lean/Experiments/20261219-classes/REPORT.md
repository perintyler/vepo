# Grouped answers when one private change is guaranteed

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Use the m private labels of the depth-three family, excluding zero. Recover an arbitrary F of the active label by a fixed list of Round 2 Target.observe requests on legal separated extensions. At most one complete answer may be visibly erased. Classes.Identifies asks for a decoder on received lists. Classes.optimum characterizes feasibility at every budget. For any default y let r count labels outside its output class. Let p be the maximum number of disjoint equal-output pairs. By Classes.minimize, best and existsLargest the optimum is the smaller of

* zero for r=0, otherwise max(2,r), minimized over y,
* p + ceiling(2(m−2p)/3).

An untouched label forces every label outside its class to be hit twice. FixedLoss.batchLaw realizes this case. If every label is touched and two singly covered labels share a request, erasing the request shows they must agree in output. Peel both labels and the request, preserving coverage and separation elsewhere. Once no such pair remains the triple counting bound applies. Conversely ask once about each matched pair and use Guaranteed.suite on the remaining labels. Incidence on disjoint parts adds across requests. The maximum matching gives the cheapest packing, even with rounding. The upper and lower transfers use the complete observation, including both lexical winners and the ordered maximal word. Constant, singleton and empty domains have cost zero. No effective equality or finite output type is required for this existence result.

[Lenz et al., Function-Correcting Codes](https://arxiv.org/pdf/2102.03094) motivate imposing distance only across different function values. Here each coordinate must be simulated by a legal graph query. A Sol challenger recovered the decomposition from two-vertex components. The independent type auditor confirmed the classical decoder, disjointness and minimization, and identified the unformalized frequency formula pursued in histogram. Costs unknown.

classes_control.py tested 368 tasks against 6,227 multisets using independently evaluated graph replies. All three-valued assignments and identity through five labels agreed but none strictly favored pairing. The first assertion requiring both winners failed. The dated extension checks identity on six labels, all shorter multisets and one two-triple construction. Packing wins 4 to 5 there. Skipping wins strictly on 225 tasks. The native disposable graph checks parent data, lexical rank and returned absence. Erasures and the guarantee are modeling assumptions.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3331 from fe5703e50e3ad538752847b3bef61d661d28b32ea3dd006dee00dc15e8c36974 to dd3052c5caa73e3257cf0203219908c2f9edc5db42214081bf7d61f33691da25. Sync and all 650 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 544 modules, 2,659 theorems. Overlapping dependencies propext 2,518, Classical.choice 2,303, Quot.sound 2,395 and 139 axiom-free. Classes and histogram share one guarded revision and clean replay. Controls used shared fresh temporary objects, histogram_control.run first then classes_control.run with build=False. Separate replay commands below.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-classes/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/classes_control.py
    CHECK_CHANGED_FILES="$(vepo ls dd3052c5caa73e3257cf0203219908c2f9edc5db42214081bf7d61f33691da25 research/lean)" vepo check

Next evaluate via a histogram.
