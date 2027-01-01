# Three rounds for minimum work, four for both optima

TriWave.compile(scripts) returns a certified policy for BULK or raises on unsupported shapes. Call validate(index, False) for the three-round policy, validate(index, True) for the joint policy when joint is true, or execute(index) to select the latter when available. Each trace lists actual batch sizes. All queries in a batch are determined by earlier batches. The Python simulator executes them sequentially and charges each one.

## Single-file residuals

Suppose exactly one host file occurs below or at a nonempty internal root. Its deepest prefix in the target trie belongs to a connected block determined by the first internal count probes. Each such probe cuts the incoming edge of its node. With one batch remaining, one probe per node in the selected block is necessary and sufficient. At an internal node, distinguish a file there from one just off the trie below it. At a target, distinguish a fresh descendant from a fresh sibling. The parent remains in the same block because only internal edges were cut. Fresh labels hide off-trie probes. Other first-batch leaf and target probes cannot help more than their own cost since each prechecks at most one of these pairs. Therefore two-batch work equals

    min over cuts of (number cut + largest block size).

This applies inside a complete target subtree. Sol third290 independently checked the argument. It relates bounded adaptation to [tree partition by edge removal](https://arxiv.org/abs/1711.00599). Here terminal edges must stay attached. For a proposed block cap solve each child minimizing cuts, breaking ties by the smallest root block. Extra cuts within a child can always be replaced by cutting off that whole child from its parent at cost one, without increasing the parent's block. Among child blocks cut away the largest eligible ones until the parent fits. The fewest such cuts suffice, and among ties minimize the parent's open size. Scan integral caps for the best plan.

## Construction

Compute unrestricted optima by CUSHION. When TWOWAVE already attains one, use it. Otherwise try one preliminary count within the component. Zero deletes the subtree, leaving ancestor leaf obligations intact. On positive the ancestors are clear. Solve the side forest in two batches, concurrently with the cut subtree. At least two files allow dropping its root check and using ordinary two-round validation below it. One uses the partition algorithm. Accept a cut only when every outcome fits the proven budget. A residual bottom internal node checks its exact leaf, even after losing all target descendants.

For the joint policy use the free top-level probes from SUBSIDY first (mixed and terminal). If any mixed count is positive, execute their precomputed residuals and the remaining three-round components in parallel. If all are zero, count the remaining roots and directly test every obligation in occupied components. Check at compile time that even paying for all these direct tests fits the worst budget.

## Exact round lower bounds on pinned Git

On d6036f206787580a4b0f6d8548b43e1579589ecf, worst 499 needs at least three rounds by TWOWAVE's 501 optimum. Only crates and scripts have excess two-round costs, 232 versus 231 and 66 versus 65. The compiler found preliminary counts at crates/vepo-core/src/store/drafts and scripts/virtual-pnpm/fixture/client/src. A compatible witness attains 499 with batches (2,18,479). Empty uses 414 in this policy.

With empty cost 18 and worst 499 the first batch must be a subset of the top-level count probes. Each component needs at least one probe and that count is the only single probe certifying emptiness against all conflicts. Neither excess-cost component can be probed initially. Both use sharing, so a positive root count padded with spares leaves their entire unrestricted cost in the children. All independent components can force their unrestricted costs concurrently. The extra root probe would exceed 499.

If only three rounds were allowed the two unprobed components would now each need their extra unit, contradicting the budget. In detail the other components can choose first answers with residual unrestricted cost at least their ordinary cost less the probes already spent. For the two unprobed components apply their two-round bounds. Such costs add even for parallel rounds. Given each next batch choose local answers preserving success and maximizing residual cost at the remaining local round limit, then induct on rounds. Equivalently use the fixed first-batch lower bound from TWOWAVE on those components and unrestricted local adversaries elsewhere.

Four rounds suffice. The empty trace is (11,7). The final direct branch fits exactly since 18+481=499. Witness traces (11,7,481) and (11,2,16,470) attained the bound. Both work optima thus coexist with exactly four worst-case coordination rounds. This counts communication barriers in a synchronous oracle model, with no measured latency claim.

## Checks

Run python3.13 -B -m unittest test_triwave. Small trees through eight nodes yielded 1,953 direct partition choices, 192 certified plans and eight abstentions inherited from CUSHION, with 33,308 host executions. On Git, both policies ran on 328 compatible cases each. The joint transaction rejected all 946 singleton conflicts without writes. Next close the gap in designated work at the intermediate three-round limit.

Sun Dec 20 04:54:56 UTC 2026 parent 9e6813bb9ba412afba6d2e8048d0c921a496862620e3503740f77c7a44512264 new 722c217de671b6b651dadd3bc1f550605c99511a8c2c35f5b497f816442858a4 op 3592. Clean CLI MCP 2bb27f6. Verified 793 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 797 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol third290 confirmed singleton edge partitions. Next close the joint envelope.

Evidence manifest SHA-256 c108b19409dbbbd9986203c021bc951ad7ecd26c21ff973ad189a3bca8efc43b.
