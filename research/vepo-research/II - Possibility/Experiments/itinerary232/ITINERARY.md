# Plan a sequence of lookup overlays

Choose a legal whole-file base at every service and minimize the sum of raw transient overlay bytes plus a fixed fee per switched file. The first placement and final disposal are free. Each service starts with its chosen base and discards its overlay after the lookup. This is an offline research model. It estimates neither elapsed time nor actual network transfer.

Run from a Vepo Slot with the pinned parser dependencies. Use full IDs in old, new, target order.

```sh
python3.13 -B research/possibility/itinerary.py \
  0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 \
  551a7f51a598cfb1e99f026dfd95590e8cd4e543 \
  d6a66552d3a40af452bba197cec284890bd8ccb9 \
  --fee 10 --batch ino --batch build_slot_env --batch cmd_lease_start \
  --batch build_commit_message lease_debug_op
```

This example uses 1,451,852 overlay bytes and 37 file changes for a total of 1,452,222. The solver kept at most five records at a time in its forward calculation. It also retained backpointers to reconstruct the plan.

Each `--batch` starts a new service. Use the root list in [the single-service command](OVERLAY_MENU.md) to select names. An empty batch makes no lookup demands. The JSON steps give the files to take from new instead of old, target paths to overlay temporarily, bytes, number of switches and reached name count. Missing paths represent deletions. The command reads source projections without materializing or executing any proposed base. In Python pass a prepared `Overlay`, a list of lists of names and a nonnegative integer fee to `schedule`.

## Correctness

Reuse the target recursive spelling lookup and endpoint implications defined in OVERLAY_MENU.md. The observations concern recognized function bytes, multiplicities, absences and outgoing spellings. They give no binding, compilation or execution guarantee. The static menu can miss cheaper transitions. This solver draws from the entire order of legal bases. Every recipe is checked against the original clauses and walked through the selected lookup tables.

Subtract from each all-old bill the sum of selected block gains. A block gain adds up the old rejection charges minus the new ones on its paths. Pin on the largest prerequisite-closed set containing no ever-negative block. From the rest discard everything outside the downward closure of ever-positive blocks. These two operations preserve legality, never worsen any bill and remove only disagreements. Remaining components of the undirected prerequisite graph are independent because both bills and transition charges add across them.

### Rooted components

Suppose one block is required by all others. Conditional on that root being on, force each nonzero non-root gain's preferred value if every such magnitude exceeds twice the total cost of changing the component and each negative non-root is maximal. Import the positive blocks with all prerequisites and remove the negatives together. This is legal and fixing even one wrong sign saves more than both neighboring transitions can lose.

While the root stays on, each block follows its most recent forced choice. Unmentioned bits can remain unchanged. This preserves ideals and attains the necessary changes between successive different forced values on each bit. Turning the root off resets every bit. A run starting at the first service gets free initial values, so waive each bit's first forced choice during that run. Processing just that run in reverse supplies initial values for reconstruction. Preserve a separate flag for this run even when its mask matches a later start.

Earlier starts give supersets since the updates are monotone. Thus a component of d blocks needs at most d on-masks plus off and at most one extra record for free initialization. Keep the best score for each key, try continuing or resetting, and store predecessors. For t services this takes O(td) transitions and backpointers. A transition may scan O(d) changed bits.

### Other components

Use one maximum closure over the time copies of the implication order. For neighboring selections x and y with price w, subtract w from each gain and add a variable worth 2w implying both. Maximization now charges exactly w times the binary disagreement. Integer capacities and an implication penalty above all finite gains enforce legality.

## Limits

The command inherits the parser, graph and static preparation limits of Overlay, including its cap on distinct neighborhood unions. Use 1 to 128 services. A fallback component refuses an upper estimate above 60,000 forward arcs before building the graph. The combined fallback budget is 20 million counted residual visits. Bounded work and unsupported inputs raise errors. No speculative plan is returned. The selected base can vary among exact ties.
