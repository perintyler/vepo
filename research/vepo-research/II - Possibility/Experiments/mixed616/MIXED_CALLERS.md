# Select an image with mixed caller rewards

Use the source pair and prerequisites in [caller retention](CALLER_RETENTION.md).
From the repository root run

    python3.13 -B research/possibility/mixed_callers.py --keep 199 1286 --omit 1601 --verify-formatter
    python3.13 -B research/possibility/mixed_callers.py --reward 199=2500 --reward 1286=-15/2
    python3.13 -B research/possibility/mixed_callers.py --keep 199 243 924 1286 1601

Requests can come from either donor in the same query. Caller indices are
zero-based chunk IDs in the union of the returned `older` and `newer` lists.
Presence means both the reach and chunk guards hold. Use `--keep` to require
presence and `--omit` to require absence. A negative reward charges for
actual presence. The default is zero. A `--reward` value replaces the
entire reward for that index, including any `--per-byte` contribution.
For repeated indices the last override wins.

An optimal result gives an ordinal in the original attached image space,
a fingerprint, the loss numerator, the exact rational objective and the
actual retained caller list. Infeasible means no assignment meets the
hard conditions. Unknown means a solver work limit was reached. The
last example has a five-way conflict, even though every proper subset
is feasible. The [direct-call screen](CALLER_RETENTION.md) is syntactic.
The optional formatter test checks only the selected image. Compilation,
binding and behavior remain outside this model.

For repeated calls reuse the input extraction. Add `research/possibility`
to the Python path and use

    from mixed_callers import Inventory, Problem, choose, materialize
    inventory = Inventory(Problem())
    value, loss, switches, retained = choose(inventory, {199: 2500, 1286: -7})
    image_info = materialize(inventory, switches, True)

Use integers or fractions. Each solve performs a fresh optimization and
returns one witness. Catch `Infeasible` and `OverflowError` separately.
For many nonnegative queries restricted to one donor there is also a
[reusable selector](DISCOVER_CALLERS.md).

## Correctness

The loss is mean [labelled byte distance](BYTE_MEDIAN.md) over the
original population. Suppose a chunk of b bytes appears in v of N votes.
The constant loss for omitting it is bv/N. Its presence reduces loss by
b(2v−N)/N. Add the caller reward to that signed reduction, then multiply
by N and the common denominator to get integer weights. Maximizing their
sum over present chunks minimizes loss minus rewards, including for
callers whose presence was never explicitly requested.

1. Disable a batch of hard clauses. For each, impose its negation and
   propagate units against just the remaining clauses. A contradiction
   proves redundancy. Keeping unproved clauses preserves all models.
   Each bit in a packed integer is a separate test. Similarly, prove
   when one guard implies another or a conjunction is impossible.
2. Order switches by minimum fill in the graph of the simplified clauses
   and prices. Reserve a final group of width plus one switches and put
   its high-frequency switches first. The order affects work only.
3. Store factors as [edge-valued decision diagrams](https://mpedram.com/Papers/kluwer_evbdd_chap.pdf)
   with a separate infeasible terminal. Pull out the offset of the first
   feasible branch. Addition factors out the sum of offsets. Maximum
   factors out only a common offset and retains their difference in the
   cache key. Pointwise addition joins constraints and signed prices.
   For each early switch, add its incident factors and maximize over its
   two values. [Bucket elimination](https://ics.uci.edu/~csp/R48a.pdf)
   preserves the optimum for every suffix. Archive the joint before
   maximization so a maximizing bit can be recovered later.
4. Sum small remaining factors when their joint scope has at most eight
   switches. Their combined optimum is at most the sum of the separate
   optima, tightening the bound used for [best-first search](https://ics.uci.edu/~dechter/publications/r243.pdf).
   Compute each diagram node's maximum suffix value. A transition costs
   the parent maximum minus the chosen edge offset and child maximum.
   Infeasible transitions are excluded. Costs are nonnegative and
   telescope to the loss from the initial sum of individual maxima.
5. A search state is a sorted tuple of residual nodes. Advance all
   occurrences at the earliest pending switch together. Preserve repeated
   nodes because distinct factors can contribute the same function.
   Equal states have identical future costs. Retain the cheapest arrival.
   The first terminal popped minimizes total loss from the bound.
   Fill skipped suffix bits freely, then recover earlier switches in
   reverse. Verify the original clauses, signed costs, required and
   forbidden caller sets, and final objective directly.

Both the diagram construction and the residual products can grow
exponentially. The live node cap is 150,000. Search limits include
200,000 queue insertions and two million accumulated tuple entries.
Work counters include regenerated nodes after compaction. Neither
diagram size nor the number of possible requests measures running time.

## Mixed control

A reproducible signed vector orders the 617 labels by ascending chunk ID
and draws one integer per label from Python 3.13
`Random(614).randint(-10, 10)` using a single generator. Multiply each
draw by 10,000 mean labelled bytes. In Python, after building the inventory,

    from random import Random
    rng = Random(614)
    ids = sorted(inventory.older | inventory.newer)
    rewards = {i: 10000*rng.randint(-10, 10) for i in ids}
    value, raw, x, retained = choose(inventory, rewards)
    checks = materialize(inventory, x, True)

This model retains 321 callers. Its mean loss is approximately
1,208,856.508 before rewards and the final objective is about
−7,761,143.492. The computation used 261,041 uncached diagram operations,
17 residual factors and 12,930 search expansions after processing 3,155
retained hard clauses. The image has 2,842,558 bytes across 122 paths.
It passed both formatter checks. The filtered full-file inventories
matched 2,262 name and use records and 14,056 call and declaration records.
The two passes together reported 36 file error flags, 29 excluded named
items and eight skips. The passes can flag the same file. See
[screen limits](SCREENED_MEDIAN.md) for the interpretation.
