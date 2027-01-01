# Replacement hides the old Slot in status

A second disposable fixture on the pinned build reproduced the lease crash immediately before checkpoint. In this replay `vepo status --json` reported the old path under `unreachable_slots` while `vepo slot sync` only reported no active Slot. After `vepo slot create`, status showed the replacement and dropped the old path from `unreachable_slots`. The replacement held saved bytes only. The interrupted file remained intact at the old path.

For the current runbook, inspect the scoped status and preserve verified local edits outside the Slot pool before creating a replacement. Compare the ref log and read the expected full Delta revision before applying captured changes. Checkpoint in the replacement Slot and read back the saved bytes and mode. The first fixture exercised that recovery successfully.

Consider a targeted diagnostic that directs users to status before a cold replacement. Retaining old recovery locations after replacement would require ownership validation when a numbered directory is reused. Do not infer recovery success from a clean replacement. Replay is in the [experiment](../Experiments/20261219T073510Z-slot-revision/).
