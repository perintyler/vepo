2026-12-19T15:12:17Z
# Independent challenge for actions85

Paper-only review of the actions85 plan and spine84 report. Parser executions, builds and generated visits for this review are zero. Inference cost is unknown.

## Count three different events

Define a table decision as one lookup in the actual parser loop for a specific state, symbol and stack version. Log the raw action-list length and the count after excluding repetition-shift entries, with the invariant that raw count equals filtered count plus excluded entries. Count filtered entries across the entire selected list, even if actual execution exits the action loop early. Separately count entries reached by the executor, actual version forks and actual branching reduction paths. A filtered count above one is enough for the conservative rejection. It need not imply an observed fork. A filtered count of one also does not guarantee a single reduction path. Count repeated lookups independently, including those on paths later abandoned. Include raw-zero and filtered-zero decisions as explicit cases. Keep audit counters out of the control flow being audited.

Verify exclusion against the full pinned executor before treating the repetition flag as inert. Log the execution path and skip reason to catch a path where an entry the counter discarded was actually consumed or otherwise affected execution. A calibration trace with a genuine reached competing branch is required to interpret zero observed forks elsewhere. If the adversarial inputs never reach one, the experiment leaves fork detection uncalibrated.

## Preserve raw fragility

Compute the predicate beside the executor. Keep the original list, order, table bounds and raw length for every parser operation and fragility decision. Equal projections and equal generated visits on a fresh root alone would leave an incremental reuse regression undetected. On one repetition-rescued input, pair the same retained-root parse and one paid edge with counter-only instrumentation enabled and disabled. Compare observable fragility decisions, reuse decisions, projection and total visits. Treat a counter-only run that changes any of these as a failed instrumentation control. Any disagreement between an online prediction and its own anchor trace is a separate admission failure even if the final projection happens to agree.

## Online fallback and accounting

A skip decision is final only after the retained-root run has completed all global checks and has supplied the promised result. If a late decision rejects admission, continue that same parse to obtain the retained tree and execute the established baseline edge handling from it. If the retained tree is unusable, use fresh parsing for correctness and charge it. An edge that supplies only a projection cannot become an incremental parent. Tree-demanding callers need an executed edge.

Freeze the root, request order, edits and structural equality procedure across arms. Include every parse and visit caused by online validation or rollback, and report table-slot scans, validation work and requests separately. Avoid charging both stars for an extra offline audit solely to make the online comparison look favorable. Compare each paid edge to its paired baseline edge in addition to comparing totals, since skipped visits can hide extra work on paid edges.

## Small discriminator

Use four fixed three-target stars, each with one root and two candidate edges. Take one declaration family from the previous experiment and place the editable declaration first, then last. Use the same edit lengths and surrounding declarations. Add a derivation that actually reaches a competing grammar branch and a fixed-structure low-overlap control. Freeze these before measuring. Run the same requests under raw-singleton admission, filtered-singleton admission and arm-matched ordinary incremental handling. Use the direct projection oracle on all targets and keep its visits separate from scheduler costs.

The decisive comparison is the editable-first star. A repetition explanation predicts an actual suffix raw-multiple decision with exactly one surviving entry, no other failed guard, and a paid edge under raw admission that filtered admission safely skips without an extra parse. A suffix count above one rules out a repetition-only explanation for that rejection. A filtered singleton plus a different failed guard explains a lack of rescued skips without refuting the classification of that specific table decision. The genuine-branch star must reject and pay its edges, with a trace locating the first competing branch or an explicit verdict that the proposed input failed to exercise it. The low-overlap star should show the cost of online admission when few or no edges qualify. Any oracle mismatch, unexpected traversal work on a paid edge, effective count that disagrees with actual repetition handling, or verified fork passing the complete guard falsifies the corresponding claim.
