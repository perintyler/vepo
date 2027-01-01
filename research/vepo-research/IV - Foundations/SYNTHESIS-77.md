# Choosing, combining and verifying measurements

Continuation of [the synthesis through F68](SYNTHESIS-68.md). Independent investigators need a way to choose different useful work and a way to demonstrate that a disputed prediction fails. The same measurements can serve both roles, yet the structures deciding their costs differ.

## Witnessing an interaction

A team has a stable scalar cost. A disjoint pair is witnessed when its union cost minus both team costs plus the baseline is provably nonzero.

* [F69](Experiments/F69-receipts/REPORT.md) extends the prefix search to simultaneous interval enclosures. If the grand discrepancy clears the sum of the interior width allowances, feedback preserves the exact search schedule. A certified aggregate discrepancy alone need not certify a particular pair.
* [F70](Experiments/F70-splits/REPORT.md) gives the exact general uncertainty threshold by minimizing a weighted sum of absolute coefficients over signed identities. Six edits suffice to beat every binary decomposition by an unbounded factor. Even at exact precision, closure from known zeros can miss a global contradiction.
* [F71](Experiments/F71-proofs/REPORT.md) derives the minimum guaranteed search cost by intersecting the projections of possible adversarial replies. In the six-edit sparse example, one, two and three waves cost six, four and three extra readings. For opposite-incidence equations, querying costs becomes deleting graph edges and searching remaining components.

The graph obstruction occurs even if every possible split on the available masks is legal. [F72](Experiments/F72-expanders/REPORT.md) embeds expanders into linear-size edit menus with no accidental splits. [F73](Experiments/F73-randomflow/REPORT.md) forces linear work even on fixed integer inputs against a randomized fully adaptive search. A reported failure needs at most three additional values to verify. These examples restrict measurable teams. They do not apply when every subset can be run.

## Designing investigations

For an unknown rational state x and target Ax, allow any input with the given target. With a finite measurement menu and horizon, worst-case randomized success is unchanged if only the target rows spanned by all observations so far are exposed. [F75](Experiments/F75-quotient/REPORT.md) proves this through an online simulation and a compactness argument. On the incidence graph this reveals signed totals of unqueried components. Coupling target values and other hidden variables through a prior can invalidate the reduction.

[F76](Experiments/F76-design/REPORT.md) counts identifiable target directions before observing values. For scalar probes this gives an exact nuisance-basis algorithm and an exact test for diminishing returns. With unknown additive offsets per environment, greedy choice of individual jobs can score zero. Greedy choice of environments followed by selecting independent comparisons achieves at least 3/4 of optimum and at least 31/36 of optimum less half a dimension. Both constants are sharp for the rule.

## Private Vepo modules

| Module | Dispatch decision | Limits |
|---|---|---|
| [receipts.py](Experiments/F69-receipts/RECEIPTS.md) | Choose ordered batches or randomly sampled disjoint teams and check measured effects. | Requires stable simultaneous bounds. |
| [planner.py](Experiments/F74-planner/PLANNER.md) | Choose the next batch at minimum guaranteed cost under a wave cap. | Exact rational readings, up to eight unread masks. |
| [offsets.py](Experiments/F77-offsets/OFFSETS.md) | Reuse cached references, select jobs and bound possible additional rank. | Exact shared offset model with known coefficients. |

The last module attained and certified the optimum in 448 generated budget cases. Structured cases produced 3 of 4, 5 of 6 and 31 of 36 dimensions. None of the three modules assumes a native Vepo runtime obeys these measurement models.

## Verification

Saved Delta 7e0f059064c524195011f10cbef00cbbd1d5a4321231bc38daf29e06caeee52a. [Verifier](verify-through77.py) with --recent and [receipt](verify-through77.log) checked 70 frozen continuations F08 through F77, 175 ledger entries, 17 seals, 16 releases and 77 immutable paths. All nine recent replays matched. The F74 initial expectation and F76 rank-helper failure remain archived. Configured scoped checks ran formatting only. All 94 direct Python tests and the latest example passed. No new native benchmark or cost estimate.

Next consider a single job exposing multiple counters. Does the pattern of missing counters determine whether the pre-dispatch problem can be approximated efficiently?
