# A serial diagnostic transcript from the locked Go parser

Reference rank47 be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb op3194, direct parent zones33 f1c54b068161b93f8bf353da9f46879e73979e8b019433fc7b2a6a699d0aa044. Independent C and Python reconstruction. Neither native Rust integration nor real saved acquisition was exercised. After a pre-parse fixture construction failure (first.py, first.txt) the amended builder uses the actual occurrence indices. An original space can be choice one.

The [Tree-sitter core](https://raw.githubusercontent.com/tree-sitter/tree-sitter/v0.25.10/lib/src/parser.c) logs internal lexer starts and can also reuse nodes of an edited old tree. The [API](https://raw.githubusercontent.com/tree-sitter/tree-sitter/v0.25.10/lib/include/tree_sitter/api.h) exposes parser logging, recovery nodes and points. Here each source got a fresh parser, contiguous input and the first recovery projection from crates/vepo-lift/src/ts_lift.rs. No parser source changes. Reconstruct lexer restarts, keyword retries and masks from the start coordinates and generated steps. Independently evaluate every single-menu perturbation at each demanded point or byte, then partition by first incompatible choice. This synthesizes trace10 and spine46 for a check of the predicted call counts. Distinct from measuring incremental node reuse. No timing inference.

## Complete small families and sampled wide family

| family | actual oracle calls per pass | address | reverse | ranked | ranked replay steps | projected labels |
|---|---:|---:|---:|---:|---:|---:|
| one |4|4|3|3|108|1|
| two |16|16|9|9|423|1|
| broken |64|64|27|27|2079|4|
| opposite |4|3|4|3|151|3|
| mixed |64|48|36|27|1953|7|
| duplicates |8|4|3|3|108|1|
| negative |2|2|2|2|89|2|
| wide |7|1|1|1|292|1|

Order columns are counterfactual counts including base from the recorded data. Every sampled choice hit exactly one cell with matching projected issue in each arm. Wide took the base and six samples of 2^80, leaving the others untested. No ranked representative was clipped by ancestor constraints. On mixed the ranked schedule would use 3294 logged messages vs 4023 reverse and 5856 address. Its 2358 tape events, 4113 cuts and 207 all-menu fit probes still entail work. A hand-chosen static order tailored to these gates can also lead with each selector. Counts alone establish no advantage over all static orders, incremental parses or a smaller semantic partition. Even the broken case has only four distinct issues. The oracle deliberately pays much more than the prospective linear ranker. On mixed it used 60858 counterfactual comparisons on just the ranked representatives, some scanning entire prefixes.

Sol's CHALLENGE.md identifies a tie hazard. Each whole-menu LF count mismatch must be demanded first. Then compare prefix count before last LF at every cut. On the synthetic fixture a menu-address tie convention would give [0,1] instead of [1,0]. The counterfactual oracle checks this and the cancellation example. The linear Rust index remains unexecuted. Ordering and membership were independently computed and their required sets agreed on all rows. No claim about unseen tapes or transient errors.

## Cost and replay

Two identical runs each cost 169 fresh C calls (including duplicates), 8469 input bytes, 19047 messages, 1782 starts, 484 simulated retries, 12832 simulated steps, 105276 range tests and 600330 singleton comparisons over the input families. Two extra synthetic order assertions per run are separate. One light compiler driver invocation, no remote or timing. In run.txt order rows give calls, clipped cells, bytes, messages, starts, steps, range tests, all-menu fit byte tests, tape events, cuts, singleton comparisons, splits. Events, cuts and singleton comparisons are diagnostic instrumentation even on address and reverse. Table generation, allocation, serialization, storage and scheduling have no time estimates.

From here, set TABLE to the saved crates/vepo-project/src/syntax/go_trace/steps.rs at the pin. source.sha lists table, rank fixture and implementation in order. Use the exact crates in build.sh, build.log lists their combined source hashes and the compiler. Use an empty private scratch directory OUT outside the pool. Run bash build.sh "$OUT/probe" then python3.13 -B replay.py "$TABLE" "$OUT/probe" "$OUT" and compare stdout against run.txt plus inputs.bin, observed.txt and records.json. All four matched bytewise on repetition. Next test speculation with exact serial failure and proposal-limit precedence.
Evidence manifest SHA-256 dac51e820aa89641b535675b7753cffa07ebbfb8a46c42eb41983b7cd9acb042.
