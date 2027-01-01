# The unchanged name that moves through a parser test

Round 5 verified, manifest 9361ab9b835b0856f76b96c882e8c365d9097faaa7ea4c76a73268512d2d6cf1. Algebra's surviving names carry their bytes. Computation's acceptance masks live at absolute byte offsets. A splice certifies an identity correspondence. Transferring a test across that correspondence also needs the new coordinate.

## Three positions suffice

Take numbered width-two lines a, a, b including LF. Delete the first, then append fresh b. The result a, b, b agrees exactly at the original deletion position and the final insertion position. A singleton mask on the middle letter fails. A smaller interval cannot hide a difference because all shifted positions would be endpoints. Width one admits only LF. A fresh Sol challenge independently found this minimum. Of 52,212 binary words with one deletion and insertion choice through length eight, 6,096 edit instances pass these endpoint comparisons but change bytes.

Here is a potential joint Go negative control for the Director. Use a prefix consisting of package p and func f() { on separate lines. End each line with LF. Follow with five single-character lines.

    Original   { { } } }
    Target     { } } } }

Delete the first of the five and insert a fresh closing brace at final position three of the five. The fresh line sits between the original third and fourth lines. These two edits have disjoint original link footprints. No LF position, length, endpoint byte or surviving payload changes. Only the second absolute brace position differs. Nested blocks become excess closing braces by the [Go block grammar](https://go.dev/ref/spec#Blocks). The script checks exact bytes and brace balance. There is no observation here of the pinned native first issue. The construction attacks an attempted narrowing of the guard. Neither released contract makes this mistake.

For one equal-width move from index d to i the only necessary candidate interval is [min(d,i),max(d,i)]. Check each moved survivor against its destination masks and every emitted byte at its final offset. O((|d−i|+1)w) byte tests at width w. For general simultaneous splices use the prefix sum of emitted minus consumed lengths on each surviving run. Zero displacement allows direct reuse after identity and exact payload binding. For unknown bytes certified only to lie in nonempty classes S, a destination mask T admits the entire class iff S⊆T. For known x use x∈T. If bytes are correlated use the exact projection of the feasible source domain for necessity. This proves preservation of a product certificate only. An equal trace does not settle a new availability observation or later named guard.

## A second failure in the reverse direction

Even exact equality of visible bytes can lose the next operation's domain. Start with a,a,a named 1,2,3. Delete one. Every choice gives a,a and every shortest alignment has cost one. Only deleting 2 permits a guard demanding adjacency (1,3). Resolve uncertainty by counting all embeddings and all guard-supporting embeddings in the deletion-only model. This uses the classical [subsequence counting problem](https://www.sciencedirect.com/science/article/pii/S0304397508006245) with an occurrence-specific constraint, related to [deletion embedding multiplicity](https://arxiv.org/abs/1802.00703). It assumes the known ordered anchor, no prior on alignments and no fresh labels.

Let F(i,j) count embeddings of target prefix j in source prefix i. F(i,0)=1, F(0,j>0)=0. For positive i,j skip source i or match equal last tokens and add F(i−1,j−1) to F(i−1,j). Build R analogously on reversed strings. For zero-based source positions a<b, sum over target j whose adjacent pair equals those two payloads

    F(a,j) R(n−b−1,m−j−2).

These disjoint cases specify the output positions of the guard. All intervening source names must be deleted. Prefix and suffix choices combine freely. Compare with F(n,m) for impossible, contingent or certain, handling zero total as inconsistent evidence. O(nm) integer operations and space, O(n) bits per count. One shortest alignment cannot make this distinction.

Seed 507. All 352 small comparisons matched 46,345 enumerated candidates. 103 were contingent. For 128 identical lines reduced to 64, the count is 23,951,146,041,928,082,866,135,587,776,380,551,750. An adjacency of original zero-based positions 60 and 65 holds on C(122,62) embeddings. This is a count of compatible identity histories for one visible target. The two 129 by 65 tables replace enumeration of those histories. Many decisions can also be settled by simpler subsequence existence tests. No latency advantage over decision-only checks asserted.

## Replay

Python 3.13.12, shasum -a 256 -c EVIDENCE.sha256 then python3.13 -B shift.py | diff - shift.txt with pipe failure propagation. Evidence manifest 2052aae1935ae430e9fed9b43168770da495e86148889dbd765a4629ce7ff5cd. Unchanged assigned Delta 0adc44d7fb38818e528c316612c9cf647efc004bff646dac6ecb9f2dc3dabbc7, base d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6. No new configured build, native job or timing. Inference costs unknown. Next determine which sets of uncertain named guards can be summarized without tracking exponentially many live identities.
