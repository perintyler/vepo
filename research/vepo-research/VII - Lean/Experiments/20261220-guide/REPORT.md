# Replay a result by name

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

This is an engineering milestone. GUIDE.md maps the released history observer, complete conjunction key, response rows and named acquisitions to the hypotheses and proof commands. It complements the early README. Run from the private Slot with Python 3.13 and assertions enabled.

    python3.13 -B research/lean/library.py find movingWinner
    python3.13 -B research/lean/library.py plan Envelope.full Joint.reuse
    python3.13 -B research/lean/library.py check Envelope.full Joint.reuse

library.py builds on audit.py. Lookup provides theorem source lines and plans a transitive module slice. Replaying a slice audits every named theorem within it and can miss an unrelated collision elsewhere. Use the full check for integration. The declaration conventions of the audit script apply. The example above compiled eight modules and checked 54 named theorems, 13 without axioms. The others use subsets of propext, Classical.choice and Quot.sound.

Sol reviewed scope. The guide distinguishes scored raw comparisons from maximal reduction requiring reachability. It identifies the role of the legal anchor, nonempty domains, status equality and refusal payloads. Check the linked fixture reports for empirical scope. There is no new Vepo observation claim.

library_control.py checked source indexing, ambiguous and missing names, stale entries and cycles. Early 990-module inventory had 4,337 entries and 40 routes. Combined replay verifies 4,374 entries and all 43 guide references. Costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3525 from 257c071b03e0a38cc8fd604ac1c9b608900f6e5ceb32169b186275ffaff8f0ed to 49ea804d2ede3e34c873f33c8633f6817269f934d14209ea1b33aedd33a983eb. Sync and all 1168 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,001 modules, 4,374 theorems. Dependencies overlap, propext 4147, Classical.choice 3775, Quot.sound 3947, 222 axiom-free. All three controls ran in shared logs.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-guide/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/library_control.py
    CHECK_CHANGED_FILES="$(vepo ls 49ea804d2ede3e34c873f33c8633f6817269f934d14209ea1b33aedd33a983eb research/lean)" vepo check

Next test the exact mask criterion for arbitrary feature groups.
