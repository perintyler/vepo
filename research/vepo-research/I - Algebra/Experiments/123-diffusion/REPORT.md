# Exact independent menus after splitting large tables

Use optimize(batch, phases) on a WAVES.md batch. It returns the minimum
worst visibility changes, number of optimal assignments, maximum size
of a Cartesian product of optima, number of maximizing products and
one list of independent menus aligned with batch.order. Search or
local product overflow raises. The default arity is six.

## From a relaxation to all optimal assignments

Use [Kask and Dechter's mini-bucket search](https://ics.uci.edu/~dechter/publications/r77.pdf)
in cost minimization form. Min-fill orders the variables as in
ELIMINATE.md. Split each bucket into groups of factors on at most
arity variables, including the variable being removed. Use the largest
scopes first and greedily choose the smallest resulting fitting scope.
Minimize each group independently over that variable. Pass its
minimum to the earliest remaining variable of the group, accumulating
empty-scope minima into a constant L. Record the local regret of
each possible choice, the group's value minus its minimum.

For any complete labeling, charge every occurrence of a variable
its one actual label. Sum of all regrets plus L equals the original
loss since each nonconstant message is added and subtracted once.
All regrets are nonnegative. The loss here counts nonadvancing
arcs by weight. Convert to switches by doubling and adding the
endpoint distance.

Search in reverse order through and including the **first** split
in forward order. Add all regrets of the variable being assigned,
whose other arguments are already known. A branch exceeding the
best complete loss cannot improve or tie it. Retain equality.
On reaching this stopping point every earlier group is an unsplit
bucket. Thus for any fixed suffix, a backward sequence of minimizing
labels achieves zero additional regret. There is no need to search
over those earlier choices. The suffixes of minimum loss and all
zero-regret completions are exactly the optimal relation.

## Reconstructing independent choice

Make one root bag on the entire searched suffix with its surviving
tuples. The variables of that suffix remain separate coordinates.
Attach earlier bags at their first later neighbor, or at the root
if that neighbor is in the suffix or absent. Every child boundary
is contained in the parent scope because the unsplit child message
was taken into that parent or the root covers all of it. Project
reachable parent assignments to the separator and extend by all
conditional minimizers. Every resulting row has a full optimum
extension since unsplit subtrees can always be completed. A choice
from each bag agreeing on separators also gives a full optimum.

Use BACKBONE.md's contained-product generation. Count completions
by sums and products on this tree. To maximize autonomous volume
repeat using contained products, agreeing on whole coordinate menus
at separators. Count the volume of each removed label once and
all root coordinates once. This retains the correlations of the
searched suffix even if only two global suffix tuples survived.

Arity limits intermediate message scopes. The search and number
of products can still grow exponentially. The limit caps the sum
of table label candidates and visited branch labels. It separately
caps local products. It excludes factor initialization, ordering,
scope, and integer costs. The reported lower bound is the initial
relaxation. Exactness uses the completed search, which can be
replayed from the batch. No optimality follows from a small gap
alone. There is no standalone proof of the search in the result.

## Algebra 123 evidence

Sat Dec 19 18:21:23 UTC 2026 Git d6036f206787580a4b0f6d8548b43e1579589ecf.
CLI MCP 2bb27f6. Parent b4f402727c281ba495df052338993f7a1a253fa9e9a3af910f3e0266105442f2 saved f01e66dd09cf64219a17f940f0497b12896a1c1e438fd917b808aa7e50fab2b2 op 3314.
Guarded batch digests verified, Slot sync audited 290 paths including
287 retained, scoped fmt only via Vepo check passed with lock advisory.
296 direct tests passed. Python 3.13.12. Run python3.13 -B -P on
oracle.py, panel.py and actual.py with research/delta-algebra then
run folder in PYTHONPATH from Slot. Exact saved replays matched.
extract.py last line supplies case.json. Sol minshift and sparseaudit
proof reviews recorded in validator.md and sparse.md. Costs unknown.

Initial integer diffusion removed no labels. See pilot.py and pilot.txt,
and [Werner's review](https://pubmed.ncbi.nlm.nih.gov/17496375/).
The alternative mini-bucket search matched 2352 oracle instances
(78578 assignments), including 900 split cases and 290 strict relaxation
gaps. Retained ties and full suffix supports matched. A changed suffix
list differs on replay; this is not an independent verifier.

58-job Git file, 149 two-ended line groups. At 2,3,4 phases paid
6412,5210,4548 worst line changes. 3 required 20820 table evaluations
and 5661 search choices, 4 required 107944 and 52956. Two 4-phase
suffixes represented 679477248 full optima. Maximum product 452984832,
18 jobs with independent alternatives. Actual Git-derived flips at
both menu endpoints checked for each phase count. Arity 5 confirmed
2 and 3, exceeded the 500000 cap at 4. A relabeled 4-phase run also
overflowed. No second completed large proof at 4. Combining 122 totals
yields 122938 and 113212 worst changes for 3 and 4 phases respectively
across all files, with 418 and 497 of 902 jobs independently free.
These are per-file revision jobs. Next reinstate whole commits and
exact guards, and seek polynomial optimal menu synthesis there.

Evidence manifest SHA-256 406f826f47ebe80d4ea4b6b4bc6f2dcefe78961a6f1853ad900cab0b35fac75c.
