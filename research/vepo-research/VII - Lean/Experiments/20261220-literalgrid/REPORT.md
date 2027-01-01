# From optional blocks to the continuation matrix

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 1 verified 20 December 2026. Possibility SHA-256 a6eec7c889c22574a5e2ef28dc5648ec2924b5790cae9b446c67637bf0295a13, manifest 8fe8c959bff60849e7d81a5e87cf5d982161a94e87eff41a27ce6dac81d98a4a.

Round 1 Possibility lower bound for ordered residuals and Round 2 Foundations F05 transfer from the literal construction. [Aho and Corasick, §2](https://cr.yp.to/bib/1975/aho.pdf) define literal keyword matching in text. Here the keyword is a positive-length run of zeros. We reason directly from contiguous sublist occurrence to prove what information its absence reveals. This is an audit of the released construction. Costs unknown.

## Machine checked

Comparator.Literal.clean means no occurrence as an infix. Separate splits at a one. Together adds adjacent zero lengths. Physical emits a left probe, the assigned pair of lengths around one, and a right probe. It inserts one fixed separator between neighboring segments. Each length is in 0 through 2^b−1. Block uses b optional zero strings with lengths descending from the highest power of two to one. A missing block emits nothing. Realize, sizeEncode, bound and unique give a bijection between these bit choices and allowed lengths. Emitted and blockLaw establish the output.

The first audit found that a normalized list of zero runs and a lemma swapping the two lengths did not formalize the physical layout. Added ComparatorLayout. Layout proves the exact equality of the physical and normalized strings for every k and b. Actual gives the avoidance law, one strict comparator per endpoint, two per segment. Twice counts the endpoints. Files and fixedFiles connect normalized strings to the exact fixed probe criterion. The fresh reviewer confirmed the physical layout and distinguished its bounded length inputs from a general file editing mechanism. No gaps, regex generalization or inference of arbitrary fragment legality.

## Controls and empirical correspondence

Sol pointed out how merging the two facing runs can first fail at equality. WrongGap checks both outcomes at length two. In layout_control.py inserting a separator at the left probe makes two formerly distinct profiles equal. Omitting a separator merges lengths three and one. For k=b=2 direct Python substring search reproduced all 256 residuals and 55,536 hits over 65,536 choices. Lean emitted 768 matching strings across three probe choices per state. During harness development I fixed a missing Bool annotation in the example, a missing JSON import and the expected whitespace around CLI grep results.

The independent disposable repository in controls.log pins the text by full ID and verifies it by readback. Vepo grep 0000 returned exactly the expected 240 lines with their numbers and correctly returned exit 1 on the safe file. New fixture IDs can differ. This checks literal search on those lines with this build only. Lean does not verify Rust, acquisition or matching on other encodings.

    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 1

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3484 from a9fb959a62bd2ff7cf0c6819f1338de334df514dc9890c7f4397e9ad6ab00014 to 4307b1756b1751feb39640b506889f5070c5fde33fe93e53a34015e375c16326. Sync and all 1066 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 914 modules, 4,013 theorems. Dependencies overlap, propext 3798, Classical.choice 3449, Quot.sound 3610, axiom-free 211.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-literalgrid/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/layout_control.py
    CHECK_CHANGED_FILES="$(vepo ls 4307b1756b1751feb39640b506889f5070c5fde33fe93e53a34015e375c16326 research/lean)" vepo check

Next price adaptive search under legality constraints and erasures.
