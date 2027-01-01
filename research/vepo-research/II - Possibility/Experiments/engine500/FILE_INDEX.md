# One native index for 151 file switches

Generate a C11 spelling index for all whole-file choices in [the layout proof](SPELLING_LAYOUT.md). Starting at the older projection, each switch replaces a single complete projected Rust path by its newer version, including addition and removal. The index answers exact membership queries for the union of qualifying spellings. The guarantee is lexical. No build, type or module-resolution guarantee follows for a mixed source tree.

## Generate and check

From the assigned Slot, using Python 3.13, a C compiler and the pinned grammar archives described in [the independent spelling compiler](SPELLING_COMPILE.md), run

```sh
out=$(mktemp -d "$TMPDIR/file-index.XXXXXXXX")
python3.13 -B research/possibility/file_index.py --output "$out/artifact"
```

Omit `--output` to run the same proof, compilation and verification without keeping generated files. With an output path, use a new directory. The program writes `index.c` and `flags.json` after verification. The latter is an ordered array of paths. Index zero denotes the first path. Turning every switch on reaches the newer snapshot. Use a separate initialized state for each independently changing dictionary.

```c
#include "index.c"

int example(void) {
    State state;
    init(&state);
    if (toggle(&state, 0) != 0) return -1;
    const unsigned char word[] = "export_to_branch";
    int result = lookup(&state, word, sizeof(word) - 1);
    return result & 1;
}
```

The input must be readable for the supplied length. Embedded zeros are allowed. The return value is twice the number of input byte probes plus the membership bit. An empty length returns zero. `selected` returns its zero-based first position or -1 when empty. `weighted` returns the aggregate probe count for that length on the fixed newer lexical workload. `toggle` returns zero or -1 for an invalid flag. `touches` performs a toggle and returns the number of score deltas applied, or -1 for an invalid flag.

## What the proof covers

The generator recomputes a minimum-entry exact menu. On every file assignment it chooses an optimal resident position for each length, allowing any optimal tie when constructing the menu. It minimizes weighted single-byte probes subject to exact membership on arbitrary byte inputs. It then minimizes the immutable array payload **over all file polarities for those fixed menus and this encoding**. The optimum includes 34476 incidence bytes and 111758 other bytes, counting the final fan endpoint in the latter. Inclusion-maximal products force the two-byte fields and the generator checks attainment. The widths of the other tables follow from the physical file order, workload, uncomplemented class masks and fixed menu. In particular, the initial score is evaluated on all-old files regardless of polarity.

|Polarity|Immutable bytes|Most signed updates on one toggle|
|---|---:|---:|
|All old|187302|1209|
|All new|150372|510|
|Optimized|146234|449|

The peak occurs with all logical coordinates true. Physical provider guards are shared between lengths and words. A word remains enabled when any provider supplies it. Complemented coordinates affect only score maintenance. Even during an empty interval, maintain all latent position scores. Before a query, scan the length's resident positions to select the cheapest one. The index filters the first byte's candidate list by physical guards, then filters the survivors at every probe. The decision graph stores choices only while sampled negatives and candidate keys both survive. On reaching a missing continuation, remaining candidates imply the sampled negatives are exhausted. Scan the unread positions in ascending order until the candidates disappear or the word has been checked completely.

Mutable state measured 3204 bytes on arm64 with Apple clang 16. The immutable total excludes generated code, alignment, stack scratch, the external path list and training storage. Candidate filtering and score comparisons are extra operations. These results make no speed claim.

The native verifier checks direct file unions and costs along both endpoint sweeps, seeded transitions and a worst-update witness, then replays that mask from scratch in a different order. On the pinned input it checks 211175 lookups including out-of-profile strings, 34800 length scores and 2800 individual position scores. These finite checks complement the all-assignment argument. Use `python3.13 -B -m unittest discover -s research/possibility -p test_file_index.py` for small cases.
