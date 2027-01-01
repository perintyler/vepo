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
