# Exact cost of limited feedback in receipt acquisition

After verified Round 14, manifest b81fd4e5278455f7ad2855a4a3109d6c0dc2392332401e07ae56abc1e558758f. The selector-only width in Algebra has another interpretation. Take any Boolean matrix with nonempty rows. Interpret a row either as the possible input selectors of one output under width-one observations, or as live paths in a possible world. Each rectangle in a cover implements one intermediate selector, or a request for its column labels that succeeds throughout its rows. Every fixed acquisition schedule covers the 1s because the labels are opaque and independent. Thus the minimum static widths coincide, by both rectangle characterizations. Allowing adaptive acquisition can break this numerical equivalence.

One probe requests any subset of paths, returning all requested stable labels if all are live, an anonymous erasure otherwise. Recover the entire live set and all its labels exactly. Worlds are known in advance, the actual one is hidden. Count worst total probes over at most r≥1 waves, allowing the number of probes in later waves to depend on everything seen before. No charge for bytes, no partial delivery. This is a model. The Director's finite R13 native choice-acquisition report separates target availability, ordered menu identity and replay. Its 15 unavailable cases involved different failures. Erasing those distinctions is a deliberate restriction here.

Let C(t,r)=(r+b)2^a−r where t=ar+b and 0≤b<r. The following are **sharp extrema** over systems of minimum fully sequential depth t.

* Arbitrary systems require at most C(t,r), attained with each live set of size at most t.
* Antichains require at most 1+C(t−1,r) for t≥1, attained even with every live set of size exactly t. Depth zero costs zero.

## Achievability for every system

Fix any arbitrary values for all labels in a sequential solution. This leaves a binary tree. Every leaf still has to have acquired the full live domain, since changing a never-returned label cannot affect the trace. Use just the success bits to follow this tree and keep actual labels. Unroll d levels into one batch of at most 2^d−1 calls. Executing off-branch calls is harmless under the static model. Partition t levels into r nonnegative parts. Moving a level from a larger to a smaller part whenever the difference exceeds one decreases total cost. Thus the balanced partition attains the advertised upper bound.

For an antichain, two distinct worlds cannot remain before the very last call. All prior receipts are shared, so the failure world would be contained in the success world. Unroll t−1 identification levels as before except in the last wave. For its d levels ask directly for each of the at most 2^d remaining live sets. Exactly the true domain succeeds. If the only world is empty no calls are required.

## An adversary for all wave sizes

Use a complete binary tree of height h=t. Worlds are leaves. One path per internal node is live exactly in its right subtree. Following the actual route acquires all labels and 2^h distinct domains require h binary decisions. Nonempty simultaneous requests succeed on an intersection of rooted subtrees, hence on a single subtree or nowhere. Freeze the labels. Even allow arbitrary subtree membership probes including left children.

Call the rank of a leaf set the greatest height of a complete binary tree embedded in the induced tree, suppressing unary nodes. Empty rank is −1. At a fork take the larger child rank if unequal and add one to equal nonnegative ranks. In particular rank is monotone. This is the [Horton–Strahler number](https://www.cst.cam.ac.uk/events/owls/slides/chistikov.pdf#page=69). Restricting any rooted subtree to the leaves of a retained embedded tree gives a cluster there, possibly empty or full.

Cut the incoming edges of the subtrees queried in one batch, omitting constant and duplicate probes. Leaves in a connected component have identical answers. To keep every component at rank ≤d, 0≤d≤h, one needs at least 2^(h−d)−1 cuts. At equality the component containing the root has rank d. For h=d this is immediate. Otherwise both half trees require at least M=2^(h−1−d)−1 internal cuts. With only 2M total the two rank-d root pieces join to give rank d+1. With 2M+1 total at least one half has M and is joined to the root. This proves both assertions inductively. Sol wave_lower independently supplied this sharp induction.

A batch of m calls therefore leaves some transcript containing an embedded tree of height h−u, where u=min(h,⌊log₂(m+1)⌋). Retain it and repeat. Along this adversarial branch the reductions must sum to t and each costs at least 2^u−1. This gives the balanced lower bound, including branch-dependent batch sizes.

For antichains start at h=t−1. At each leaf add enough private paths to reach t live paths, at least one private path each. These preserve the subtree property. Sequential identification takes h steps and a last receipt suffices. The antichain identification bound also proves depth at least t. While retained height is positive no label private to a retained leaf can have been returned, since the transcript agrees on at least two leaves. In the first batch reducing remaining height H to zero, either m≥2^H and we have paid one extra, or m=2^H−1. In the latter case choose a leaf whose private labels were never requested successfully in this batch. One further request is necessary, even if its identity is known. This also handles H=0 initially by one direct call.

## Why information in bits can miss this cost

With 2^t nested prefixes including empty, each query is a threshold on the length. A batch of m probes has at most m+1 outcomes. With two waves, q first probes force at least ceil(2^t/(q+1))−1 more somewhere. Partition lengths as evenly as possible and ask the prefix at each new block's lower endpoint, then all remaining thresholds inside the selected block. This collects every live label. At t=7 the chain requires 21 calls (10 then 11), while the tree needs 22 (7 then 15). Both have 128 worlds, sequential depth seven and fixed cost 127. Even the maximum number of different answers obtainable with each single batch size agrees, since every additional distinct right-child cut can separate a new leaf up to saturation. The missing statistic is the branching structure that survives a transcript.

Compare [Abbasi on parallel binary tree search](https://combinatorialpress.com/article/ars/Volume%20100/volume-100-paper-31.pdf), which probes local directions including off the hidden path with fixed parallelism. Here subtree membership is tested, total calls are charged, and acquisition can force a final payload. No priority claim for general tree games.

## Evidence

Exhaustive edge cuts through height three including both orientations gave the stated minimum and equality rank. A separate dynamic program kept actual acquired sets and tried batches of all useful intersections of live sets. Any query expands to the common paths of its successful worlds without changing the success set. The union of returned paths determines which batch requests succeeded. Small optima matched through tree and chain height three and padded height two. Two-wave chain arithmetic compared through height ten. Total 27416 charged events including reserve under 190000. Replay python3.13 -B verify.py from the evidence folder. Manifest 0f3a4f9dd2da828bb1792f12c673b24506835843ab0fab542cdf9d736faf9ae0. Unchanged 7e91f4ee34c074d57f009e387b5376fa4c246ae62143e6036ca4047f4d6a1bd3, Git base d6036f206787580a4b0f6d8548b43e1579589ecf, clean 2bb27f6, Python 3.13.12. Inference costs unknown. No native experiment or performance claim.

Next test. Is there a direct sum law for several independent trees if a single request may mix paths from different trees?

