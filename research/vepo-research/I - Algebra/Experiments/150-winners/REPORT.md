# When an independent price vector is never needed

Take the temporal comparison optimizer of FLAGS.md. For a flag f
of still-open obligations, let C(f) be the set of future comparison
flags that connect all of them. Future obligations starting from
scratch are independent of f. Every suffix supplies such a flag by
taking joins of edges through each successive deadline.

## Exact nonlinear representatives

Scan candidates in nondecreasing price order, breaking ties by a
fixed order within the table. Keep a candidate exactly when C(f)
adds a previously unseen future. It then wins at least one future.
The retained rows are the unique minimum subset preserving the
identity of the first winner for **each abstract future**. With
strict prices they are necessary for preserving all minimum prices.
Ties without an identity requirement and restricted actual offers
may allow fewer rows. As in PARITY.md, applying this rule multiple
times preserves the global optimum since each suffix can be replayed
on its cheapest compatible retained prefix. No guarantee about
global tie order is needed.

The worst possible size over arbitrary priced tables is the largest
unit triangular submatrix of compatibility up to reordering rows
and columns. Indeed pair each row with a new column it wins. For
the converse assign increasing costs in triangular order. This is
a [uniquely restricted matching](https://cris.haifa.ac.il/en/publications/uniquely-restricted-matchings/)
on the support graph. The selected diagonal is the unique perfect
matching there, since any other would require an alternating cycle.
Conversely the absence of such cycles lets us topologically order
the matched pairs. Binary rank is an upper bound, but it can be
strict.

## Exact four-author separation

For two overlapping obligations and four authors there are 60
distinct deterministic flags. Binary rank is 29. The largest price
representative set has **28** elements. This is a computer-assisted
finite result. It improves on the fixed-star lower bound 27.

For a lower witness, group each past flag by the two graphic ranks
(a,b) of its partitions, namely four minus number of classes.
Use future ranks (3−a,3−b) in deadline order. Sort groups by
increasing a+b. Lower total rank cannot satisfy both positions of
a later witness, nor can a different rank pair with equal sum.
Within each group choose a longest sequence adding previously
uncovered complementary columns. The resulting block lengths in
the enumeration were 1,3,3,3,1,7,3,3,3,1. The 18 by 18 middle
block gave seven. The concatenated witness is checked directly.

To exclude length 29, start with all columns remaining. Choosing
a row deletes its support among the remaining columns. Each step
must delete at least one column. The corresponding projection of
the binary row space kills a nonzero vector, dropping rank by at
least one. Therefore attaining the initial rank requires **exactly**
one rank loss per step. Memoize the remaining column set, pruning
any state below the remaining target. Accept only at empty with
target zero. One implementation considered only inclusion-minimal
nonempty supports since a smaller first deletion leaves all later
witnesses available. It visited 2,210 states. A second calculation
built the matrix directly by partition joins and tried every distinct
nonempty support with rank pruning, visiting 9,770 states. Both
excluded 29. The latter also avoids dependence on binary encoding
for constructing the test matrix.

## Checks and tradeoff

Run python3.13 -B -m unittest test_winners here. The small-table
method winners.solve caches full future bitsets for widths one
and two, falling back to the ordinary algorithm above two. This
can require far more setup and storage than binary elimination.
Tests checked 134,875 past and future pairs and 370 generated
schedules. Under one random price order only 19 of 358 rows won
at width two for five authors.

On the nine seeded scenarios over Git
d6036f206787580a4b0f6d8548b43e1579589ecf prices still agreed with
the unpruned and binary methods, and all schedules passed independent
connectivity checks. For all pairs with arbitrary prices, four
authors attained a peak of 28 and tried 7,244 transitions against
7,402 binary. Five peaked at 81 and tried 24,975 against 26,399
binary. For three authors under sparse offers, peak fell from nine
to seven. The actual gain over a basis was modest. Universal
recognition, linear representation and priced selection are three
different compression questions.

Sat Dec 19 20:17:40 UTC 2026 parent 6c32cc433359ce67c8eb5ec0f9e6ecf8a2a36a4e915d16bcb16fdb2ecb54cd38 new 100af3655c386483d7e86e16f70c8bb6a3e8b5db7f6ff4f325433d4d9a08880c op 3359. Clean CLI MCP 2bb27f6 sync lifted 0. Verified 373 retained and 3 additions modes bytes. Scoped vepo check passed fmt only host lockfile advisory and 392 direct tests passed. From Slot export PYTHONPATH="$PWD/research/delta-algebra" then run python3.13 -B -P on oracle.py panel.py tri.py search.py independent.py here. All saved replays matched. Initial shortcut accepted empty state with positive target, exposed in early.py and corrected in both final variants. See PLAN.md. Independent Sol winners_review confirmed a seven-step middle construction. Costs unknown. Next arbitrary-depth compatibility rank.

Evidence manifest SHA-256 202c1c8cf79a5767bcf2c4938785f6432c11ad9bf86c90b4ef6ada65e11eeaa3.
