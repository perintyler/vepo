# How much verification can another investigator save?

[Earlier work](SYNTHESIS-170.md) treated a software dependency as a table whose input becomes known only after its predecessors return. That model leaves out a crucial choice. One investigator can find the right computation, then send another a hint about which evidence to check. To measure the benefit ask three separate questions. How much does the first investigator have to observe? How many bits must be passed on? How much evidence must the second investigator obtain even after receiving those bits?

## A threshold that can be computed before investigation

Fix a finite set of possible changes, a result required for each, and the available probes. Any result returned must be forced by the actual answers observed by the verifier. An invalid hint may lead to rejection. The full Cartesian product of t local tasks is legal. There is no prior on how often a change occurs. Each independent copy has the same allowed feedback rounds.

With an already informed worker, the [one-task law](Experiments/F176-rate/REPORT.md) reduces the leading advice rate to a finite game. For price λ≥0, choose a mixture of single-task plans to maximize the smallest expected score across inputs. A forced answer scores 2 raised to minus λ times the work. All failures score zero. Call the resulting value v(λ). At feasible work b per task, the limiting number of bits per task is the supremum of −log₂ v(λ)−λb, with a total finite-size discrepancy at most logarithmic in t. Global coordination between tasks cannot lower this leading cost. [Several resources](Experiments/F177-workers/REPORT.md) admit a corresponding price vector after checking exact integer feasibility.

Three thresholds are easier to use than the entire curve. Work below the hardest minimum certificate is impossible. At the [randomized zero-error worst expected cost](Experiments/F184-zero/REPORT.md), a constant alphabet suffices on every batch size. Send one index in the support of an optimal mixture, choosing a single plan whose aggregate cost is at most the mixture average. Below that threshold a fixed gap requires linear advice. With no hint at all the threshold rises to deterministic worst-case cost.

For two alternative ways to pass a check, each requiring both of two probes, the thresholds with full feedback are 2,3,4. The [middle threshold](Experiments/F185-waves/REPORT.md) as the deadline increases from one to four simultaneous rounds is 4, 10/3, 37/12, 3. [Working verifier](Experiments/F186-paths/ALTERNATIVES.md).

## Advice can be expensive to produce

Suppose the worker has to discover its hint using the same probes. A separate verifier can spend at most 3t reads on t four-bit rows. The worker needs at least t, since the two procedures together could be simulated by one deterministic evaluator. The following communication prices apply to arbitrary inputs.

| Worker acquisition | Message size | Qualification |
|---|---|---|
| t fixed positions | t bits | Exact |
| t reads in two batches with one per row | ceil(t/2) bits | Exact, verifier uses three batches |
| 1.5t fixed positions | About 0.34712t bits | Leading term, unrestricted verifier feedback |
| 2t fixed positions | One bit | Exact |

The [fixed acquisition curve](Experiments/F188-price/REPORT.md) has a linear segment with slope minus log₂ of the golden ratio. Allowing three probes on some rows can improve communication over any placement with at most two probes per row. [Adaptive acquisition](Experiments/F189-adaptive/REPORT.md) beats this entire fixed-placement comparison at selected budgets. A worker can [remove a single one](Experiments/F190-cover/REPORT.md) from a set to obtain a compact index and spend one extra read on the affected row. The [44-row implementation](Experiments/F191-directed/DIRECTED.md) needs 45 probes, a 42-bit message and at most three probes in each verifier row.

A stronger [pair construction](Experiments/F192-steering/REPORT.md) lets the outcome on one row choose which test the worker visits in the next. The verifier either recovers this choice from its evidence or saves enough work to finish without it. The verifier can allocate its six probes unevenly across the pair. The [three-row game](Experiments/F193-three/REPORT.md) needs three messages in order. Use the [corrected three-wave instructions](Experiments/F193-three/ERRATUM.md) with that report. The [paired implementation](Experiments/F194-switch/SWITCH.md) matches both frozen schedules on every local input and hint. A [counting converse](Experiments/F195-batches/REPORT.md) explains why a two-batch worker inspecting each row once cannot improve its length. Allowing skipped rows leaves a gap between lower and upper bounds.

In a matched comparison with 44 rows, going from 42 to 22 bits increased distinct verifier reads from 50 to 79 on one panel and reduced them from 82 to 79 on two others. All syntax was clean. Synthetic expectations supplied disagreements. Advice length alone is a poor proxy for total cost. Reserving a fixed budget of three probes within each row also rules out legitimate schedules under a pooled cap.

## When tasks share observations or hidden states

* [Static work plans](Experiments/F171-widen/REPORT.md) can lose even on a formula without reuse. Unequal alphabet sizes at a join matter. A [cube coloring bound](Experiments/F172-containers/REPORT.md) gives an explicit large example.
* [Minimum-call DAG verification](Experiments/F173-proof/REPORT.md) charges a guessed state just once across early consumers. On binary three-stage paths [one extra verifier call](Experiments/F174-correction/REPORT.md) can save logarithmically many bits by correcting a position chosen by the worker. [Implementation](Experiments/F175-witness/WITNESS.md).
* [Fractional packing](Experiments/F178-overlap/REPORT.md) bounds the value of joint verification with fixed scopes and a common product prior. [Finite-range local reports](Experiments/F179-limit/REPORT.md) admit a limiting rate even with overlapping reads by comparing blocks with and without boundary checks.
* On a ternary pattern with one skipped letter the [hardest certificate density](Experiments/F180-stencil/REPORT.md) is exactly 3/4. [Two waves](Experiments/F181-critical/REPORT.md) still require linear advice at that density. The unrestricted-feedback deterministic limit remains between 3/4 and 4/5. A [residual game](Experiments/F183-conflicts/REPORT.md) found affordable schedules through 29 sites. Finite evidence only.

## Audit and next decision

At saved revision e1986d23aeefcb33ed99e73e818b2d1733aaf2dc9d2a18aa191a9a48ac7e9826 the [audit](verify-through195.py) and [log](verify-through195.log) verified 188 continuation freezes, 427 ledger entries, 17 seals, 16 releases and 125 immutable paths. Fourteen recent replays matched. Earlier recent replays through [186](verify-through186.log) and [191](verify-through191.log) matched. F184 exceeded its prospective local count by 70116 policy evaluations. F189 first sizing omitted the location of a message correction. F193 first solver hit its guard and a separate report transcription error required an erratum. Retain all three limitations and the respective corrections. The direct suite passed 183 tests, Vepo syntax was clean on 84 Python paths and the configured saved gate selected formatting only with the dependency warning. No runtime benchmark.

The next question is robustness. How much interaction is required if the worker can acquire a little more than one observation per row? A lower bound depending on both rounds and spare probes would predict when dense feedback is worth its latency.
