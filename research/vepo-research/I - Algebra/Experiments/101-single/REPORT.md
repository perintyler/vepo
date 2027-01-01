# The last unresolved test

In FOOTPRINTS.md let x be the only unresolved test. Compute D(F),
all x outside the known failures F that can safely be left pending.
Start with the locations whose rank is at least the earliest failed
rank, excluding F. With no failures start empty. For each full-size
footprint E meeting F write B = D(F minus E). If B meets E impose no
condition. Otherwise intersect with E ∪ B. The result is D(F).

A smaller footprint or one containing x permits inspecting every
unresolved bit. With a full footprint missing x there are b+1
unresolved tests. On passing responses one must be left, and any one
can be chosen. This bit must belong to B, hence must come from E or
be x. Additional queries never hurt. Restore footprints missing F by
querying their own tests. The all-pass proof of FOOTPRINTS.md handles
new failures. Bitsets batch all pending choices, using at most one
cached state per nonempty subset of F. The leave method gives a valid
index to defer or None for full inspection. The index can change.

## Disjoint components at one rank

For each failed test take its support to be the union of all full
footprints containing it. Join failures whose supports overlap.
At one rank take the union of the D sets for the separate connected
components and remove all failures. This is exact despite the ability
to move the pending bit between components.

One component suffices for safety. Restore every other move at face
value. Conversely suppose all components lose with x pending.
Without failures there is no strategy. Otherwise pick a component A.
Its current answer is forced, so it admits a losing move E missing x.
After removing E, A loses on every y in E ∪ {x}. Other components
lose on x and hence also on every y in E. Such a y is external there,
with no chance of being reset by any relevant move. In the recurrence
a safe external bit at one rank implies every eligible location is
safe by induction on the failure count. Induction on total failures
now gives loss for each reply, using the argument for any grouping
with disjoint supports including the possibly disconnected residual A.

Split afresh at every recursive call. Only connected induced subsets
enter the cache. A path on k failures has at most k(k+1)/2 such states.
Each takes polynomial work scanning footprints, finding components
and combining bitsets. This gives polynomial time even for growing b
on paths, with exponential worst case on general graphs. Compare
[Sang et al. on component caching](https://www.ias.edu/sites/default/files/math/csdm/03-04/tsang_combining_component_caching.pdf).
Here the combination law has to accommodate adversarial moves with a
shared budget, in place of multiplying independent model counts.

## Two failed simplifications

For a failed f let M(f) intersect all full footprints containing f,
taking the universe for an empty family. Pending in M(f) is safe at
one rank. Try to defeat one external pending test by successively
removing failures with full footprints avoiding all surviving M sets.
Such a sequence is necessary, by retaining the external bit after
each attack until all failures vanish. For at most two failures it
also suffices since with one failure M is exact. At b=2, for failures
touchable by full footprints, a removal sequence exists exactly when
no two distinct forced pairs overlap. Overlap blocks the first removal
of either failed leaf. Otherwise remove disjoint forced pairs first,
then all remaining nonleaves. This agrees with PAIRS.md restricted to
full footprints. At b=1 only singletons matter. Untouched failure wins.

Sol singledebt found the obstruction at b=3 with failures a,b,c
and triples arz,art,btz,btr,czw. The sequence czw,arz,btz passes
the proposed test. Yet after arz or btz defer z for c, after art
defer t for b, after btr defer r for a. After czw defer z for the
pair a,b. Either the next relevant move includes z, or art or btr
again permits deferring t or r. Collective protection beats the
individual intersections.

With priorities even union fails. Use pairs ab,cd,ce, failures
a,d,e and pending x. Give a,x rank zero and all others rank one.
Neither component alone protects x. In combination after ab leave b
pending for the two pairs sharing c. After cd or ce leave c pending
for the other pair, with a still present. The next question is what
information components must exchange about rank.

## Evidence

Sat Dec 19 16:33:13 UTC 2026 Slot 19 op 3267 1cb3c185c73c671b8eb9546208b842784cdafc6c32a0b2ed4baec7b3d917fd4b parent 561731d0bcfc5200608dcded4a00f6132c3ea4b156e1b4c5905abb2baa255bc4, synced 221 retained and three new paths. Scoped vepo check ran fmt only with host lock advisory. 200 direct tests passed, 48 guarded edits in launch usage. No new failures or bypasses.

From Slot with research/delta-algebra on PYTHONPATH run python3.13 -B -P on oracle.py and chains.py. Saved replays matched byte for byte. The 1,042 triple families through five vertices plus one external bit matched all 115,496 eligible positions. Sol's obstruction and 90 seeded systems each with a second ranked variant brought totals to 1,223 systems, 165,372 positions, 48,379 safe, 198,373 legal responses tested. Matched 99 and unsplit computation. Checked 37,544 peeling instances, 24 errors including the independent obstruction. Counts are logical operations only. No claim of general polynomial complexity or minimality in number of tests. Five to 55 failures on chains used exactly the interval counts, including 105 versus 16,383 states at 14 and 1,540 at 55 (unsplit stopped at 14). A six-test ranked split broke the naïve union law as predicted. Experiment 102 seeks the exact rank interface.

Evidence manifest SHA-256 6c9cbd2cb43a844eb5f67c249a27a09d1966a84402295af7234c819b8c6a0bd9.
