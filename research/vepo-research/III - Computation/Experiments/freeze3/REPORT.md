# Reusing validation from the preceding successful binding

Vepo syntax must keep its completed input vector alive through the end of binding. The current target can use the preceding successful saved target to validate freshly projected identical bytes. The only additional selection state is an index into that vector. This change adds no retained file payload beyond the existing storage obligation, even if the matching paths together exceed the earlier Git object cache budget. Per-occurrence metadata and allocation still have a cost.

Git base d6036f206787580a4b0f6d8548b43e1579589ecf, parent 4817878f8f63032005945591c2b874c0fe9d471fb8821b6ac4e63289b1ec678f, saved implementation 6a3c5081fcfa93e34f9252d47fd4936c0572af87f32ede47204318f5ec9e6f2b. The evidence.sha manifest has SHA-256 7df1626767fad7231a907d0fb84ebdbcf63de1e6ffafe890d583a11665bcbabe.

## Claim and proof

Fix the saved regular file validation and the existing parser contract within a single ordered batch. A candidate match requires a complete earlier saved input, the same path ordinal, name and grammar, and a new successful projection of a regular file. Delta hydration, conflict checks, commit and tree acquisition, namespace validation, rename processing, CAS reads, base drift checks and projection execute normally. On failure return the ordinary error. Every draft keeps the original document path, including token and block checks.

A file in a complete saved input has passed the flat constructor's NUL and UTF-8 tests, fits the Tree-sitter byte range, and has a frozen digest over a single contiguous unmodified string. Compare the new projected bytes to this whole chunk and verify EOF. Equality entails the same validation results, immutable content, chunk windows and digest. On mismatch give the newly acquired leaf to the original document code exactly once. Its validation order remains intact. On a hit share the immutable backing by cloning its reference, refresh both mode fields and allocate a fresh parse result slot. Earlier validated content remains live if a later input fails partway through binding. Discard the failed input, preserving the preceding complete candidate.

An independent Sol challenge found that sharing parser state before the existing batch pass can change parser-call counts in a synthetic same-digest bucket with unequal A and B, ordered A,B,B. The baseline compares both B values only to A. It invokes three parsers. Early aliasing of B would invoke two. The amendment preserves three distinct result slots before the existing sharing pass, and the injected-failure test verifies all three calls and path-specific messages. The experiment makes no assumption that digest equality suffices.

At a fixed ordinal with no binding failures, the number of freezes is the number of maximal consecutive equal-byte runs in the sequence of saved inputs. The first position must freeze and a change triggers another freeze. Identical successors share storage. Summing over ordinals proves the count. Failed targets can add validations for visited prefixes, without updating the retained candidate. A successful A,B,A alternation still costs three freezes. Without prior trusted equality evidence, equality at a hit requires all positions to be inspected on independent operands. The single prior reference cannot attain a global distinct-content bound in general.

The closest comparison is structural interning as in [Filliâtre and Conchon](https://usr.lmf.cnrs.fr/~jcf/ftp/publis/hash-consing2.pdf). This is a selective application to a mandatory retained vector with a whole-input admission condition. Sharing occurs only after the fallible source boundary, before ordinary parser interning. No global table or new language semantics are needed.

## Compatibility results

An offline Rust 1.100.1 compatibility run on macOS checked 110 saved paths against source.sha, passed 16 syntax tests and 3 reader tests, and filtered out 317. Git 2.54.0. Each row below compares a fresh singleton sequence to complete batch outputs, including diagnostics, order, identity, modes and unavailable errors. The instrumented control retains exact1 object sharing but does no early validation reuse. The production and control reader work structures are asserted equal. Parser calls are for the batch in both arms.

| Request | Source freezes before / after | Freeze bytes before / after | Comparisons / candidate bytes | Distinct nonempty backing pointers after | Batch parser calls |
|---|---:|---:|---:|---:|---:|
| Disjoint commits, 8 occurrences | 8 / 8 | 80 / 80 | 6 / 60 | 8 | 8 |
| Same Git context, 8 occurrences | 8 / 2 | 80 / 20 | 6 / 60 | 2 | 2 |
| Duplicate path and missing ID | 12 / 7 | 136 / 82 | 9 / 100 | 7 | 4 |
| Cross-grammar paths plus overlay | 12 / 5 | 128 / 56 | 9 / 95 | 5 | 5 |
| Missing later path in every valid ID | 4 / 4 | 40 / 40 | 0 / 0 | 0 | 0 |
| Mode, invalid text and restoration | 5 / 3 | 45 / 27 | 6 / 54 | 3 | 2 |

There were still eight distinct parse handles before coalescing in each eight-occurrence batch. The overlapping arm still performed 20 acquisitions, 5 Git hashes and 15 exact Git object comparisons. Compared with independent execution, the separate 8 to 2 parser reduction was already achieved by existing batch coalescing. Candidate bytes are offered lengths, not a measurement of bytes touched. The no-additional-payload claim is relative to exact1. Its bounded Git witness storage remains. Zero available rows can still incur validation and hashing. The experiment does not estimate elapsed-time or total-resource savings.

Warm base object loss beneath a whole-file overlay remained observable. Guarded and stale drafts, invalid UTF-8, NUL input, mixed modes and a missing ID retained their independent outcomes. The reviewer supplied a broader adversarial matrix. No coverage claim for every matrix combination, platform or storage layout.

## Replay

From a Slot materialized at the saved ID, run the following.

    cargo test --locked --offline --lib -p vepo-project syntax:: -- --nocapture
    cargo test --locked --offline --lib -p vepo-direct source::objects -- --nocapture
    vepo check 6a3c5081fcfa93e34f9252d47fd4936c0572af87f32ede47204318f5ec9e6f2b

In the experiment directory verify shasum -a 256 -c evidence.sha. Local Rust 1.93.1 formatting passed at freeze. Local configured checks remain queued for the assigned host window and will receive their own dated receipts. No pass claimed for that gate or CI. Remote scratch was verified absent.

The next decisive question concerns interleaved versions. Can the binder index every completed occurrence without copying text, including after a failed partial input, while inspecting each fresh offset at most once in witness search?
