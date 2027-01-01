# Which added groups need new features?

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

Round 2 Foundations F05 on linear decoding under changing continuations, and Computation's separate acquisitions. Follow-up to groupstatus. Compare [Sidiropoulos and Bro (2000), Lemma 1](https://www.researchgate.net/profile/Rasmus-Bro/publication/239533454_On_the_Uniqueness_of_Multilinear_Decomposition_of_N-way_arrays/links/64535fd7809a53502148243f/On-the-Uniqueness-of-Multilinear-Decomposition-of-N-way-arrays.pdf) on columnwise tensor products. We ask for the exact zero rank increment test when a known family of independent mask columns is fixed. No priority or Rust claim. Costs unknown.

## Machine checked

Shared.Schedule.pack builds columns m(s)f(x) for each selected mask m and its local tests f. Work over the rationals on the full product, allowing empty domains and zero columns. NoCost proves the following equivalence when the selected masks are linearly independent. An added group leaves rank unchanged iff either its local columns all vanish or its mask belongs to the span of the selected masks whose individual local spaces already cover the entire added local list. No constant-column requirement here. Eligibility remains sufficient on dependent masks.

For necessity, recoverMask evaluates a nonzero added test at one point. Its mask then has a unique expansion. Isolate looks at each coefficient in turn. If nonzero it forces every added local test into that group's span. Tight extends this to any family containing the selected blocks and characterizes when the sum of selected ranks already equals the combined rank. If selected masks are dependent, nested and perGroup still give a criterion by full packed-span containment.

## Challenges

Sol independently recovered the coefficient criterion and offered a control. Use the two coordinate indicators as masks. One block tests truth and p, the other only truth. Their sum mask is available and the pooled local tests span p, but the product of that sum with nonconstant p costs an extra coordinate. The type auditor supplied another control. On a repeated constant mask give one copy the first point indicator and one the other. Neither covers both. Adding both tests at that mask costs nothing. Obstruction checks that example. A fresh additional audit confirmed which direction it defeats. A weaker general hypothesis is the next question.

schedule_cover_control.py compared direct fraction ranks with eligibility for 2,560 cases, finding 1,276 free additions. Includes zero lists and signed masks. The rank controls and the two duplicate-mask evaluations were rerun after explicitly typing the function binder in a draft Lean example. This is separate from kernel checking the theorem.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3519 from ed55d60f6e958efeaa4e53e552cc2b83fb39d030581fc1041823106ffea565f9 to 257c071b03e0a38cc8fd604ac1c9b608900f6e5ceb32169b186275ffaff8f0ed. Sync and all 1152 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 990 modules, 4,337 theorems. Dependencies overlap, propext 4,110, Classical.choice 3,738, Quot.sound 3,910, 222 axiom-free. Both controls ran in the shared log.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-schedulecover/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/schedule_cover_control.py
    CHECK_CHANGED_FILES="$(vepo ls 257c071b03e0a38cc8fd604ac1c9b608900f6e5ceb32169b186275ffaff8f0ed research/lean)" vepo check

Next find the tight lower bound from local ranks and schedules.
