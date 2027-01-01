# Exact first-probe selection with lazy invalidation

```sh
out=$(mktemp -d "$TMPDIR/lazy-index.XXXXXXXX")
python3.13 -B research/possibility/lazy_index.py --output "$out/artifact"
python3.13 -B -m unittest discover -s research/possibility -p test_lazy_index.py
```

Use the same prerequisites and projected files as [the score-maintaining index](FILE_INDEX.md). The optional output directory must be new. The generator writes `index.c` and `flags.json`. This variant selects the same first position and uses identical continuation logic, so the weighted number of input bytes read is optimal on the newer workload separately at every file assignment. It provides membership, first-position selection and file changes. It does not expose weighted scores.

```c
#include "index.c"

int example(void) {
    State state;
    init(&state);
    if (toggle(&state, 124)) return -1;
    const unsigned char word[] = "export_to_branch";
    return lookup(&state, word, sizeof(word) - 1) & 1;
}
```

The state starts at the older snapshot. Toggle by zero-based path index, returning zero on success and −1 for invalid indices. Supply any readable byte range for lookup. The result is twice the number of byte probes plus a membership bit. `selected` returns the zero-based first position or −1 for an empty dictionary at that length. Both lookup and position selection can **write the cache**. Use a separate state per independent caller or synchronize access.

## Exact invalidation

For each length form integer polynomials for all resident position costs in file-off bits. To test relevance of a file bit, search for an assignment of the others on which some i wins with the bit zero and some j beats i with it one. Encode a permitted tie by adding one before a strict positivity test. The search branches on remaining variables until coefficient intervals prove or disprove all required inequalities. A work cap raises an exception. A positive witness is checked by direct evaluation on both sides. This tests the canonical label even on empty dictionaries, which lookup bypasses with a separate physical guard.

Zeroing every irrelevant bit preserves the winner by sequential invariance. For each remaining monomial subtract the most frequent coefficient from every candidate, counting absent entries as zero. This preserves all comparisons and minimizes nonzero entries for that term. The generator bounds the absolute coefficient sum per candidate to ensure every intermediate result fits signed 32-bit arithmetic.

Only 52 lengths have multiple resident positions. Each uses at most 32 relevant file bits. Flipping a flag clears its entire set of affected cache entries with one 64-bit mask. A hit uses the cached local index. A miss gathers the relevant file bits, evaluates sparse products and caches the first minimizing position. The physical file mask, validity word and cache occupy 80 bytes on the tested arm64 ABI. Immutable array payload is 134672 bytes excluding code, alignment, stack, manifest and training.

## The cost of a miss

All schedules use the same 814 flips, two endpoint sweeps followed by 512 seed-513 file toggles. Requests here are synthetic position selections.

|Demand after flips|Misses|Product tests|Score additions|
|---|---:|---:|---:|
|One length every 64 flips|10|85|89|
|One length per flip|390|18845|13439|
|All lengths per flip|2396|197389|94585|

The eager program applies 26222 signed score updates in each schedule and also maintains product counters and scans resident scores. The lazy variant moves work onto demand. These operation types differ and give no timing result. The verifier exercises all 417 file-to-length witnesses, compares selected positions to the eager program, and checks membership, byte probes and candidate counts on 276672 inputs. For a smaller index under a different expected-cost objective, see [the observation-budget variant](BUDGET_INDEX.md).
