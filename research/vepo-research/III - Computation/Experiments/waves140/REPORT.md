# Executing the stochastic planner over live Vepo vectors

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Clean installed 2bb27f6 SHA-256 b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6. This implements hazard139's [cascade](https://proceedings.mlr.press/v37/kveton15) decision problem across rows. Eight synthetic commits, eight original files and eight guarded batch edits per fixture, each replacing all files with distinct malformed Go programs. Fixed Git prerequisites and independent private object absence controls only. Require every singleton plus both ordered full reports. Unknown healthy and private-error payloads, with exact missing-object attribution checked against the guarded full IDs and digest table. No historical replies used for acquisition.

## Execution

At each row track unknown paths, confirmed readable but unresolved paths, observations and remaining successful appearances. Use exact expected-position actions with up to two successes, resolving fresh paths first in index order then pending ones. A failed row records the failure and moves earlier fresh positions into pending. Compare independent requests, simultaneous wave groups and groups ordered by decreasing success budget then decreasing outstanding count. In each group bucket identical ordered lists before calling native. Sol gave a counterexample to relying on rank equality alone. The fixed-epoch and row-local response assumptions imply by induction that grouping cannot alter a row's history. The client checks the complete ordered history, per-row budget and output.

Two private fixtures. Seed 140 partitions all 256 masks into 32 groups of eight for exact uniform single-row statistics. Masks within a group are sampled without replacement, so no assertion of statistical independence of scheduling costs across rows. Additional controls include uniform all present, all absent, alternating masks and distinct single errors.

## Per-run uniform portion

| policy | positions | prefix attempts | calls | row appearances | sent bytes | reply bytes |
|---|---:|---:|---:|---:|---:|---:|
| unrestricted singleton |2048|2048|256|2048|145920|596705|
| one-success retry |7424|3840|797|1279|147848|540386|
| two blocks |4352|2816|788|1504|140595|568061|
| optimal row planner solo |3774|2480|1503|1503|176784|621560|
| same planner by waves |3774|2480|884|1503|144826|575135|
| same planner by rank |3774|2480|835|1503|142456|571460|

All six clients matched all 2880 per-destination results per run including controls and the rotating cold checks. Both full schedules agreed. Each warm client parsed 64 files in the uniform portion and exposed 1024 private errors. The exact planner hit its predicted submitted total. Table construction and use populated 66 states and considered 169 actions, with 1503 realized row decisions per optimized arm. Prefix attempts are logical. Bytes count the measured UTF-8 streams including newlines. Planner CPU and final assembly are outside those counts. The unrestricted policy wins on positions and calls but exceeds the per-row success budget. Under the cap rank uses fewer positions than two blocks but more requests and bytes. On distinct single losses two blocks also won positions 88 to 90.

## Unused sharing

The union of all ordered request traces across the entire status cube induced a directed acyclic graph on 96 distinct ordered lists. The sum of distinct lists per mixed snapshot was 697, leaving a possible reduction of 138 calls over rank. This observation motivated a new test. A causal optimal executor needs that graph before learning any status. Using observed future histories would invalidate that claim.

Python 3.13.12. Run python3.13 -B run.py "$OUT/new" "$(which vepo)" "$L" "$OUT/payload1.json" in a fresh private directory, with bind61 helper L. Repeat independently, then python3.13 -B check.py payload1.json payload2.json. Per fixture 141 direct launches, 5757 requests, 35328 target-path occurrences including controls, 594 object withdrawals and restorations verified. Plans, exact revisions and response histories retained.
Evidence manifest SHA-256 367aaab16f042930992b3908141633b3f31075f76d58d9c683ca14c347feeb2e.
