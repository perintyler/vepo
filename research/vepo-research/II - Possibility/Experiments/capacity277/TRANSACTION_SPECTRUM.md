# How many files must change together?

Run with CPython 3.13 from a Vepo Slot. Supply one to sixteen full Git or Delta IDs for small trusted snapshots. This example uses six historical Vepo revisions.

```sh
python3.13 -B research/possibility/transaction_spectrum.py \
  e371de696f7ce6f6927ec1a621e1a8b122cb8d60 \
  3f20d28a4a8b829750d5033151e9938a0c104cf4 \
  9a3ee0a2bf2583bf73b69d016c9b511887500374 \
  119c87394e40c3b538829d2c8eb08e581f790103 \
  72c92d50aec7b45bc3691d987c9eb55eb5fc3384 \
  b640cd66f47d1e8fa3b18285cccfa59349d8a49f
```

The command reads Rust paths under crates/ through Vepo. It never installs or executes a candidate. Each path can take any observed version of its bytes, with absent and empty treated alike. Fix the declaration rules of [the donor model](DONOR_SPACE.md). Each eligible use key, identified by spelling, path and exact LF row, contributes one independently optional rule. Different keys may induce identical constraints. A setting of these switches defines a family of legal maps. This observation cannot establish Rust binding or compilation.

For each setting ask for the smallest positive integer k such that any two legal maps are connected by edits changing at most k paths at once. Intermediate maps must be legal. Rewrites and detours are allowed. A singleton family has k equal to one by convention.

The JSON histogram counts settings of the retained records at each exact k. Multiply each count by two raised to `ignored` for the complete distribution. In this example 152 of 3826 records remain in 29 groups. Exactly 2420348853380356191584665589175721684633 of the 2^152 retained settings permit single-file connectivity. The largest k is five. Counts distinguish rule settings even when their resulting families coincide. The total is unrelated to the number of builds or passing tests.

## Why the reduction is exact

1. Compile the lexical products to tables of forbidden cells with activator sets, keeping permanent exclusions separate. Fold a value into another when every ban on the destination implies a ban on the source across all settings and remaining neighbor labels. This is a single legal change. Its coordinatewise projection never increases Hamming distance. Projecting walks and lifting them via folds therefore preserves connectivity at every positive threshold.
2. Group record bits having identical effects on the remaining cells. Enumerate residual vertices and record which groups must be entirely disabled for each vertex to be present. The example has 1728 such vertices after 126 folds.
3. At each threshold connect vertices within that Hamming distance. Within each equal-requirement component, route to an adjacent smaller requirement set if one exists. Otherwise choose a terminal there. Requirements strictly decrease between groups, so every active vertex reaches its terminal using only active vertices. An edge between assigned terminals requires all groups required by either original endpoint. Keep only inclusion-minimal alternatives. Original walks project and each projected edge lifts via the assignment walks.
4. Use reduced ordered Boolean decision diagrams to propagate reachability from an always-present terminal to a fixed point. Require each active terminal reached. For m identical records the all-disabled branch has weight one and the other branch has weight 2^m minus one. Weight skipped groups too. Difference consecutive cumulative counts for the histogram.

The first threshold here uses 45 terminals and 256 projected edges. Stage statistics include temporary decision nodes, reachable nodes including constants, and cached Apply operations. Work counters cover selected operations including discovery and pair comparisons. They omit input acquisition, memory and Python overhead.

## Bounds

The implementation rejects nonbinary products, more than 160 paths, 8192 eligible records, 4096 residual Cartesian choices or 80 surviving groups. Limits also include 40 million coordinate comparisons, 250000 guard admissions, and per threshold 150000 diagram nodes including constants and 400000 Apply cache entries. Exceeding a limit aborts the query. Exponential families remain possible. Even a chain of binary equalities can prevent every fold. Run the explicit comparison tests with `python3.13 -B -m unittest discover -s research/possibility -p test_transaction_spectrum.py`.
