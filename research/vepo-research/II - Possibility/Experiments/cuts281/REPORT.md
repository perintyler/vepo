# Which record omissions can change reachability?

Private 7901cb36f90c53497398e3d771458dbcb5a50b00742189e90d4fd4643de67893. Read frozen hub280/main.log for the 75-vertex weighted graph of I. Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b and d6036f206787580a4b0f6d8548b43e1579589ecf. A directed edge is removed only by omitting its entire disjoint bundle of use records. Four fixed edges have capacity 11 for budgets through ten.

An arc can be treated as always present while preserving all ordered reachability facts for every mask of at most p omissions exactly when the minimum directed cut from its tail to its head exceeds p. By the [flow and cut principle](https://web.iitd.ac.in/~keerti/Papers/k-ftrs.pdf) a lost ordered reach gives a cut of omitted edges leaving the reachable set. Conversely removing any affordable cut destroys that reach. All protected arcs can be restored together by replacing each with a path already present before restoration. This is a simplification of the uncertainty in a fixed graph. Unlike a sparse reachability preserver, all edges can remain represented. Sol notes that preserving only SCC size is weaker, for example one directed edge on two vertices.

|Omission budget|Potentially relevant arcs|Effect subsets within budget|Largest SCC of protected edges|All effect subsets within budget|
|---:|---:|---:|---:|---:|
|1|15|16|58|221|
|2|43|710|43|24388|
|3|66|25507|36|1791906|
|5|128|67595859|22|4337548538|
|10|228|1249568377773891|3|72629864258472113|

Effect subsets count completely omitted bundles. Partial omissions can affect multiplicities. The budget-three prediction failed on both measures. Even the reduced search space grows quickly. Capped flows used 228173 residual adjacency charges and 165649 build charges. All arcs in 200 small graphs agreed with explicit cuts. The 16-cycle gave no savings and the complete directed graph lost all optional effects through five omissions. Next propagate only inclusion-minimal failure sets, then aggregate weights by unions within the omission budget.

From Slot set E here and run bash "$E/replay.sh" with no arguments. Stages run separately and wrapper syntax checked. Evidence 0cbbefff029c2e31e7095a09504165ca21e51094875547cf248dba6bcb7d2e7d.
