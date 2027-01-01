# Count, select and install a historical file map

Run from a Vepo Slot with CPython 3.13 and trusted immutable snapshots. The command reads the Rust files under crates/ through Vepo. It prints a recipe and never installs or executes the selected files.

```sh
python3.13 -B research/possibility/donor_space.py \
  $(python3.13 -B -c 'import json;x=json.load(open("research/possibility/order_pairs.json"));print(*(s for i in range(240,119,-24)for s in x[str(i)]))') --start 0 --goal 72c92d50aec7b45bc3691d987c9eb55eb5fc3384
```

The twelve positional donors are the ordered endpoint pairs for offsets 240, 216, 192, 168, 144 and 120. The goal is a separate midpoint. Use full Git or Delta IDs. Omitting `--goal` makes every valid map tie. With a goal, minimize the number of paths whose bytes differ, including goal-only paths. The zero-based `--rank` selects one optimal map in the circuit's traversal order. Rankings depend on input order and implementation.

The example has 32462274099462807291494400 legal maps. Its best maps differ from the goal at 15 paths and there are 44538768 of them. At rank zero, 25 single-file steps suffice from donor zero. The arrays `paths` and `choices` encode each file by path and zero-based donor number. Empty and missing are equivalent. Optional `--start` produces ordered batches of zero-based path indices. Set all listed paths to their chosen versions together. The output `minimum_peak` is the least possible largest batch when every differing path changes directly to its final version exactly once.

## Model

Use LF records and the declaration and use expressions from line_edits.py. A name with multiple declarations in any donor imposes no rule. Other declared names admit at most one declaration in a map. A use is keyed by name, path and exact row. Exempt a use if any donor with it lacks a declaration. Otherwise require a declaration with path and row observed together with that use in some donor. This lexical surrogate does not check resolution, types, builds or behavior.

Each duplicate is a forbidden product of declaring path choices. Each unmet use is the product of selecting the use and avoiding every acceptable provider signature. Intersect masks on a shared path. Discard impossible products and unrestricted factors. The implementation rejects nonbinary products. It verifies that identical file bytes induce identical supports before quotienting aliases.

After assigning a path, filter all its neighbors. The residual identified domains and fixed binary tables determine all completions. Removing unsupported values preserves solutions. Components with no active cross constraints combine independently. Sum over distinct values at a choice and multiply counts at independent products. For signed optimization add costs at products and keep only minimizing branches at choices. Unranking uses child intervals and mixed radix. The Python API `Space(snapshots).index.solve(price)` accepts an integer function of path index and file bytes. See [AND/OR diagrams](https://arxiv.org/abs/1401.3448).

For legal source and destination maps, every possible violation during a direct switch has an old path i incompatible with a new path j. This forces i to switch no later than j. Group paths with identical reflexive transitive predecessor sets. Each group must switch together by mutual implication. Between groups the number of predecessors strictly increases along arcs. Switching in that order is therefore optimal. The command checks every resulting map against the original lexical records.

## Limits

At most 16 donors and 160 paths. Discovery and assembly use bounded counters, including 40 million scanned distinct path bytes, one million matches, 200000 cached states, eight million domain slots and 250000 circuit edges. Inputs are materialized before discovery. Use only small trusted snapshots. Search may require exponential space. Exceeding a limit aborts the query. The reported work counters exclude command acquisition, Python overhead and memory use. Repeated edits can make smaller batches possible. No claim is made about the cost of an actual Vepo installation.
