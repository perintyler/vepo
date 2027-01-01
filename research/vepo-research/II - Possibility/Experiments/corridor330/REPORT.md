# Visiting an arbitrary indexed state

Private 477844cc0b52709fc751147f72e3415e33577d230b54ea94af7924b5cc16b9d9. Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b to d6036f206787580a4b0f6d8548b43e1579589ecf. Fixed clauses in certificate317 as reproduced by atlas329. From Slot set E here and run bash "$E/replay.sh". Passed.

Define universal peak as the maximum over all valid targets X of the minimum largest file batch on a monotone old-to-new route through X. Repeats allowed on paths, no switch reversals. Related [solution reconfiguration](https://arxiv.org/abs/1404.3801) studies single-variable flips and shortest paths. Here we have label costs and a compulsory waypoint.

Write each clause as all A imply some B. Insert every arc from A to B. Process SCCs sinks first adding members of X, then repeat adding its complement. At each prefix where A is selected an element of B in X has already been processed. After X, either A was already selected there, or an antecedent outside X has been processed so all B are present. Thus every stop satisfies the formula. The argument also works on the equivalent reduced formula with component labels restored. For the first pass one designated antecedent per clause suffices to point at all B. For the second it suffices that every antecedent points at one designated consequent.

The peak bound dropped from 82 paths to 73 after reduction. Choosing first antecedents and first consequents separately gives 67 and 18, hence combined **67**. This used 2653 and 1873 arc charges. Singleton implications force 8 as an absolute lower bound. No claim that 67 is necessary. Sol's three-variable cycle is tight at three. Each bit implying some other gives two required against three predicted. Delete one of these latter clauses and the endpoints can be joined at width one while a particular pair requires two. Exact subset DP and component schedules on 125 seeded tiny systems confirmed the universal bounds. In 37 cases waypoint peak exceeded endpoint optimum. Next search the pinned system for a waypoint obstruction.

Evidence 830140891464861f89b336902ef80d6cc4d5eebb93d7f157fcc9faf20c8b1163.
