# How many source snapshots suffice to cover a family of lookup traces?

Run from the repository root with Python 3.13, Vepo, cc, the pinned tree-sitter and tree-sitter-rust crates already cached under ~/.cargo, and an external temporary directory.

    python3.13 -B research/possibility/reuse_curve.py | diff - research/possibility/curve021.json
    python3.13 -B -m unittest discover -s research/possibility

Use shell pipefail for automation. Keep assertions enabled. This verifier is specific to dispatch021.json with all requested optional responses assumed positive. It builds a small C reader in a temporary directory after checking archive digests. The three Rust source snapshots are inert data. See DISPATCH.md for the selection assumptions.

An anchor is a source in the product of 2,028,876,595,200 distinct maps of file bytes. A nonempty dictionary covers a query source at allowance k if, for all but at most k roots, an anchor has exactly the same trace as that query. Each root can choose its own anchor. We minimize the dictionary size needed to cover **every** source. Each pair in curve021.json gives the first k attaining that minimum and the minimum itself. The calculation proves sizes without generating whole sources or running a workload on the anchors.

## Observer

A lookup returns the bag of complete function_item bytes for each file defining that spelling, including duplicates and observed absences. Start once at each spelling ever defined. Follow the terminal spelling of recognized call_expression nodes underneath each function to a fixed point, observing each name and lookup once. The nearest enclosing function owns a call. The reader handles method, scoped and generic syntax, ignores unresolved external spellings and uses the pinned parser's recovery even for flagged files. The result is sensitive to spelling collisions. It makes no claims about Rust binding, compilation, tests or execution.

Trace equality implies equality on every name reachable via mandatory edges. Equality on every possibly reachable name implies trace equality because equal bags determine equal outgoing names, checked per file. Both projections factor by file. Propagate only names whose local results vary, backwards through each graph. This handles cycles. The two partitions coincide on 2,828 of 2,831 roots.

## Proof checked by reuse_curve.py

**Small allowances.** If more than k mandatory projections refine a partition, omitting any of its cells loses all those roots together. For matching upper bounds take one address per cell of a primary partition. Each covered possible projection has at most one file whose classes cut primary blocks. For each such file jointly hit all requested local classes. Within each primary block, select among its chosen values using the mixed-radix digits of primary columns ignored by all projections exceptional there, modulo the list length. Use any value for an empty list. The verifier checks sufficient digit capacity. For any requested cell choose a representative in its exceptional class, contained primary blocks elsewhere and free digits yielding that representative. All other choices stay inside their primary blocks. These bounds meet at k=0 through 20.

**Common partition.** Of 2,334 exact roots revealing the common cell P, 2,267 reveal exactly P. P has 120,960 cells. Another 489 roots are constant and five give independent binary labels. The remaining roots are two QA names on column 3 and layer_attr on column 14. Each has a single provider. An absent root yields a single constant trace. On active values the possible partition is P augmented by the root's local bag. Clamping each active value proves all remaining P digits mandatory. For two values of the same bag one can substitute the first value into the second query without changing its trace, by the possible partition and the full product assumption. Thus this characterization is exact. Exactly one QA name is active. The layer is active on half the cells.

**Within cells.** Through k=2333 every P cell needs a row. The 67 strict refinements reduce, within a cell, to constants, unary partitions and 21 joint partitions. Coalesce blocks with no internal variation under any strict refinement, giving eight types. Grant both absent QA answers. The active QA answer then adds one unary term. For r rows minimize worst unary misses separately on each file by listing local subsets of size min(r, block size). Align lists arbitrarily, repeating as needed. Charge all 21 joint misses.

For r through seven this bound is tight. Every joint partition refines the pair of splits (4,59) on column 5 and (2,4,8,49) on column 6, using local bit masks. For every multiset of r column-5 choices the verifier finds a query reaching at least the unary minimum in a group with fewer than four rows. Choose a missing column-6 class alongside that group. Its unary minimum is zero except at r=1, where toggling membership in (2,61) also changes the finer class. All other unary worst responses coexist. At eight rows only sufficiency is needed.

The checked column-3 lists supply both QA absences whenever some cell uses multiple rows. Otherwise substitute index 5 in one slack cell. The binary label on column 9 can vary freely across cells with the joint terms already charged. All other binary labels and the layer answer are covered by representing every cell. Sum the first sufficient r per type, weighted by its multiplicity. From 49 onward one per cell suffices.

**Large allowances.** An omitted cell loses 2,334 plus the active QA answer, so all cells remain necessary through 2,334. At 2,335 all layer-active cells remain necessary, plus one layer-absent cell for its absence and binary label. These suffice by providing both QA types and both free labels across active cells. Two opposite rows then cover constants, inactive gates and binary labels. Against any singleton switch all five labels and the QA type. The opposite layer forces a different cell, giving 2,342 misses, the number of nonconstant roots.

## Baselines and limits

At zero misses a single shared anchor per query would need 76,082,872,320 rows because observing every name recovers the complete bag vector. At k=49, fixing the same ignored roots globally cannot attain 120,960 rows. Already 67 mandatory projections are larger. The trace-specific minima measure storage in whole anchors under the stated matching rule. Per-root caches, compressed dictionaries, validation cost and actual runtime are separate objectives.
