# Detect rank loss from restricted rows

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

Follow-up to Round 2 F05. Computation's allowed acquisitions may correlate with the state. A legal relation r on state X and schedule S describes the pairs whose response rows matter. Compare [Lenth (2015), p. 198](https://journal.r-project.org/articles/RJ-2015-016/RJ-2015-016.pdf) on estimability via row span. We use rational linear combinations, arbitrary domains, finite generating lists and exact homogeneous width. The question is whether restricting the rows can lower that width for any choice of tests at fixed masks. Neither a priority claim nor a claim about which pairs Vepo realizes. Costs unknown.

## Machine checked

Shared.Schedule.imageRank in FiberRank. Pulling all columns back along any map h preserves rank iff every spanned function vanishing on the image vanishes everywhere. The proof chooses a basis before pulling it back and characterizes independence of its image. In restrictLaw this specializes to onRows on the subtype of a predicate. It needs no finite enumeration or injectivity.

fiberLaw in FiberLaw takes an ordered list of rational masks m on S. Group columns are products m(s)f(x), without an extra global constant. On each state x call the legal schedules its fiber. The rank on legal pairs equals full product rank for every finite local list assignment exactly when each fiber preserves the rank of the masks. The forward direction uses one singleton test at a time with the same singleton in every group. The reverse direction takes sections of each spanned function. Empty X or S causes no exception.

Sol challenged the criterion and a separate Sol inspected the final types. fiber_control.py compared direct rank with the criterion on 256 relations from two states to four schedules, the four patterns of two masks. Exactly 64 preserved rank for the singleton basis. For fibers {10} and {00,01,11}, both projections are onto. Constant-only local tests retain rank two, while the singleton basis drops from four to three. The script also checks Lean tensor evaluation. This is a synthetic control, independent of the fixture results.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3530 from 49ea804d2ede3e34c873f33c8633f6817269f934d14209ea1b33aedd33a983eb to d928fd66593db316d066832822a320596bd937ec57bee8346d53c970a083b71b. Sync and all 1180 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,011 modules and 4,405 named theorems. Overlapping axiom counts propext 4178, Classical.choice 3805, Quot.sound 3978. 222 axiom-free. Both controls passed in shared logs.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-fibers/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/fiber_control.py
    CHECK_CHANGED_FILES="$(vepo ls d928fd66593db316d066832822a320596bd937ec57bee8346d53c970a083b71b research/lean)" vepo check

Next determine what changes with an automatic constant column.
