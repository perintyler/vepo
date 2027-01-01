# Independent changes admit byte-optimal compilation

`compile_blob` accepts a sequence of literal byte strings (one-tuples)
and named choices (unsigned 32-bit integer, zero bytes, one bytes).
Each input name occurs once. The result minimizes complete encoded size
over **all** flat encodings of the same function from bits to bytes.
The output may repeat names. Intermediate stages and reads have no
effects. `encode` also accepts repeated names directly. `render`
resolves the blob given the set of enabled names.

## RBN1

Start with ASCII RBN1 and a big-endian unsigned 32-bit decision count.
For each test in order write four big-endian unsigned 32-bit integers
giving name, preceding literal length, zero-arm length, one-arm length.
After the table, for each test write the corresponding literal, zero and
one bytes in order. All remaining bytes are a final literal. The caller
supplies the exact extent below 2^32 bytes. There is no integrity check.
Only the table and extents are validated by consuming the decoder. The
input encoding must fit. A limit on matching windows bounds compilation,
raising OverflowError when exceeded. This is a research codec.

## Why independent optimization is globally exact

Use positive token weights and a nonnegative price per test of a name.
No header charge for literals. Fix a reference assignment. Subtract
the emitted weight on that assignment from the objective. The remaining
premium is a sum by name, comprising its test charges and the weight
stored in all unselected arms. Fixing other names leaves exactly this
name's premium. For each name the target projection is its original
choice surrounded by common context. That context does not affect
minimum premium, even for arbitrary finite choice domains.

To peel a common last letter c in a one-name plan, merge adjacent tests
by concatenating corresponding arms. If the plan ends in literal text,
delete the last letter. If its final test has every arm nonempty, delete
the terminal c in every arm. Otherwise a preceding literal ends in c
because some arm is empty. Remove this c and rotate the last c of each
nonempty arm to its front. This maintains the required shortened words,
never increasing unselected storage or tests. Repeat and reverse for
prefixes. Conversely one may always add context as literals. Thus each
name independently provides a lower bound and concatenating local optima
attains their sum. The construction works simultaneously under individual
read caps. The implementation handles binary decisions.

## Byte solver

Peel common ends. If different, the remaining pair starts and ends
with a test in any optimal alignment with empty stages removed. Relative
to one whole test each internal literal block of length d saves d−16.
Merge away nonpositive blocks. Each retained block scores one per
17-byte window. Find a maximum score chain of matching windows,
continuing one step along a diagonal or starting after a previously
completed block on both axes. A prefix-maximum Fenwick tree accumulates
endpoints after a delay of 17 rows. A predecessor on the previous
diagonal covers continuation. This modifies the sparse recurrence of
[LCSk++](https://arxiv.org/abs/1407.2407) to charge each new block.

For N input bytes including descriptors and r matching 17-byte window
pairs after peeling, expected O(N + r log(N+2)) work and O(N+r)
space with hash indexing. Highly repeated strings can make r quadratic.
Empty arms, binary data and non-UTF8 outputs are allowed. No optimality
claim for compressed blobs, dictionaries, arbitrary control flow or
linked inputs outside the independent-region promise.
