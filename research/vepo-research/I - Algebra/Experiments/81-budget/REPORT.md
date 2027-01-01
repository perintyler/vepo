# Optimal storage under a read limit

`fit_blob(plan, max_reads)` accepts the same independent inputs as
`compile_blob`. It returns the smallest RBN1 encoding using at most
the stated number of tests, breaking ties by fewer tests. The result
also lists all strict improvements through the limit as (reads, bytes).
None denotes an infeasible cap. OverflowError denotes exhausted work
or format limits. All candidate encodings compete, even with names
tested repeatedly and interleaved. A read means one descriptor,
excluding instructions executed by the decoder.

By the reference-assignment and peeling proof in RIBBON.md, each name
can independently match or improve the competitor's storage premium
without increasing its number of tests. Reserve one test for each
unequal pair stripped of common ends. Every further useful test buys a
shared internal block longer than 16 bytes, with score equal to the
number of 17-byte windows it contains. The cap leaves B extra tests.

Collect matching windows only within each stripped pair, ordering the
pairs consecutively along both axes with a barrier at every boundary.
A chain may continue along a diagonal inside a pair, or start a fresh
block after a nonoverlapping endpoint on both axes, possibly from an
earlier pair. Layer j stores the maximum score at each window among
chains with j blocks. Starting uses a prefix maximum over completed
endpoints from layer j−1, or zero in layer one. Continuing uses the
previous diagonal window in the current layer. Add one either way.
The best over layers zero through B gives the optimum. Adjacent blocks
on the same diagonal can be joined for a strict improvement, so no
winning chain needs an empty intervening test. Short or unprofitable
blocks can be dropped under an upper cap.

For N input bytes and r matching windows, expected work is
O(N + (B+1)r log(r+2)) and space O(N+(B+1)r) including reconstruction.
At B=0 no matching windows are enumerated. The sweep avoids generating
all possible assignments. Budgets cannot generally be replaced with a
constant price per read. The four points in test_tradeoff include a
three-read optimum of 176 bytes, strictly above the line joining the
two-read and four-read optima. No linear read price selects it.

## One read cap can encode a convolution decision

**Conditional bound in the weighted model.** Even with one binary name, only linearly many matching token pairs and no repeated token within either row, an O(N^(2−ε)) exact algorithm for a single given cap would yield a truly subquadratic algorithm for MaxConv UpperBound, hence for MaxConv by [Cygan, Mucha, Węgrzycki and Włodarczyk, Theorem 2](https://arxiv.org/pdf/1702.07669#page=6). This uses integer arrays of polynomial magnitude, word-size arithmetic, growing alphabet, compact polynomial token weights, arbitrary input lengths and a fixed test charge T=16. It does not prove such a bound on fixed-alphabet raw bytes.

Take arrays a,b,c of length n. Form three arrays a,b and the negated reversal of c. Subtract each minimum to get nonnegative arrays q and let C=1+max normalized entry, M=2C, K=M+C(n−1)+1. For each q, construct two words. The first has specials s_0 through s_(n−1), then relays r_0 through r_(n−2). The second lists specials descending with successive relays in ascending order between them. Put unique unmatched separators at both ends and between every symbol. Give every relay weight T+M and every special T+K−Ci+q_i. Separators have weight one.

Every common block contains a single matched token. Each special has gain above M and they decrease strictly in i. A chain uses at most one special and s_i allows exactly i subsequent relays. With j+1 blocks the best gain is therefore K+Cj+q_j, using s_j and j relays. This also beats any pure relay alternative. The initial gain exceeds M and each further gain lies between 1 and M−1.

Concatenate the three gadgets row by row, all symbols disjoint across gadgets, as two arms of **one** choice. Each selected match requires one extra test above the single mandatory one, and any chain is realizable with those tests. With n+2 extra tests all three gadgets participate by transferring a final marginal gain to any absent first gain. Every available block is used up to the budget by strict increase, so indices sum to n−1. Subtract 3K+C(n−1) from optimal savings and restore the three subtracted minima. The result is exactly

    max_{i+j<n} (a_i + b_j − c_(i+j)).

A positive answer refutes the upper bound. Linear construction, 6n−3 matches. Independent Sol maxplus checked the constants and allocation argument for the two-array all-cap version. The single-cap composition above uses a third gadget. reduction.py checked the exact maximum with a direct weighted increasing-chain recurrence on 729 exhaustive ternary length-two instances and 1,000 seed 810 arrays of lengths 1–12. All 1,729 agreed including 308 valid upper bounds.

## Tests and physical results

Guarded op 3226 from 74e131a99b581e63292bf72121a7b8b019f1d48aeb2425fe4c17fd7892303802 to f5c9d77aa68d8a5000323003b92f977ad585c317f6f56d9f1e9322fbd3f23251. CLI MCP clean 2bb27f6 same as current upstream check. Explicit sync, 164 retained and three added paths verified in bytes and modes and additions by MCP digest. Scoped vepo check passed formatting only with lockfile advisory. Direct suite passed 100 tests. As in 80, saved research/delta-algebra first on provider PYTHONPATH, replay python3.13 -B -P on oracle.py, reduction.py and panel.py. All three outputs matched.

* 729 exhaustive triples on empty or one binary letter and 350 random triples (seed 811) under caps 0..4. All 5,395 cap results matched independent unrestricted token recursion (180,722 states). Dense pair recursion plus budget allocation checked 175 two-pair cases, seed 812, 5,012,866 cells vs 8,629 layered window visits. The unsupported point test reached (1,180), (2,177), (3,176), (4,174).
* Git as 80, snapshot d6036f206787580a4b0f6d8548b43e1579589ecf, provider 1,591 reads / 48,886,358 bytes. Same 71 cases, 1,999,775 candidate bytes and 399,992 line alignment cells. Each file capped at original line-plan descriptor count. Original encoded sizes 274,315 and 187 reads summed within each policy. No abstentions. All three beat original size on 65 files, checked with the same render and order protocol as 80. zlib 1.2.12 default per blob.
 
|Policy|Uncapped bytes / reads (80)|Capped bytes / reads|Line zlib|Capped zlib|Layer points|
|---|---:|---:|---:|---:|---:|
|One|256987 / 291|259136 / 182|115749|114769|1224167|
|Thirds|257164 / 284|259269 / 183|115803|114847|752414|
|Independent|258840 / 279|261850 / 187|116065|115260|0|

The independent case needs no matching work, only linear trimming, since every available read is mandatory. The hard cap improved compressed results over the uncapped optima here despite a larger uncompressed encoding. No timing or real human coordination conclusion. Next investigate how much evidence independent contributors must exchange to reconstruct and validate an unknown change function.

Evidence manifest SHA-256 5de9767149a7dd63c49737fd995a19a5f777fdfe3511e8c4cad3e9a9efe273c3.
