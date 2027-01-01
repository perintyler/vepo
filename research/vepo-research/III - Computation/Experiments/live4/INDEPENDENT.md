# Independent review of the live batch bounds

2026-12-19 08:08:55 UTC. Effort unknown.

The bound holds when a class is a projected **file occurrence's validation key**: its ordinal in the target, its grammar, and its exact input bytes. Count distinct keys across completed targets. Counting distinct whole targets instead gives a falsifier with one target: a successful target with two nonempty files at different ordinals requires two file validations with an initially empty index.

## Conditions for the validation count

Process targets in batch order and project each path independently, including paths whose bytes eventually match a witness. An index hit requires a witness from an earlier complete saved target. A hit may replace validation only when validation is deterministic for that key. Path-specific checks, projection failures, and context that is absent from the key still need their ordinary handling. The immutable retained source must support equality with the original validation bytes. If source retention strips a BOM, normalizes text, or replaces malformed encodings, equality on the resulting text alone does not certify equality on raw bytes. A demonstrably lossless representation with suitable byte access satisfies this condition.

Publish a target's newly discovered keys only after the whole target succeeds. On failure stop at the first bad path and admit none of that target's results. A missing path has no bytes to send to validation. An invalid projected file that fails in the validator contributes a call if reached on a miss. Repeated bytes at distinct ordinals constitute distinct keys and repeated misses in abandoned targets cost separate calls, even when the same key eventually appears in a complete target.

For each class represented in at least one complete target, the first complete occurrence misses: any earlier hit witness would contradict its being first, and each ordinal occurs only once within a target. Later complete occurrences hit. In an abandoned target, a reached occurrence with validator input incurs one call exactly when it misses the index of earlier completed targets. Summing gives D plus the number of such abandoned misses. This is the count for the stated committed-witness rule and an initially empty index. A negative cache or a cache of abandoned successes changes the witness rule and therefore the count.

## Probe and storage bounds

Partition by ordinal, grammar, and byte length. Within each partition use a path-compressed radix tree. A leaf references one retained source. A branch stores the next discriminating byte offset, a reference to a retained representative of its subtree, and outgoing byte edges. Compare each skipped interval with the representative before reading the discriminating byte. All members of that subtree agree in the skipped interval. On a branch, select the child using the byte just read and advance past that offset. At a leaf compare the remaining suffix. Stop on a mismatch, an absent edge, or an absent partition. This visits fresh offsets in strictly increasing order and reads each at most once prior to fallback validation. It also establishes exact equality on a hit, including when the partition contains a single leaf. The byte length is assumed available without scanning and byte access on both sources must be available without rereading fresh bytes. Bounds on projection work and validator reads are separate.

On admission, insert by splitting at the first skipped-interval mismatch or by adding the missing edge. Admissions can replay the insertion against retained source references once the target completes. Such reads are of retained sources after validation and are outside the before-fallback probe bound. Empty inputs can hit with zero byte probes, and a previously unseen length can miss with zero byte probes. Length partitioning eliminates prefix/terminator cases. An alternative that uses a logical end marker must obtain it from length or EOF state rather than charging a fresh-byte read at offset L.

A compressed tree with d leaves has at most d−1 internal branch nodes because each has at least two children. It has O(d) edges. Partition records, offsets, and source references fit in O(D) machine words across all partitions, assuming indices and references fit in a word and namespace keys have constant-size handles. No source text is copied into the index. The bound covers additional persistent index metadata. It excludes the stipulated retention of completed targets, which can grow even if D stays fixed, and storage already required to project and bind the current target. A separate journal of every projected path or every matching target would require its own bound. This construction does not require such a journal beyond the bound target's own ordered sources.

A discrimination-only traversal followed by an ordinary whole-string comparison has no such probe guarantee. A one-byte partition with witnesses a and b needs to read byte zero to discriminate. A fresh c is rejected immediately if there is no corresponding edge, but a binary discriminator that routes c to a candidate and rereads byte zero to reject it uses two probes before fallback on a length-one string. Even without fallback, the same two-stage design can reread byte zero on a hit. The skipped-interval construction consumes the branch byte as part of the equality check and needs no probe log.

## Adversarial trace

All paths are independently projected, all projected strings are valid in one grammar, and each row denotes a new target with fresh paths. The two positions are ordinals 0 and 1. A missing second path aborts the target.

| Target | Ordinal 0 | Ordinal 1 | Outcome | Validator calls |
| --- | --- | --- | --- | ---: |
| 1 | a | aa | Completes. Admits both keys. | 2 |
| 2 | ab | missing | Abandons. Admits no keys. | 1 |
| 3 | ab | missing | Abandons. Ordinal 0 is still novel. | 1 |
| 4 | ab | aa | Completes. Admits only the ordinal 0 key. | 1 |
| 5 | aa | aa | Completes. Admits the ordinal 0 key. | 1 |
| 6 | ab | aa | Completes. Both keys hit. | 0 |

Expected totals are 12 projection attempts, 10 successful projections, 4 completed-file classes, 2 abandoned misses, and 6 validator calls. The three distinct completed whole-target tuples would predict 5 calls if used in place of file classes. In target 5 the ordinal 0 projection has no witness from the length-one prefix a and cannot borrow the ordinal 1 witness aa. Its length-two partition contains ab. Comparing offset 0 matches and offset 1 rejects, using exactly two fresh-byte probes before fallback.
