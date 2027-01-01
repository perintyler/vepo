# The exact condition behind the long query

ReturnCut.chainCondition is a fixed-graph iff for bounded exposed walks, Domain, i below T, the ports among chain indices and K=N+r+1 at most L+2. Correctness is equivalent to the following implication. If the direct-parent conditions hold and some distinct-port crossing exists, some crossing must have length at most K. The two crossings may have different endpoints.

ReturnClass gives two sufficient cutoffs. Cover every hidden vertex on a walk between distinct ports by i and fewer than h further ranks. Write C=min(h,T−N). Without restrictions use C+1. To use C it suffices to forbid returns from i whenever Direct holds. Other cycles remain possible. The finite check contrasts a separate cycle, a long return, a short extra crossing and a shared-parent fault.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Interfaces and limits

Round 2 Algebra supplies the raw and ordered maximal observations with lexical tie breaking. This tests weakening the history assumptions. Foundations motivates counting occurrences for a fixed question, Possibility the class bit and Computation the separate check on the printed continuation. See FORKRETURN.md, FORKSKEW.md and FORKWEIGHT.md. The [median profile definition](https://repub.eur.nl/pub/25628/EI2011-25.pdf#page=4) sums distances on repeated inputs. [Angluin 1988 §2](https://homepages.math.uic.edu/~lreyzin/papers/angluin88.pdf#page=5) provides context for comparing query interfaces. Our extension compares two specific families of possibly cyclic rows in a single joint observation. Cycles are a stress test outside native parent DAG behavior. No claim of priority or native realization.

An independent Sol identified the saturated return and the conditional no-return argument. It left the cyclic price open. A separate Sol type review confirmed the coverage includes detours in crossing walks, that detection can use another pair, the decision-only scope of quietPrice, the distinct cap and the three surcharge regimes. The length condition in chainCondition concerns the chain index list w. Both assignments at M443, costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3702 from 08ec3025a8482cc8d600d3153b615d83208b5ff8feb3120fe875357c6934b43b to 9c41dd43b5bf1e90238a5f28a6596d684582285aa08a2d8027fa4f91ac60f9f1. Sync and all 2412 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The forkreturn_controls.py fresh snapshot rebuilt the ReturnPlan closure, 652 modules and 2721 named theorems under warnings as errors. Axiom counts overlap, with propext 2598, Classical.choice 2391, Quot.sound 2496 and 123 axiom free. All five controls passed on this isolated build. clean.log is the audit portion of controls.log. The library command is an alternative replay. Evidence identifies the private inventory, with verification limited to the named closure. Python 3.13, deterministic enumerations, disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-forkreturn/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.ForkReturn.cyclic
    python3.13 -B research/lean/forkreturn_controls.py forkreturn_cut_control
    CHECK_CHANGED_FILES="$(vepo ls 9c41dd43b5bf1e90238a5f28a6596d684582285aa08a2d8027fa4f91ac60f9f1 research/lean)" vepo check

    python3.13 -B research/lean/forkreturn_controls.py

Next saturate the return path.
