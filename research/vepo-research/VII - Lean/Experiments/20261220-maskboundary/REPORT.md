# When individual coverage is an exact price test

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

Round 2 Foundations F05 asks about linear decoding. Computation separates acquisition outcomes from successful reads. Here price is exact rational column rank over the full state × schedule product. Compare [Sidiropoulos and Bro (2000), Lemma 1](https://www.researchgate.net/profile/Rasmus-Bro/publication/239533454_On_the_Uniqueness_of_Multilinear_Decomposition_of_N-way_arrays/links/64535fd7809a53502148243f/On-the-Uniqueness-of-Multilinear-Decomposition-of-N-way-arrays.pdf) on columnwise tensor products. This follow-up asks for a uniform criterion for an extension to cost zero. No claim of priority, finite enumeration complexity or Rust behavior. Costs unknown.

## Machine checked

Shared.Schedule.universalPrice in MaskPrice. Fix a finite ordered list of rational masks on S. Each old block contributes products m(s)f(x) with local functions f whose span contains truth. Allow arbitrary new local functions. Consider the following proposed criterion. Rank is unchanged iff every new local function vanishes or the new mask belongs to the span of the old masks whose individual local spaces cover the entire new local list. This criterion holds for every assignment iff X has at most two elements or the old nonzero masks form a linearly independent list. Zero masks may be deleted, repeated nonzero masks still count. Empty domains and empty candidate lists are covered. There is no automatic intercept in this statement.

MaskTrim removes zeros. On two states any nonconstant test together with truth spans the local space. Otherwise choose distinct x,y,z. A dependent nonzero mask can be expressed using a suffix of the list. Give its block the x indicator and the others the y indicator, with truth everywhere. Adding the same mask with the indicator of the union is free. No individual block covers that indicator. Even three different masks comprising two coordinates and their sum can do this. Without the unital hypothesis, on two states give repeated nonzero masks just the respective singleton indicators. Their combined space covers truth.

Sol's challenge suggested the union control. Fresh Sol type review confirmed the quantifiers. mask_boundary_control.py used exact fractions on binary masks over two schedules and one to three states. Of 684 indexed candidate checks, 39 mask-list and state-size combinations had a discrepancy exactly where predicted. Also checked the nonunital failure and Lean pairTest values. These checks exercise the algebra separately from Vepo.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3525 from 257c071b03e0a38cc8fd604ac1c9b608900f6e5ceb32169b186275ffaff8f0ed to 49ea804d2ede3e34c873f33c8633f6817269f934d14209ea1b33aedd33a983eb. Sync and all 1168 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,001 modules, 4,374 theorems. Dependencies overlap, propext 4147, Classical.choice 3775, Quot.sound 3947, 222 axiom-free. All three controls ran in shared logs.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-maskboundary/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/mask_boundary_control.py
    CHECK_CHANGED_FILES="$(vepo ls 49ea804d2ede3e34c873f33c8633f6817269f934d14209ea1b33aedd33a983eb research/lean)" vepo check

Next characterize the constant field for tagged observations.
