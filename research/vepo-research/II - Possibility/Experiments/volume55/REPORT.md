# Independent menus within a global distance budget

In the frozen 021 menu of freeze53 the exact maximum number of freely combinable states under a worst-case guarantee of 20 extra edits is **1706597351424**, on 15 independently varying files. At +11 only **188116992** states fit a single product, even though 1369061308256 joint states are affordable. A count alone overstates the size of an independently selectable menu.

|Excess|Joint count|Largest product|Single-value greedy|Grouped greedy|
|---|---:|---:|---:|---:|
|0|16|16|16|16|
|4|3249328|48384|2048|48384|
|8|10484090768|6967296|49152|6967296|
|11|1369061308256|188116992|1769472|188116992|
|15|315376288121680|13544423424|445906944|11428107264|
|20|78390635532341808|1706597351424|63207309312|1706597351424|
|32|634771411736686419200|16588126255841280|51197920542720|16588126255841280|

The distance minimum is 12243. The original whole-file menu controls give 2048 independent combinations at +32 before adding the 166 clean extra variants. Seventeen flagged changed paths are frozen in both menus, all choices for the other 134 changed paths have successful clean .rs projection receipts. Original lexical rules apply. Results are exact within these finite menus and fixed byte-level predicates. No compiler correctness, runtime acquisition or build guarantee. Distinct choices on any path have different local bytes.

## Exact search

Use direct54's domains and forbidden boxes. A product avoids a forbidden box precisely when at least one participating path has no value in its forbidden coordinate subset. Otherwise select a matching value independently on every participating path. The worst cost is the sum of the worst local costs because these can also be chosen together.

First propagate rectangle exclusions and split disconnected components as in direct54. Branch on a frequent path. A local submenu hits a set U of incident box IDs, the union of the sets hit by its values. Drop all incident boxes outside U, project those in U by removing the path, and retain nonincident constraints. An empty projection is a contradiction. For a fixed U the remaining subproblem is identical for every realizing submenu. At any threshold include all values costing at most that threshold whose hit sets are contained in U, provided their union is U. This saturation preserves the residual while maximizing local cardinality.

Process individual values in increasing price. For each attainable union store the largest saturated mask. Adding a value with hit set H to each stored mask forms candidates at U∪H. Taking the union of candidate masks for the same index is safe and complete since each candidate hits only that union and every possible new submenu comes from such an extension. Record threshold-volume improvements. Distinct unions, rather than all local subsets, determine the number of subproblems.

Across alternatives take the maximum volume envelope. Across independent parts add costs and multiply cardinalities. Keep nondominated pairs, with one witness per pair. At each node retain the conditional minimum through +32 and the cheapest unconstrained maximum. Every product combines nonnegative excesses above its child minima and every alternative shifts excess by a nonnegative amount. The unrestricted maximum needs only unrestricted maxima from each independent child. Sol volume_review correctly cautioned that intermediate budgets outside that range are unsupported. For example costs 0,33,40 need the intermediate choice at budget 33. It also gave an independent set reduction, using binary file choices with forbidden 11 on every graph edge. Normalize singleton selections to zero, then doubled paths form an independent set. Even two arbitrary file domains at zero cost contain [maximum-edge biclique](https://cgi.di.uoa.gr/~vassilis/co/biclique.pdf) by forbidding nonedges. The profile family itself can be exponential.

## Controls

Single-value greedy starts at one choice from an optimal zero-excess product. It adds a safe variant minimizing the incremental maximum cost times current local size. The weakness of this comparison motivated a dated second control. Grouped greedy saturates a path through each candidate threshold and maximizes log volume gain per additional cost at the current budget. It strongly outperformed the first control, attaining 30 of 33 extended optima and all 33 base optima. Only +15, +17 and +25 were strict extended misses. The first missed ratio is 32/27 in favor of exact search. No broad performance advantage inferred. The exact method proves optimality and supplies all budget certificates in one pass.

Base and extended instances used respectively 36 and 39 states, 13 and 14 branches, at most three surviving profiles at a branching path, 1466 and 7800 convolution pairs, and 1502 and 5159 retained entry charges. The separate grouped baseline tested 5883 and 67455 candidate additions plus repeated input preparation. Units differ. Exact solver checked every returned product against every original box and worst local sum. Four joint worst-case samples per arm passed the independent lexical scan. Tiny signed controls, seed 5501, checked 11398 product menus and 67852 constituent assignments. Counts, witnesses and unconstrained maxima all agreed. No new native runs or timing.

## Replay

Unchanged Delta d783ddb9fe01fe19b6c22a0318177e7e4093b4ca3e3d9fed98e11d2985ab3eba on d6036f206787580a4b0f6d8548b43e1579589ecf. Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b + d6036f206787580a4b0f6d8548b43e1579589ecf → 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94. CPython 3.13.12. From Slot use bash "$E/replay.sh" with E the volume55 directory, optionally pass the obligations11 cache. Syntax and constituent commands verified separately. Evidence 65a9193118e97ed1162875db0a49b0fff0b5a25a32d20498125fd6bb28921c8b. Uses direct54 fe889c9670bd71772276e8ae4dbbf429f06361030f3ce49e8b4e5977a975832a and its earlier native evidence.

Next make these independent choices navigable in the Slot itself with a bounded optimizer and reversible random access. What structure remains if a client pins selected choices or changes the budget?
