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
