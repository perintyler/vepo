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
