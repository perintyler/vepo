# Optimal verification with bounded reassignment on append

Saved c8fb2c268c39350d68144470902b1b88f8ea9a3c5cee12e3185429b841573520, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence c32b030bf304be63490ce14d18a9a131c358689a2139041e99471196ac780c12. Each full event adds three immutable file IDs 3i through 3i+2 to the modeled universe. The trailing two-file correction is a query workload scenario, excluded from the sequence of full-event appends. For every prefix length n≥3 use regular three-event blocks, then a tail of length four, five only at n=5, or eight for the remaining second-residue cases. Align records by their starting offsets. The block layouts in offline.py give event order, persistent file ID assignment and disjoint maintained XOR pairs. Within a clique, the first slots in each row correspond to other rows in increasing order.

The sum of conditional worst-case extra reads over all windows including the final correction alone, with ten initial groups generalized to n, is

* n divisible by three, 5n(2n+1)/3+4.
* n congruent to one, (10n²+16n−8)/3.
* n congruent to two, (10n²+21n−22)/3+4.

F466 and F470 prove the latter two for n≥7 and n≥5 respectively. At n=4, every group omits a distinct event by the row and column sums. The four-block rule reaches the F463 lower bound per window. For n divisible by three, each group must contribute at least 2n+1 mixed occurrences over the ordinary windows with duplicated suffixes. A consecutive triple attains this and only consecutive triples do for n≥6 by the span argument of F466. Incidence demands force aligned identical triples by induction. Each regular block contributes either zero or three mixed groups and F462 reaches F463 in every window. For n=3 the supports are forced as well.

Between adjacent prefixes all earlier records agree up to the smaller of the two regular-prefix endpoints. No more than eight old events need consideration, independent of n. At 3k→3k+1 two old files move between group IDs. This is optimal. As Sol growth471 observed, the new four-block starts with three events that had three records containing just these three events and now have only one. At least two full records lose at least one old file. Our construction leaves the three old XOR pairs intact, introducing three more. The first two diagonal files become members of the new group and two of the new files occupy their old positions.

Other transitions have no claimed mobility optimum. At 7→8 and 8→9 eleven and thirteen old files respectively change group ownership. A row permutation and file bijections within events can affect these counts without changing verification cost. The rule concerns reassignment of logical records, with no claim that a native index changes atomically.

Python3.13.12 -B offline.py reproduces first.txt. All windows through length 32, placement and append controls through 60. 350670 units including replay. Inference unknown. Next optimize ownership changes during the intermediate layout without altering simultaneous access or the verification optimum.
