# How many messages must cross two matched workflows?

Team A and team B each execute one copy of the same poset D. Each consumer job also requires its matched producer job. Minimize directed changes under the refined readiness contract of RECHAIN. The answer is the fewest **vertices** on a path in D from any minimal element to any maximal element using forward covers and either orientation of an incomparable pair. Empty workflows have price zero.

This takes polynomial time. Build the graph from the closure and run multi-source breadth first search. The output includes the two local orders to install. The classical [jump number](https://admjournal.luguniv.edu.ua/index.php/adm/article/download/101/31) counts adjacent incomparable pairs in one extension. The cost here counts prefix records across two extensions, and a path need not visit every job.

## Proof

By RECHAIN it suffices to choose local linear extensions. Any two work since all communication is one-way. A matched edge survives as a cover exactly if its producer rank sets a new maximum in consumer order. Otherwise an earlier consumer has already established that much producer progress. In the other direction an alternate path must cross at a different matched job which is later on A and earlier on B, contradicting a record.

The records increase in both orders. The first is minimal and the last maximal. If consecutive records r,s have r < x < s in D, then x before s in consumer order forces the running maximum above r before s. This is impossible. Thus the records form a path.

Conversely take a shortest path. Nonconsecutive vertices are comparable since an incomparability gives a shortcut. There is no backward comparison. Otherwise choose the earliest position i with a later vertex below it. It has a preceding vertex by minimality of the start. That preceding vertex is comparable with the later one and by choice of i lies strictly below it. This puts the later vertex strictly between adjacent path vertices, impossible.

Call the path vertices pivots. Put each remaining job x in the bin of the pivot immediately following its last strict predecessor pivot, using the first bin if there is none. The last pivot is maximal so the bin exists. Every successor pivot is strictly later than this bin by the cover condition and minimality of the first pivot. Thus the job and its bin pivot are incomparable. Bin numbers are monotone along comparisons of nonpivots. Sort within each bin topologically, visit bins in order, and put each pivot last in its producer bin and first in its consumer bin. Both orders respect D and the records are exactly the pivots.

## Evidence and the price of serialization

Run python3.13 -B -m unittest test_rungs. Verified all naturally labeled posets through five jobs and 80 seeded six- and seven-job cases. For each, enumerated every pair of extensions and checked independent record minima plus foreign covers in the constructed order. All 487 cases and 674,135 extension pairs agreed.

One chain of length n costs n. Two disjoint chains each of length n cost just two for n at least two, since one can jump from a minimal element of the first to a maximal element of the second. At n = 64, the two-team critical path in the constructed schedules has 65 jobs for one chain and 192 for two. Reducing the signal count can sharply increase delay.

For a modeled duplicate workflow on the 249 jobs of d6036f206787580a4b0f6d8548b43e1579589ecf, one record at job 1 suffices, by an isolated vertex. Both orders separately reproduce the guarded target. This answer serializes all 498 jobs. Removing the four isolated jobs as a structural control leaves a two-record optimum, with constructed height 384. The restricted control tests precedence only. Duplication represents a producer and a dependent validation workflow, without claiming two applications of the same edits to a shared tree.

A shortest-path law for unlike workflows and arbitrary one-way dependency patterns would be more useful in practice.
