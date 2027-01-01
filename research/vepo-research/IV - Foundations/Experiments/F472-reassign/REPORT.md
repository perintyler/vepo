# Fixed endpoints impose a real relocation penalty

Saved c8fb2c268c39350d68144470902b1b88f8ea9a3c5cee12e3185429b841573520, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence e250ab3383b1e6803ede94c04b9cb1d7d8686190ae1ce36ea9bac395aef16106. Keep F471's n=4,6 endpoints and n=7,9 endpoints fixed respectively. At n=5 or 8 keep the support incidence and chosen parity slots, allowing arbitrary permutation of group IDs and permutation of each event's three file identities across its allowed positions. This preserves writer safety and all F471 read costs. Price only changes to existing file ownership on each append. Among total minimizers prefer smaller worst step, then fewer deletions plus additions of unordered file pairs across the two transitions.

|Intermediate length|Separate minima|Common row permutation lower bound|Actual minimum|Steps|Pair edits|
|---|---|---|---|---|---|
|5|3 and 4|7|8|3 and 5|22|
|8|4 and 6|11|13|6 and 7|30|

The previous deterministic choice took 8+11=19 and 11+13=24 moves respectively. Merely summing the best support overlaps is optimistic even for a common row permutation. Two distinct fixed side assignments can request different files at the same intermediate row.

For each row permutation solve independent size-three assignment problems, one per event. Each file earns one per retained owner on the two sides that contain it. The sum of separate row-set intersections bounds this reward, and solving either side alone attains its intersection. Sol reassign472's proof reduces the joint computation to a [matching problem](https://doi.org/10.1112/jlms/s1-10.37.26). Duplicate preferences have weight two and are isolated. Other preferences form alternating paths and cycles of unit edges. The unavoidable loss is floor(m/2) on m-edge paths and m/2 on cycles. Complete the chosen matching to a permutation using unconstrained edges.

Enumerate row permutations and discard those already worse than the incumbent even at intersection cost. All surviving event assignment minima use six-permutation search with shared subproblems. Among total minima enumerate tied choices jointly to price step balance and pair rewrites. first.txt records the row and file permutations in F471 logical order. The site-bijection proof applies to transitions within any unchanged older prefix. It does not establish optimality across different endpoint assignments or slot placements.

Python3.13.12 -B offline.py reproduces first.txt. 84392 operations including replay. Inference unknown. Next release endpoint names and seek an online rule attaining both separate lower bounds on every append.
