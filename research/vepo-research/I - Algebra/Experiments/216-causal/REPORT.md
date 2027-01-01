# Exact synthesis from a finite panel of orders

Use FANOUT with ordered sender histories. Give a multiset of complete topological orders. Minimize total directed label changes across those runs. A single protocol must be exact with fresh labels on **all** legal prefixes, including unseen orders, and safe when labels are independently stale prefixes of the actual local histories. No restriction on label alphabet. No access to other senders' histories when producing a label.

## Weighted hitting theorem

Build a trie for each sender's measured local words. An event is an edge into a nonempty prefix, separately per recipient. Its weight is its multiplicity in the panel. For each receiver R job j and each remote immediate parent p make the following family of constraints.

1. Start X at the strict predecessors of j. Call a team affected if its projection contains a job at or above p. Discard this branch whenever R is affected.
2. For each affected team choose one of its measured words. Keep that choice for the branch. Expand its projection to the shortest prefix covering the current projection. Close X downwards globally. Iterate to stability, branching also on newly affected teams.
3. Require the chosen prefixes at stability to be jointly executable. Test acyclicity of the precedence order augmented with the consecutive edges of these local prefixes. Only jobs in the affected prefixes need be considered, using transitive precedence. Discard cycles.
4. Require at least one transmission to R on the union of trie segments from each affected team's first job at or above p through the end of its filled prefix, inclusive.

The optimum equals the sum over receivers of minimum weighted hitting costs.

**Necessity.** A surviving branch represents a legal execution of X. The closure never adds j on this branch since j would affect R. The augmented order has a linear extension. Restricting the cycle test to the listed jobs suffices since paths through omitted jobs contract to precedence edges. Thus j is enabled with exactly these affected histories. Remove the entire upper cone of p from this execution. The result is legal, j disabled, and R and unaffected teams retain their histories. Each affected team still has its exact history up to just before the first cone job. If the constraint is missed, independently stale labels at those points duplicate the ready current view. Each chosen change is paid at every occurrence of its trie edge.

**Sufficiency.** Send the downward closure of the prefix through the most recent selected edge, empty before the first. Once off the trie send the downward closure of the full local history. Grant j when incoming and local evidence together prove all cover parents. Facts persist and every selected event adds a local job.

At any actual ready prefix, start the construction for p inside its completed set. If R becomes affected, the local evidence suffices. If an affected team has gone off trie, its full label proves p. Otherwise choose measured words extending the actual local histories as teams become affected. The fills stay within the actual histories. Their local orders are compatible since the actual execution realizes them. At stability the required hit proves p in a current label. This constructs persistent facts attaining the unrestricted causal optimum.

## Implementation and limits

causal.Causal enumerates the branches, removes redundant rows and memoizes the minimum weight recursion. A singleton is forced. Otherwise some event of the shortest row must be selected. Both closure enumeration and covering may be exponential. The default limit is 100,000 closure calls and separately 100,000 cover states per design. Inputs require exact reflexive transitive predecessor masks. message takes a legal ordered sender projection. An off-panel continuation may transmit on every step. No payload or memory optimum is implied.

This extends DELAYED beyond a single observed order. JOINTVOTES chooses static positive votes. Here the trie shares causal decisions until the first local divergence. The CROSSED cycle is decisive. Consistent sets alone cannot decide which sender histories can coexist. Compare the consistent-cut perspective of [Mittal and Garg](https://users.ece.utexas.edu/~garg/dist/dc-slicing04.pdf).

## Evidence

Run python3.13 -B -m unittest test_causal. A separate oracle enumerated every cut mask and used distinct component names and distinct off-trie labels, the finest partition consistent with unchanged edges. It checked for collisions between legal fresh views and illegal stale views using actual legal words. Costs matched on 1,204 cases with 2,851 receivers and 32,690 masks considered including price pruning. All naturally directed edge subsets, owner partitions, and pairs of orders with repetition through three jobs, plus first and last orders at four jobs. Also checked 3,247 stale combinations on the generated protocol through three.

| CROSSED pairs and receivers | two-run price | omit cycle test | cyclic branches discarded |
| ---: | ---: | ---: | ---: |
| 1 | 16 | 17 | 1 |
| 2 | 32 | 36 | 4 |
| 4 | 64 | 80 | 16 |
| 8 | 128 | 192 | 64 |

Every exact answer matches the proven optimum. Omitting the test adds constraints and still produces safe protocols.

On d6036f206787580a4b0f6d8548b43e1579589ecf use the CHANNELS panels and the chronological and RESIDUALS orders. All 498,000 fresh decisions matched. The CAUSAL designs attained the separate DELAYED optima on both traces, as did JOINTVOTES. No cyclic branch occurred. Thus this replay does not favor history over the simpler static option.

| teams | assignment | prices | closure calls | cover states | distinct rows |
| ---: | --- | --- | ---: | ---: | ---: |
| 2 | bands | 3/3 | 21 | 3 | 14 |
| 2 | random | 110/109 | 438 | 4 | 266 |
| 4 | bands | 12/12 | 66 | 8 | 36 |
| 4 | random | 195/193 | 696 | 22 | 436 |
| 8 | bands | 22/22 | 123 | 18 | 69 |
| 8 | random | 241/238 | 771 | 39 | 463 |
| 16 | bands | 44/45 | 196 | 45 | 114 |
| 16 | random | 264/264 | 770 | 45 | 447 |

Sun Dec 20 00:26:37 UTC 2026 parent 8f541a19bf08a104f0c120415e67204ddc7285676112804a5faa715f17e23b59 new 561ee99d43516449818facebab55d698d2e61ed1f8acb8b8fd253b974ebbd8ed op 3475. Clean CLI MCP 2bb27f6. Verified 571 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 589 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol causal_review confirmed prefix feasibility and the lower bound. Next determine complexity of checking a proposed plan.

Evidence manifest SHA-256 11f2bfefdddffa4055694f7de41b651544ea173dd6c7064eb9d0dc79d0c03c5c.
