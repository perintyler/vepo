# Every one-step ownership minimum can be attained online

Saved c8fb2c268c39350d68144470902b1b88f8ea9a3c5cee12e3185429b841573520, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 88818f880935f6743d1e5cfb80bd1d4d304bf405d69f81efa20062e76776282e. Fix the F471 sequence of supports and incident parity slots, including the exceptional suffix choices. At each prefix allow the new layout's record names and assignment of each event's three file IDs to its slots to depend on the preceding assignment. Keep all older complete blocks outside the shared suffix. Minimize old ownership changes, then minimize the number of added plus deleted unordered pair records under this restriction. Counts and parity records can be rebuilt between snapshots. No live reconfiguration guarantee is assumed.

Assign each potential old-to-new group edge the cardinality of its common event set. A [maximum-weight assignment](https://doi.org/10.1002/nav.3800020109) gives exactly the number of retained old owners. Each match keeps at most one file per shared event. Match all such files, then fill remaining slots by arbitrary event-local bijections. Distinct rows of the matching impose disjoint requirements. This works from every assignment, so no later optimal ownership move is compromised by the previous choices. Sol transport473 supplied the exchange proof that common untouched rows can be retained for free, recorded in review.md.

The parity objective needs additional information beyond the edge weights. Here any two incoming realizations differ only by permutations of record names and within-event file IDs. Applying these same permutations to both sides preserves ownership and pair overlap. Thus the possible transition costs are unchanged. Match each incoming state to its canonical one by relabeling, use the stored optimal successor, and undo the relabeling. This argument relies on fixed logical parity ports. It need not work when topology itself is optimized jointly over time.

|Old suffix size|Old files moved|Pair deletions plus additions|
|---|---:|---:|
|3|2|3|
|4|3|10|
|5|3|10|
|7|4|15|
|8|5|15|

The first row applies at multiples of three. The middle two apply just at lengths four and five. The last two repeat at each later one- and two-residue length. The cost at 8→9 is lower than F472's six-move separate minimum because here the ninth record can take any destination row. F472 fixed its destination. At steady state there are eleven old-site moves and 33 pair edits per three new events.

Python3.13.12 -B offline.py reproduces first.txt. A subset recurrence pads old rows with a dummy, maximizes overlap, then traverses only optimal matchings and enumerates residual permutations of old events. The current event has no old pair to preserve, so using its canonical order loses nothing. The first two entries of each printed tuple are the next record and file permutations in local logical order. Assignment ties favor fewer reordered row indices then lexical order. Simulation checks each append through 126 events. 163010 units including replay. Inference unknown. Next implement the planner and checked two-batch verifier with the bounded suffix permutations.
