# Stopping-prefix dictionaries for shifted scanner invocations

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Fixed generated table and same frozen NUL-free ASCII inputs and tapes as split206 and live210. [Reps](https://research.cs.wisc.edu/wpis/papers/toplas98b.pdf) tabulates scanner work to avoid repeated maximal-munch backtracking. Here the object is a completed call transferred across documents, offsets and parser traces. We count dictionary and matching work separately.

## Cylinder lemma

Fix the complete scanner entry state q, encoding main versus keyword. Consume a byte on each continuation except stationary EOF. Read the source suffix through the inspected byte at the actual stopping cursor inclusive. Use a distinct EOF symbol once if reached. Record token start, present mark or missing sentinel and cursor relative to entry, together with the raw symbol, success and failed main character.

Any matching prefix from that same state takes exactly the same transitions by induction. Preserve last skip and last mark relative to entry, including absent values. Every EOF continuation sees the same EOF, so multiple stationary steps need just one input symbol. Therefore relative return is identical. Stopping prefixes are prefix-free per state because a longer one would already have terminated. They need not be minimal certificates of one particular output, as Sol stressed. Only normalize symbols for comparing guard predicates. These transfer rules assume the locked pure generated machine. They exclude absolute-position effects, mutable external state and cross-recipe reuse.

For a hidden deterministic prefix transducer, suppose every leaf has an independently variable opaque requested payload even when the stopping partition and prior seeds are fixed. One oracle call on a word discloses its stopping prefix and payload. The exact minimum fresh calls for mandatory returns equals distinct reached leaves without seeds. Store observed leaves in a trie, descend until terminal or missing edge, and on a miss buy that call. Conversely an unobserved reached leaf admits indistinguishable completions with different payloads. This lower bound excludes the additional structure of actual scanner tables. Their known transitions permit other algorithms.

## Indexed alternative

Concatenate registered records with a NUL boundary byte. Suffixes sharing a stopping prefix form one contiguous lexicographic interval, including for stopping prefixes reaching the first NUL. Extra bytes beyond that boundary cannot affect the call. Compute suffix order by rank doubling and adjacent LCP by [Kasai et al.](https://users.ime.usp.br/~cris/aulas/19_1_6957/KasaiLAAP2001-LCP.pdf). On each newly observed leaf expand both ways while LCP meets the prefix length. Assign the relative return to each covered start rank for q. Amortized total expansion O(QM) for M registered positions and Q distinct states since each start is assigned only once per state. Space O(QM), point lookup expected constant via hashing after registration. Sorting here is comparison-based O(M log² M). Index valid only on these immutable records.

## Physical operation evidence

Replay test.py, index.py and paired.py with "$T/refresh197-2" as argument under Python 3.13.12. 128 explicit documents and 26556 recorded calls across ordinary and forced runs. Every raw return checked by scalar replay. This includes scanner observations from four long refused parses. No refused parser verdict is transferred.

| method | fresh scanner calls | DFA steps |
|---|---:|---:|
| direct |26556|82940|
| interned exact suffix, cross-offset |4224|15512|
| stopping prefix, fixed offset |262|2768|
| stopping prefix, cross-offset |77|1268|
| shifted prefix with both traces of four representative inputs already given |21|1107|

Exact suffix builds 6836 cons identities over 16024 positions. Shift trie fresh run reads 81989 bytes on lookup and inserts 1265 bytes, retaining 700 edges. Four long rows alone require 1108 of the 1268 fresh DFA steps when run separately. Index rank construction takes 160240 paired keys plus sorting and 31932 adjacent-extension byte comparisons. It installs 20184 state/start pairs and issues 26556 point queries. This small replay does not establish savings after all overhead.

For the actual live210 eager scheduling order use each pivot batch's forced traces as they become available. For 9942 requested scanner returns and 518 seed observations, shifted trie and indexed version both need four new calls and eight transitions against 12 calls and 40 transitions at fixed offsets. Shift trie reads 27009 bytes and inserts 1382. Giving all four representative traces up front reduces indexed misses to zero but violates arrival order for that run. Pass two reported this offline sensitivity, pass three also included the paired order. All three passes are deterministic correctness tests without latency. Next ask whether future observations can replace current work without postponing mandatory service or silently using an oracle.
Evidence manifest SHA-256 4b27b49eecbe851ff1e8e0df2866cbdac7e2d5492bc3531717d99347f66704cc.
