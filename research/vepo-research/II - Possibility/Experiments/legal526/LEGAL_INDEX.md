# Exact byte programs for constrained whole-file mixtures

Generate a C11 spelling index over 96,018,288,871,424 mixtures of the two pinned Rust projections in [the whole-file index](FILE_INDEX.md). Both the function spellings and their lexical query counts change with the files. A mixture must satisfy the lexical and attachment constraints of [the migration observer](VISIT_PROOF.md) with all choices within each file tied together. Admission gives no compilation or binding guarantee. File batches here have no width constraint.

Use the same Python 3.13, C compiler, local projections and pinned grammar archives as the whole-file index. From the assigned Slot run

```sh
out=$(mktemp -d "$TMPDIR/legal-index.XXXXXXXX")
python3.13 -B research/possibility/legal_index.py --output "$out/artifact"
python3.13 -B -m unittest discover -s research/possibility -p test_legal_index.py
```

Omit `--output` to run the proof without retaining the generated source. Otherwise supply a new directory. The program writes `flags.json` and `index.c` after verification.

```c
#include "index.c"

int example(void) {
    State state;
    unsigned char mask[19] = {0};
    if (configure(&state, mask)) return -1;
    const unsigned char word[] = "export_to_branch";
    return lookup(&state, word, sizeof(word) - 1) & 1;
}
```

Bit `i % 8` in byte `i / 8` selects the newer version of path `i` in the zero-based manifest. Leave bit 151 clear. Supply the complete mask. Configuration returns zero on success or −1 on rejection, leaving state untouched on rejection. Only query a successfully configured state. Multiple readers can share a state while configuration is unchanged. Pass a readable byte range of the supplied length, including arbitrary bytes. The result is twice the number of byte probes plus the membership bit. Empty dictionaries cost zero.

## Why every admitted choice attains its own minimum

1. Identify equivalent file flags by closing implications and contracting strongly connected components until stable. Split on a literal of a shortest residual clause. Satisfied clauses vanish, false literals are removed, and empty clauses reject that branch. The 55 representatives have 41 disjoint legal faces. Each face denotes fixed choices and all combinations of its free coordinates.
2. Within a length, resolve provider literals on each face and split only the remaining relevant coordinates. Group by exact keyset. A decision DAG routes to one of 985 length and dictionary pairs. Every face is checked down both branches of every free test.
3. Query multiplicities are nonnegative affine functions of the flags. A zero sum over a dictionary therefore means zero in every matching mixture. Every positive query must check every position since an unread byte could be changed to 255. For the negative samples, optimize on pairs of compatible keys and compatible negatives. Reading a constant position that leaves both sets unchanged cannot help. Every other probe reduces at least one set. Keep affine costs and backpointers, discarding a policy only when one other policy is no worse throughout the dictionary. Compare a difference by maximizing it on each face using coefficient signs.
4. With no sampled negatives left, split on varying key positions until one key remains and compare all its unread bytes. Missing branches reject. Validate every root structurally and reconstruct its cost vector by traversal. Identical complete subtrees can share storage because the runtime carries the mask of tested positions.
5. Only eleven contexts have multiple surviving policies. Compile strict loss predicates into ordered decision diagrams. Project out all but fifteen flags by existential quantification. A program index is safe at an observation if no compatible file choice in any applicable context of that length makes the index lose. The generator checks that the safe sets cover all observations. One of twelve messages carries a binary index at length 7, a ternary index at 10 and a binary index at 11. Each context uses its own programs. This fixed choice of flags is specific to the two revisions.

## Counts and scope

The compiler checks 32,768 message inputs, 11,820 context and message combinations, 15,539 face corners, 48,145 native per-program traces, 208,690 direct union lookups and 6,232 mask mutations. The array payload is 108,762 bytes and the state occupies 180 bytes on the tested arm64 ABI. These counts exclude code, alignment, stack, manifest and training. The [lazy index](LAZY_INDEX.md) supports all file combinations and targets a fixed workload.

Summing the exact minimum over all admitted workloads gives 25,677,753,369,316,887,552 byte probes. The best single program per length and dictionary sums to 25,678,331,680,329,894,912. For each face the integration splits only when another program can strictly beat the best fixed one. These are query-byte counts with known length. They exclude configuration, program selection, memory traffic and wall time. Wider provider scopes, large Pareto fronts and many independent advice bits can each cause exponential growth. Resource caps abort the generator on excess.
