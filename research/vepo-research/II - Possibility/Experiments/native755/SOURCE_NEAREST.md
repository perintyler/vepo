# All nearest visible source images

Use the environment and source mapping in [SOURCE_IMAGES.md](SOURCE_IMAGES.md).
The default input is the constructed `effect_example.json` over the same pinned
Git pair. Run from the Slot root.

```sh
python3.13 -B research/possibility/source_nearest.py --last --compare
python3.13 -B research/possibility/source_nearest.py --last --prefer-true
python3.13 -B research/possibility/source_nearest.py --rank 0
```

Minimize physical Hamming distance between any legal representative of the
given visible input and any grounded output preserving the caller activities.
Count every distinct output at that distance once. Each output is an ordered
vector of labelled occurrence activities. Two different implementations may
produce the same vector. A larger change set can tie when an old hidden choice
can be kept for free. Path count and labelled bytes are reported as part of
`actual`, with no effect on ranking.

The example has **211344603217920000** nearest outputs at distance **53**.
The last rank changes 56 occurrences on 44 paths, charging 23864 labelled
bytes. These are counts in the bounded static source model. The command
materializes and audits one answer, checking the source inverse, parse,
static screen, caller inventory, grounding and actual paths. No mixed source
is built or executed. Parser success alone gives no behavioral guarantee.

## Inputs, order and checks

Use `--model FILE` for another input from the same mapping. The default rank
is zero. Choose either `--rank INTEGER` or `--last`. The order follows the
visible representative bits in reverse elimination order, false first.
Ranks belong to this input, model and ordering implementation. Other search
commands may use different objectives and orders. `--prefer-true` takes high
hidden branches when possible after selecting the visible output.
`--compare` also fixes all output activities in a separate paired solver
and checks its bill for this selection.

For repeated queries build `Nearest(model, base, final, callers, chunks)`
once. `select(rank, Work())` returns changed occurrence IDs and both models.
`rank(changes, Work())` reverses the map. The compiler and each traversal
have separate operation counters. Numeric guards can return `unknown`.
Compilation can be exponential, especially when hidden components have
many visible neighbors.

## Why the count is exact

Use two copies of the physical flips relative to the supplied representative.
A mismatch forces a payment. Any gratuitous payment can be cleared at a
minimum. Fix the old labels and the final caller activities. Compute which
variables are reachable from all-positive clauses by activating a clause
once all its negative variables are reachable. Clearing all other variables
satisfies every inactive clause. Independent active components therefore
give lower bounds on payments whose sum is attainable.

Every optimum meets each bound exactly. Put the corresponding upper bounds
back into the full formula and forbid payments outside the active region
except those already forced. Leave every other hidden variable available.
This preserves zero-cost alternatives that can change the output. Add exact
equivalences for final activities. Probe for implied units and signed
equivalences and remove redundant clauses one at a time by unit refutation.
Each class containing an output flag retains a visible bit unless fixed.

Eliminate hidden bits by Boolean union, then visible bits by integer sum.
For each bit keep the two products of the incident factors after setting
that bit. When walking backwards all later bits are fixed. The other factors
multiply both visible branch counts by the same integer. Divide the current
block in this ratio and descend into the requested rank. In the hidden
phase either nonzero branch supplies a witness. Expand the original signed
variables and verify both physical assignments against the original clauses,
observations and distance.

## One extra flip

```sh
python3.13 -B research/possibility/source_nearest.py --extra-flip --last --compare
```

The extra layer contains only outputs whose **minimum** physical distance
is one above the optimum. The example has **8102881639173980160000**
such outputs at distance 54. Its last rank changes 57 labels on 44 paths
and charges 31246 labelled bytes. In this mode the command reports
`selected`, `empty layer` if the minimum exists but no output first appears
one step later, or `infeasible` if there is no admissible output. The
usual input, rank and resource checks also apply. A more expensive hidden
way of realizing a nearest output cannot place that output in this layer.

For both layers use `DistanceLayers` in `distance_layers.py` with the
same constructor arguments as `Nearest`. Read `minimum` and `counts`.
Use `select(grade, rank, Work())` and `rank(grade, changes, Work())` with
grade zero for nearest and one for the extra layer. This index has its
own order even at grade zero. The default command still uses `Nearest`.

### Counting and selection

For each active component with minimum b, enforce at most b+1 payments.
Charge a unit for reaching b+1 and for each unforced payment outside
these components. A mismatch forces payment. Choosing exactly the true
mismatches and prefix thresholds attains the bound. The two smallest
possible excesses therefore represent distances d and d+1, where d is
the sum of the mandatory and local minima. The construction makes no
claim about higher layers.

Before adding thresholds, probe both values of each variable. If
propagation forces more than one excess payment, exclude that value.
For this test add only the positive overruns above each local minimum.
Disjoint groups make the bound sound. The solver may miss other implied
units, which affects cost but preserves the answer.

Store pairs of diagrams for the two grades. Multiply independent
contributions using (a,b)(c,e) = (ac,ae+bc). At hidden variables take
Boolean union by grade and clear the second indicator wherever the first
is true. At visible variables add both coefficients separately. This
counts each output once at its cheapest attainable grade. The extra
index can exhaust its resource limits even when the nearest query fits.

For reverse selection let the two local branches sum to (s,t) and let
the conditional total be (a,b). The remaining factors multiply both
branches by the same pair (c,e). When s is positive, c = a/s and
e = (b−ct)/s. When s is zero, the constant term of each branch vanishes
and only c = b/t is needed. Split by the requested grade and carry the
entire conditional pair forward. Finally choose minimum-fee hidden
branches and verify the original physical assignments.
