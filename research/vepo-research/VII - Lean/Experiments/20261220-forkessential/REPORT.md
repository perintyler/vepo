# Exact size of a bounded fixed panel

ForkBudget.exactBudget assumes distinct visible IDs below B, at least two, and k≥2. Among fixed lists of words of length two through k that certify agreement through k against every DAG, a positive model needs one per unordered pair when k=2 and one per ordered pair for k>2. An empty model always needs one per unordered pair. The upper construction works even on cyclic graphs.

For positive models isolate a single required multiset by adding a path from x to y of length k if y precedes i, otherwise k−1. forceWord and admits show that precisely permutations of the ordered probe can disagree through k. For empty models a single edge x→y singles out the support pair. The control exhausts 12888 cases on 30 calibrated DAGs and three single-edge controls. Tests longer than k, adaptive information and a fixed separate hidden budget are outside this optimum.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Source map and scope

Round 2 Algebra's history observation is matched through the visible word criterion. Compare ID and sum, or absence, with zero self, unit parent costs and repeated visible inputs. The history theorem covers later legal extensions when unrestricted agreement follows. The reported word length is neither an extension size nor a number of parent writes. The model has at least two distinct visible IDs below B and one hidden candidate i below B with all visible IDs pointing directly to it. The empty model uses i=B. Candidate graph labels need not lie below B.

For Foundations the ordered word list separates a specified model from candidate responses. Possibility's key here is the exact response on every admissible input. Computation counts entries in a fixed query list for one target class. [Goldman §5.1](https://people.csail.mit.edu/rivest/student-theses/phd-1990-goldman.pdf#page=89) gives the teaching sequence formulation. [Mulder and Novick](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=1) study repeated distance-minimizing profiles. This synthesis gives exact visible test lengths and counts for a directed, rank-resolved special case. See FORKCLASS.md and FORKCAP.md. Excludes packet costs and complexity of reading an arbitrary graph.

Fresh Sol independently proposed the cycle and DAG chains, ordering caveat and single-multiset construction. Use only the scored observation here. A separate fresh Sol confirmed that the count lower bounds concern fixed bounded tests against DAGs with unrestricted hidden supply. The horizon uses a supplied list covering hidden vertices rather than a numeric rank bound. Both reviews recorded at M368, inference charges unknown. The guarded draft name check found an existing ForkSingle module, preserved it and used ForkMultiset instead.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3672 from c9b6f412b14afb8626ac78ac7335f722e01777f1f49975e088fab975a0544bd1 to 5830e6fab6883ac79374b44c948eaf9b26001f26f71899313fd205b33201c091. Sync and all 2124 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The forkcap_controls.py fresh snapshot rebuilt the ForkBudget closure, 469 modules and 2136 named theorems under warnings as errors. Axiom counts overlap, with propext 2029, Classical.choice 1863, Quot.sound 1947 and 107 axiom free. All five controls passed in the same isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-forkessential/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.ForkHorizon.exactBudget
    python3.13 -B research/lean/forkcap_controls.py forkcap_panel_control
    CHECK_CHANGED_FILES="$(vepo ls 5830e6fab6883ac79374b44c948eaf9b26001f26f71899313fd205b33201c091 research/lean)" vepo check

    python3.13 -B research/lean/forkcap_controls.py

Next exercise fixed supports and rank order on acquired data.
