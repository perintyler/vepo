# A working source optimizer with random access to distinct visible repairs

Private vfr-1219-possibility 7028e840fae08e286cd196477b3f4017b5a1df42a1cc1b1fed9c003ec5f8dafb from 947a63d5516d31927df996e07031ff4fdfc8ec8f5a0798a8a888636d82a00960, Slot 23 op 3784. Seven guarded additions. Named sync, full ID CLI and MCP reads, modes and disk bytes verified. Clean CLI and active MCP 2bb27f6 matched upstream 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c at comparison. No upgrade or publication.

## Result

Run python3.13 -B research/possibility/source_effects.py --unit --price 0 --rank 105553116266495 --compare on 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b → d6036f206787580a4b0f6d8548b43e1579589ecf. This chooses a single tied visible repair on the constructed input of packing710 1ba333a1ffa2b5d79b15a3491b733d9b09a752d842fa691473f1b5db5d200370. It charged 40 files, 54 occurrences, 54 physical switches. The original labelled byte bill is 17526. Source audit on 111 paths and 2726096 bytes had zero failed parses and zero hidden differences after inversion. The original length setting at --price 2 --rank 1 --compare produced (41,12113,55) with 111 paths and 2730651 bytes, likewise verified. Neither audit executes or builds mixed source.

The unit query returned 105553116266496 tied changes at the first price and 26388279066624 at the second. All seven real byte price points have exactly two changes each. Direct numeric solves agreed on both frontiers and all 14 byte identities. We did not expand or compare every unit answer. 63331869759897600 is the union under all positive priorities. Separate these counts from 102 residual states and 46896 scans, 27826 diagram operations and 13228 created nodes of which 740 survive, 775 states per pricing, 1 further witness state and extraction costs. Direct numeric optimization alone used 126 states and 71985 scans. No elapsed-time inference.

## Method and controls

See research/possibility/SOURCE_EFFECTS.md for proof, input contract, limits and commands. This combines [zero-suppressed families](https://www-alg.ist.hokudai.ac.jp/~thomas/TCSTR/tcstr_04_1/tcstr_04_1.pdf), [edge-valued diagrams](https://mpedram.com/Papers/kluwer_evbdd_chap.pdf) and [multiobjective evaluation](https://arxiv.org/abs/1802.08637) on projected physical pairs with positive occurrence priorities. Sol's tie challenge was adapted to a fixed visible input with hidden aliases. Conflating realizations and results would overcount. Six new test groups include 200 exhaustive small models, the shared-path failure case, zero and negative boundary tests on rank or weights, and 2^64 synthetic ties. The final schema check rejects repricing a permuted occurrence list.

All 391 Python tests passed. Scoped vepo check passed formatting only with host lockfile warning, no Rust tests. Saved high-rank output byte-identical to stage. Replay bash "$E/replay.sh" from the Slot with E here. Next turn this archive into a complete feasibility and conflict oracle under protected source ranges.

Evidence 97e738aed0b71e72de58edd7a247a1a70341be80e41023f3f7434e72cf711b25.
