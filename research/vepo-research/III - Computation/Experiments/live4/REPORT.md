# A tight validation count when earlier inputs must stay live

The previous native candidate 6a3c5081fcfa93e34f9252d47fd4936c0572af87f32ede47204318f5ec9e6f2b borrows one successful target at a time. This model asks how much the entire mandatory set can witness. The source implementation and synthetic evidence are independent of that executable. Manifest evidence.sha has SHA-256 6f00e5a0a8073362707376ab6f1c86c859c6728fb58971f2fb249d56b0e71461.

## Model and theorem

A target projects files in order. Projection can fail independently at every step. The validator consumes exact raw bytes, sees a fixed recipe and can reject the input. Use a key comprising the file ordinal, grammar and entire byte string, with known lengths. For a fixed closed request, an ordinal determines the path. Ignore mode only in this validation and preserve it on each occurrence. Admit reusable positive evidence solely from complete successfully bound targets. Their lossless, immutable, randomly accessible payloads remain live until the end of the batch. Exclude compressed or normalized representations, prefetch, negative evidence and reuse of abandoned prefixes. This model charges a fresh validation whenever no authorized matching witness is live. It does not lower-bound arbitrary programs implementing a particular syntax language.

Let D count distinct file keys in completed targets. Let F count reached projected files of abandoned targets whose keys have no earlier completed witness. A missing file without returned bytes contributes no validation. An invalid byte string delivered to validation contributes one each time. **The attainable minimum number of fresh validations is D + F.** The first complete occurrence of every key requires a validation. Subsequent complete occurrences have earlier witnesses. Every abandoned occurrence counted by F must validate, and other abandoned occurrences can use live evidence. The order is essential for counting F.

For online identification, partition by ordinal, grammar and length. Use a compressed byte trie with leaves pointing to earlier retained files. Each branch stores a discriminating offset and one resident sample from its subtree. Before taking an outgoing edge, compare skipped positions with that sample. Stop at a mismatch. Consume the outgoing edge byte exactly once and continue at the next position. At a leaf compare through the last position. Induction on the descent shows every skipped prefix agrees, including on empty inputs. This is a specialization of radix path compression and lazy expansion in [Leis, Kemper and Neumann, section III](https://db.in.tum.de/~leis/papers/ART.pdf). The new element in this study is the admission condition for retained verification evidence.

A miss remembers its insertion location and the two discriminating bytes if a split is needed. One request per ordinal means these tentative insertions cannot alter each other's search paths. Commit them on success or drop them all on abort. There is no second traversal on commit. With K nonempty partitions there are D leaves and at most D−K internal nodes, since every internal node has at least two children. This is linear additional persistent metadata, including one edge label per non-root node. A target can need one pending descriptor per reached path even if D is zero. Neither the base source storage nor the current projection is included in the metadata bound. References to retained strings avoid copying complete file buffers into the index. Edge labels do store byte information.

Every query probes at most L fresh positions for an L-byte file before fallback. On a hit every position is required for exact representative identification on unrestricted fresh operands. If any position is skipped, change just that byte and keep the length. The algorithm cannot return the same representative correctly for both. This argument is conditional on no separate trusted equality proof. The independent reviewer pointed out that ordinary candidate selection followed by a fresh full comparison can reread even the sole byte in a length-one key. Here the branch discriminator itself establishes equality at that position.

## Evidence

Python 3.13.12, deterministic. Across 33,750 traces the index and last-success policy matched independent reads and complete symbolic results, including fresh modes, grammar-specific positions, failures and order. The synthetic validator checks NUL and UTF-8. Its diagnostic routine is not Tree-sitter. The read/validation oracle counts and equivalence assertions are separate from measured algorithm operations. The index counters include map probes but exclude Python's internal hashing and memory allocations. The max_pending column in the aggregate is a sum of per-trace maxima.

| Policy | Projected files | Fresh validations | Bytes validated | Fresh comparison probes | Retained operand probes |
|---|---:|---:|---:|---:|---:|
| Independent | 249750 | 249750 | 308250 | 0 | 0 |
| Last success | 249750 | 196950 | 249435 | 97957 | 97957 |
| Radix | 249750 | 171954 | 213093 | 135153 | 118749 |

The radix arm performed 266,154 dictionary lookups, constructed 171,954 insertion plans and admitted 126,430 leaves with 12,900 branches. Its validation savings relative to the last-success arm cost 37,196 extra fresh probes. There is no unconditional gain in total cost.

An independent Sol review predicted six validations on a trace with 12 acquisition attempts, 10 projected files, four completed keys and two abandoned misses. The trace matched. Eight alternating 4,096-byte files differing at the last byte cost two validations versus eight with last-success. Both inspected 28,672 fresh bytes. Eight unique late mismatches charged those same probes and saved zero validations. Eight identical prefixes followed by missing files also saved nothing. The implementation checks sample identity against the retained file objects.

Replay in this directory with the following commands.

    shasum -a 256 -c evidence.sha
    python3.13 -B live.py | diff - result.txt

The decisive follow-up is to challenge the same invariants against the actual Vepo binder, especially missing overlaid base objects, split insertion inside an existing compressed prefix and parser-state separation.
