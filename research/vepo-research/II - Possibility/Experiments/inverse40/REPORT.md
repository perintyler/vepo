# Recover every hunk switch with one byte or length probe

For the line alignment used in research/possibility/line_edits.py under CPython 3.13.12, every raw edit vector yields a distinct byte map. The new decoder.py verifies a sufficient condition directly from the emitted alternatives. After linear preprocessing of the aligned records, a known member needs just one byte or remaining-length observation per hunk plus path access. A second method strictly validates membership. A successful sparse read cannot certify freshness, full contents or historical provenance.

## Why every generated boundary works

Use the pinned [CPython matcher](https://github.com/python/cpython/blob/v3.13.12/Lib/difflib.py) without an explicit junk predicate. Each rectangle finds a longest equal contiguous seed avoiding globally popular records, preferring earliest first input start then earliest second start. Extend maximally on both sides across equal records including popular ones. With no seed, begin at the two lower bounds and extend. The proof works with the automatic popularity heuristic disabled as well. Matcher routine digests in matcher.txt. Compare the [documented tie rule](https://docs.python.org/3.13/library/difflib.html#difflib.SequenceMatcher.find_longest_match).

Let U,V be the two intervening alternatives and M the next matched region. Let C be its first constituent before the merging of adjacent matches. The lower boundaries of C's search rectangle are the input starts or the ends of earlier ancestor matches, so each is at or before the respective start of the gap. A match extended from an empty seed starts at those two lower bounds, precluding a preceding difference.

Suppose U is shorter and UM is a prefix of VM in records. Then the C copy in the first input aligns with another copy in the second earlier by exactly the length difference, still within the search rectangle. The original eligible seed within C gives a seed of equal length at that earlier second start. This contradicts the tie rule. If V is shorter the first start improves instead. Equal lengths with prefix comparability would give U=V, contradicting maximal left extension for a nonempty gap. At the terminal suffix a nonempty equal residual would itself yield a match. If the gap is followed by a later edit, all records in M are LF terminated. Hence record prefix incomparability gives a byte mismatch before either candidate ends. At the final choice different remaining lengths suffice when one byte sequence is a prefix.

The first differing edit between histories therefore determines a mismatching byte or final length, proving injectivity. Fresh Sol gap_proof independently derived the same argument, including first-constituent handling. A different tie rule can ruin it. Align the sole line of one file to the middle of three identical lines. Selecting just the initial insertion or just the final insertion gives the same two lines.

## Implementation and evidence

Decode left to right. Fuse each following constant gap into the two alternatives. Remember the first mismatching byte offset, or EOF for a final proper prefix. Having selected a branch advance by its stored length. The strict method also checks all data, paths and lengths. No language union, solver queries or candidate materialization needed for inversion. The preprocessing explicitly checks the byte property and rejects uncertified inputs rather than relying on a version string. One can compose strict inversion with engine36's rank encoder when both refer to the same raw coordinates.

|Git pair|Paths including unchanged|Choices|Byte probes|Length probes|Compared prefix positions at construction|Maximum|
|---|---:|---:|---:|---:|---:|---:|
|02|195|1390|1275|115|24392|713|
|15|88|678|646|32|12252|162|
|30|94|457|439|18|9081|162|

02 is 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b → d6036f206787580a4b0f6d8548b43e1579589ecf. 15 is 551a7f51a598cfb1e99f026dfd95590e8cd4e543 → 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857. 30 is d6a66552d3a40af452bba197cec284890bd8ccb9 → 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b. Inputs total 8,961,490, 5,995,938 and 6,940,019 old plus new bytes on these overlapping pairs. The setup also reads and copies entire alternatives and gaps and depends on the prior hunk discovery cost. In ambiguity38 the general deterministic comparator used 125,477, 81,146 and 69,624 states plus cached unions. Sparse queries owe a membership promise. A single unchecked byte could refute an arbitrary candidate so worst-case validation still needs full access. No latency or parsing claims.

For each pair recover the two endpoints, alternating selection and positive-gain mask. A trailing byte mutation in each frame was rejected by strict validation. 79,666 small sequence pairs from complete binary words to length seven and ternary to length four, 349,852 masks. Another 200 trials around the popularity boundary with three members each, seed 4001. Four tests include malformed blocks, absent paths, unterminated records and a long repetitive gap. The documentation example and all 40 direct tests passed. Pilot and saved-byte regression agreed.

## Replay

Private Delta c63bd0f96402f44f097d2408049f20586cf653be44e3478851230d9e20bedca6 from f6a1211e457293b255151e09c28bba97458ffa3e70e945b31b4db8218de87ae1, Git base d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6. Guarded batch op 3143 and explicit Slot sync, CLI and MCP bytes plus nonexecutable modes verified for all three additions. Scoped configured check via CHECK_CHANGED_FILES from changed.txt with single workers passed formatting only, host lock advisory, no Rust tests or Clippy. Costs of inference unknown. Evidence manifest f8b6e597027dd24c67cd48b7dea0f9d6192133b9177096357183661a486507be.

From the assigned Slot run bash "$HOME/repos/vepo-research/II - Possibility/Experiments/inverse40/replay.sh" with adjacent frozen controls and optionally obligations11 then search14 caches. Shell syntax checked and commands executed separately.

Next recover useful edits when the observed file is outside the exact family. How close can the nearest legal recombination come to reconstructing an intermediate revision?
