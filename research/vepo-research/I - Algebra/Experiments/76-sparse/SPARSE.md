# Sparse costs and optimality certificates

For the linked word stages of linked.py use `linked_bound(plan, header, extra=0, token_cost=None)` with optional arguments by keyword. The answer lower-bounds the cost of every program on the same names emitting exactly the same word for every assignment. Use the same charges as optimize_linked. If an independently verified candidate attains the bound, it is globally optimal, even against arbitrary repeated reads. An open gap has no such implication.

The bound projects onto an assignment and its complement. Pass enabled as the names set to one in the first assignment. By default it reserves the full cost of a test header for each bit proved essential, then solves the two-row relaxation with free test headers. Pass discount=0 to reserve nothing, or any integer up to the full named charge. Take the maximum across several choices if useful.

Use SparsePair(a, b, header=H) to optimize directly over a single bit. The stages(name) method emits an optimal plan for those two outputs. The twice(i,j,mode) method returns double the cost for any two suffixes. Mode 0 continues a fixed run, 1 continues a test, 2 starts fresh. A discount changes the test charge for this relaxation. With projection=True, fixed text is free and arm tokens cost half their normal weight. This computes the per-name premium used by split.py.

For r matching token pairs and total length N, construction takes O(N + r log(N+2)) expected token operations and space. A suffix query takes O(log(N+2)) time. Heavily repeated tokens can make dense alignment preferable. max_matches caps the number of matching pairs, with OverflowError indicating an inconclusive query. This does not cap the size of supplied inputs or all memory use.
