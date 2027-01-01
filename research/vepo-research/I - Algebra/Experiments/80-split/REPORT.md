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

## Scope, challengers and limits

This changes 79's general free-header case to independent per-name optimization. It eliminates the need for any boundary coordination. Our initial binary proof aligned the first matched token to the common first letter if the initial match touched either axis, spending the saved gap after it if necessary. If both coordinates were positive the common first letter can simply be inserted as a match. Sol peel independently supplied the reference-assignment and rotation proof above, which handles unequal finite arities. Unlike [VCDIFF](https://www.rfc-editor.org/rfc/rfc3284) there is no source dictionary or COPY command. The trade studies compare different encodings within the stated grammar, with conventional compression separately. We make no claim of format superiority across codecs.

**Why one-private-name regions matter.** Use a single two-name region with words empty, abbba, baa, abababba on zero, x, y, both. Its empty baseline forces only positive one-arm stages, so the singleton words must be shuffled in runs to give the final word. The minimum is five runs as in 79 and by unrestricted search below. The price beyond file header is 88. Prepending a literal a to all four outputs permits x[ε,aab] y[ε,aba] x[ε,bb] followed by fixed a. Total 57, versus 89 for separate optima. Sol peel also found a strict counterexample with two nonconstant regions and name-dependent prices (peel.md).

## Replay

Guarded op 3224 from 8094fa25134ae959b0da54e7471d14b5541ed5af4f57ee6c1e440bea53a47ee0 to 74e131a99b581e63292bf72121a7b8b019f1d48aeb2425fe4c17fd7892303802. CLI MCP clean 2bb27f6. Sync confirmed, 161 retained and three added files audited for bytes and executable modes, saved MCP digests verified. Scoped vepo check ran formatting only with lockfile advisory, direct Python 3.13 suite passed 95 tests including malformed descriptor, dense cap, overlap and exact threshold controls. As in 79 use saved research/delta-algebra first on provider PYTHONPATH. python3.13 -B -P on oracle.py and panel.py matched the original outputs byte for byte.

* All 729 triples of empty or one binary byte arms plus 1,000 random triples seed 800 matched 75's unrestricted internal solver with zero literal price, including all outputs. The sparse alignment matched dense recurrence on 11,907 cases (63² pairs at three smaller test sizes) and 2,000 deliberate longer overlaps at 16. This exercised 29,913 window pairs versus 6,520,524 dense cells. Different operations. The solver independently reproduced the two-name region costs above.
* Git at d6036f206787580a4b0f6d8548b43e1579589ecf, same 71 cases and bindings as 75, 79 and 77 respectively for one name, thirds and one per proposed edit. 1,591 provider blob reads, 48,886,358 bytes. Candidate bytes 1,999,775 and 399,992 line alignment cells. Evaluated the same bit functions under four encodings. Raw stores a whole pair per region, with singleton fixed text already separate for independent gaps. Line keeps 50's line-level alternatives and anchors. Trim only extracts boundary bytes from raw. Best uses the optimal byte solver. Physical encoded bytes including headers below. zlib 1.2.12 default on each complete file separately.

|Binding|Raw|Line|Trim|Best|Line reads|Best reads|Line zlib|Best zlib|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|One|463206|274315|288635|256987|187|291|115749|115018|
|Thirds|465478|274315|273959|257164|187|284|115803|115079|
|Independent|274315|274315|261850|258840|187|279|116065|115500|

Best beat Line in 65 of 71 files for each policy. No abstentions. One name visited 111,730 equal windows vs 9,267,845 equal individual byte pairs in the peeled cores. Thirds used 53,188 vs 2,807,146. Independent used 8,779 vs 277,270. Render comparisons against all other formats covered all settings through nine names, otherwise empty, full and each singleton. Also checked output name order and subset. For two plans ordered on the same names, equality on baseline and singletons suffices. Collapse each run to one pair, then a selected change acts on the baseline by inserting its conjugated group difference at the left, conjugating by the preceding baseline prefix. Multiplying these differences in name order and then the baseline gives the output. Thus 463 explicit comparisons cover 4,588,932 independent settings by this argument. This is a count of possible checks avoided, no claim that a baseline system always ran them.

Storage gains after zlib were small and read counts rose. Next price decision reads with an actual cap and measure the tradeoff. No human or deployed verification savings measured. Vepo usage at checkpoint 217 MCP and 8,375 CLI commands with no new failure, highest volume remains checking exact retained bytes.

Evidence manifest SHA-256 485ee86b0fe10d706c86b80cf5a2f35d59a899e1f0eae09b7110eaebf703cb8a.
