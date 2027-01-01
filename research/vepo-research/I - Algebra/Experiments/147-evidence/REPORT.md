# A syntactic monoid of independent replay evidence

Fix k≥2 authors and n≥1 independent keys. A letter first resets any
subset of keys (the common write frame), then supplies any set of
passing full-snapshot author comparisons. Empty choices are allowed.
Observe whether these comparisons force all-author equality throughout
the entire history under CONSORTIUM.md. This is a structural language
of sufficient evidence. Actual software states, timing and which
particular comparisons were made are outside the observation. A
summary represents **already established** evidence, never a license
to assume a missing comparison succeeded.

Following the [syntactic congruence and minimal automaton framework](https://www8.cs.fau.de/ext/milius/publications/files/amu15_syntactic.pdf),
ask separately which completed prefixes can share all future checks
and which internal blocks can replace one another in all contexts.

## Exact future state

A partition of authors records connected components. Write D for
discrete, U for connected, and join for the transitive closure of
both equivalences. Start each key at U. Reset requires U or causes
permanent failure, then puts that key at D. Join the new comparison
partition into every key. Accept when all are U. This implements the
lifetime criterion exactly.

Reachable live states are precisely tuples forming a chain under
refinement. The edges since the most recent reset of each key are
nested suffixes. Conversely set keys in groups from coarsest desired
partition to finest. Reset each group once and add a forest spanning
each desired class. Later finer comparisons preserve earlier classes.
Failure is separately reachable and a connected addition accepts from
every live state.

These states are pairwise distinguishable. For distinct partitions
P,R of one key, orient them so a P class crosses the cut separating
one R class from the rest. Join the two-block partition of that cut.
The key becomes U on just the P side. Now reset that key and supply
a connected comparison graph, accepting on only that side. Two
letters can be necessary. With three authors, keep one key discrete
and the other 12|3 versus 13|2. No reset-free single letter separates
them because of the discrete key. Any reset fails on both. More
generally one letter separates live states precisely when their
finest partitions or their sets of U keys differ. A nonempty reset
requires connected new comparisons to accept.

## Exact two-sided summary

Every block with an unconnected interval between consecutive resets
of any key is zero. All other blocks succeed on the all-U state.
Their action factors by key.

* Without a reset, output the input joined with A, the partition of
  all comparisons in the block.
* With resets, require the input joined with B to equal U, then
  output Q. Here B summarizes comparisons before the first reset,
  Q those from the last reset onward.

Identify the pair (U,U) with the one-entry join U. There are no other
identifications. A one-letter prefix can set any one key to any
partition while leaving all others U. Different guards are then
distinguished by the cut argument. Universal guards and proper guards
differ on D. Compare two joins on D or two replacement outputs on U.
Equality of a join with a universal replacement on U and D forces
both to give constant U. Any distinct live outputs are separated
by the two-letter suffix above. Thus a context of at most three
letters suffices whenever substitution fails.

Compose two summaries by joining the touching partitions per key.
Between two guarded replacements the join must be U, after which
the outer guard and outer output survive. One-sided joins update
the adjacent guard or output. Two joins combine. See evidence.then.
Associativity follows from action composition and uniqueness.
Canonical forms here need only describe realizable blocks.

## Repetition and partial repair

Every block f is idempotent or has square zero. A repeated replacement
either fails its guard at the boundary or retains its input guard and
final output, and joins are idempotent. In particular f³=f². Even
square-zero blocks can sometimes be repaired. Call f regular when
some g satisfies f g f = f. Zero and idempotents qualify. For any
remaining block this holds exactly when no proper one-entry join
survives.

If none survives, insert a universal connected comparison between
copies. The second copy accepts every intermediate key and restores
all the required outputs. Otherwise the surviving join A is proper,
so the union of all comparisons in f is disconnected. A repair cannot
reset that key, since its output must still distinguish D from U.
Every comparison of the repair must stay inside A to preserve the
output on D. No reset key of f can then connect across A on the
second copy, even with intervening resets, since the first copy
outputs at most A there and the repair can never escape A. This
rules out repair. Regularity is weaker than invertibility.

## Evidence

Run python3.13 -B -m unittest test_evidence. Exhaustive closure for
(k,n)=(2,1),(2,2),(2,3),(3,1),(3,2) checked 167,440 action entries.
All canonical blocks had distinct transition maps. Context signatures
of length at most two distinguished every state. The five monoids
had 6, 20, 72, 30 and 386 elements. An independent search for an
inner inverse in each finite monoid matched the criterion. In the
last case there were 226 regular nonzero square-zero elements and 20
nonregular ones.

On Git d6036f206787580a4b0f6d8548b43e1579589ecf take four authors,
432 keys and 516 passing comparisons scheduled as in CONSORTIUM.md
using a fixed star. Rotating the stars as in the replay gives the
same comparison partitions. The first selected revision has index
four. Its prefix through that revision touches 35 distinct keys.
Exactly those keys require U at entry. All remaining 397 coordinates
are join U. The output is all U. Thus this entire 249-letter block
is equivalent in every evidence context to resetting those 35 keys
and joining a spanning tree in one letter. All nine tested aligned
block widths reassembled to this same summary. Of the 249 individual
letters 77 had square zero. This compresses later reasoning about
the proof. It does not retroactively verify the 249 software states.

Sat Dec 19 20:07:03 UTC 2026 parent aae64ead9d6bbc7c490221c0c1d879320d000041e8f0a48d61e43d40f28d63b8 new f034d8f3c8746da832233c855a58a1836592db4a6ca55e59931da727f611469e op 3355. Clean CLI MCP 2bb27f6. Sync lifted 0. Verified 364 retained and 3 new files modes bytes. Scoped vepo check passed fmt only with host Cargo.lock advisory. 384 direct tests passed. From Slot export PYTHONPATH="$PWD/research/delta-algebra" then python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Independent Sol evidence_review confirmed actions and sharpened context bound. Cost unknown. Next optimize by retaining only unresolved partitions.

Evidence manifest SHA-256 f00187fb60c916b17303072a2e05a0d6a67c624f8c105304037dc570b2ac0b9f.
