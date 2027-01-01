# Relational evaluation of complete positive scanner proofs

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same trusted traces and cylinder211 stopping-prefix assumptions. Evaluate the exact leaf215 evidence predicate on an immutable registry using bitmaps. [DBToaster](https://arxiv.org/pdf/1207.0137) materializes intermediate relations to maintain query results under changes. Here the changing relations are scanner leaves and invocation requirements with an immutable domain of byte strings. No scanner table is needed.

## Identity

Let obligation h=(q,p,u) specify state, starting offset and complete normalized relative return, including inclusive stop distance d. An observed raw leaf (q,s,v) where v normalizes to u has |s|=d+1, counting EOF once. For every registered target form the bit mask

    cover(h) = OR over these s of AND over j<|s| of column[p+j,s[j]].

Each bit of the inner conjunction is true exactly when that same row matches the full inspected prefix. No independent substitutions. At fixed state the stopped prefixes are prefix-free and have consistent raw returns. Therefore the disjunction is exactly successful trie lookup and return comparison. Intersect these masks over all requirements of one ordered authentic template. Deduplicate identical clauses by idempotence. This evaluates the template predicate without changing which full template proves a row. Do not mix positions across competing templates. If its complete inspected interval is invariant and the pivot's corresponding leaf is installed, the obligation holds on every row. Sol emphasized both conditions. A finite Boolean Lean target is this distributive identity with the constant-interval side condition.

Maintain two indexes by (q,u), from obligations to their aligned offsets and from leaves to observed slices. For additions on either side process each new pair once on the second arrival. Cache substring masks by exact (p,s), independent of q. Revisiting a template intersects its varying clauses. Total pair work is the sum of count products per join key. Substring work scans each distinct slice and intersects only varying columns, stopping on empty masks. Each dense mask costs up to ceil(N/word size) words, and byte equality and hashing are additional work. All bounds concern a fixed domain. Rebuild on recipe, registration or evidence withdrawal. The implementation trusts authenticated leaf consistency and complete templates. A missing-evidence control rebuilds with no constant shortcut.

## Frozen replay

Python 3.13.12, test.py all beside split206 and leaf215. Differential comparison after every acquired tape with the independent scalar reader, a cached-slice comparator and a fresh reconstruction. The slice control shares the installed leaf relation. All 12888 template-row trials agree. Registration rejects length, LF and NUL violations. No execution-time claims.

On 64 mixed edits and pivots 1,2,4,5, all-template coverage grows 16,32,48,64. Full scalar enumeration uses 83168 lookup bytes. The short-circuit live client in leaf215 used 36608 for its narrower service task. Slice memoization here checks 29424 ranges, copying 18464 target bytes. The join registers 8000 positions, adds 896 variable byte contributions and reads 1374 seed bytes. Of 430 within-template distinct requirements 364 are invariant. 40 joined pairs use 25 cached slices with 70 inspected bytes, 43 variable intersections and 158 template mask meets. Reversing pivots changes intermediate work but preserves the final answers. Removing one common raw leaf blocks every full template. Eight dissimilar singleton documents still need eight pivots. The 1028-row lookahead control includes edits at and immediately after stopping cursors. Only the original 64 pass. It costs 128500 build positions and 106912 variable contributions, 449 inspected slice bytes and 1046 meets. These counts omit allocation and interpreter overhead.

Next test a compact observer protocol that sends only sufficient evidence for a registered scope and compare lossless compression, accounting for the cost of computing it.
Evidence manifest SHA-256 9e50e78c10b79eb8bb7ac61b33607ec97b4e64cfb371a368c29c19c4e1a900f5.
