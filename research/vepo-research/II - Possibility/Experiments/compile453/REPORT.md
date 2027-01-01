# A verified compiler for arbitrary subsets of 642 spelling changes

Private vfr-1219-possibility op 3613 from 4c5585d5abfca8a82793257b39355de08b37f0dbd0067a471e5beda5944a859e to 4e16ad7820179649054ea5812f68ebe116d078973bb24596b70e3f5c462a1406. CLI and attributed MCP 2bb27f6 match upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c. Separate nested mismatched build diagnostic persists. Six guarded additions, 208 saved paths. Named sync, ref and non-executable byte checks by CLI, MCP and disk passed.

Run python3.13 -B research/possibility/spelling_compile.py from Slot. Also --all-positions. Steps in replay.sh completed individually. Native Git projections 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b and d6036f206787580a4b0f6d8548b43e1579589ecf matched cached C hashes in both versions. Output directory example compiled and ran and manifest checked. 238 Python tests passed. Scoped configured check passed formatting only, host lockfile warning, no Rust tests or Clippy.

SPELLING_COMPILE.md details the proof and executable contract. Same model as proof426. Combine exact local negative probe optimization, subset polynomial dominance with safe effort cutoff and interned [dictionary automaton](https://aclanthology.org/J00-1002/) programs. Strict tie priority and bounds address Sol review. Each toggle updates one local index per candidate via XOR. All 2^642 presence sets supported for fixed newer lexical counts. No binding, compilation of user code or latency claim.

Without elimination 3338 positions, 73113 entries, 3085615 table bytes, 62932 state bytes. Conservative pruning 741 positions, 29476 entries, **917797 table bytes and 19216 state bytes**, maximum 53 class updates per toggle. Above the common 8738866 class visits charge 1154777 polynomial term visits and 37168 comparisons. Each compiled program agrees on 415013 native replay cases against independent scalar choice. Native452 private prototype spends more proof effort reaching 785111 bytes. Next test how often the exact optima actually improve on receding two-step lookahead.

Evidence 466b0932e2ad78d922db1dd233936af663a9605a8f78c1d0d9f74661814148b8.
