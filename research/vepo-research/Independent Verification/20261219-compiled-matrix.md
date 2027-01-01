# Independent four-arm receipt audit

All 24 entries in the evidence manifest verified. The source manifest digest matched the registered value. Every full revision matched across the source, build and comparison receipts. Each arm's binary hash in the build receipt matched the ancestry receipt. The summary supported the two common observation fingerprints. The two direct work logs supported the filtered test totals and counters.

The comparison sorts the conflict side by its normalized `delta_id` field, where the fixture has replaced the exact ID with labels such as `delta:L`. There is no separate alias column. Checking the raw receipts found that the same actual side order, L then R, happened in every arm. The matrix therefore does not establish the effect of reversed raw side order between runs. The fixture separately validates exact-ID sort order within each run. These details do not change equality for the received four arms.

This fresh review rechecked shared evidence and comparison code. It did not independently compile or replay the binaries. Inference cost was unmeasured.
