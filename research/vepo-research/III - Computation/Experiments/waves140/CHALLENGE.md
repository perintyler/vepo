# Independent scheduling challenge

2026-12-19T17:57:01Z

The proposed rank (successes left, outstanding count) cannot identify rows ready to submit the same list. It also cannot guarantee that an adjacency-based scheduler sees every fusion opportunity.

Start with eight paths and two successes per row. In three rows, let the first five requests fail at their first path, with the same deterministic path choices. Each reply eliminates one path and leaves no pending healthy records, so the synchronized rows reach three unknowns with two successes left. At that state the exact expected costs for first widths 1, 2 and 3 are 27/8, 15/4 and 19/4 respectively, by the hazard139 recurrence. In particular, width 1 is forced. Let its path be available on all three rows. Each then has one success left and must submit the other two paths in full. Call the common order B, C.

On rows one and three let B be unavailable and C available. On row two let B be available and C unavailable. The next ready lists are [C], [B], [C]. The middle row owes the record for B even though the failure at C certified its availability. All three ranks are (1, 1). The first and third rows can share a request even if the rank's tie order places the middle row between them. The middle row requires a different list. Copies of the first mask are permitted across the independent fixtures in the model. If sampling without replacement within an epoch, two rows with distinct masks already suffice to show that rank equality does not imply list equality.

Compute each row's exact next action with the same deterministic choices as the independent baseline. Bucket ready rows by the full ordered path tuple and any request options that must be common. Dispatch a bucket as one request, map each reply back to its originating row, and recompute that row's next action from its own state. Rank can prioritize among buckets. Bucketing fuses all identical lists in the ready set, including lists from different ranks. The row-wise sequence of submissions and replies is preserved by induction, so on every fixed mask the realized submitted positions and success budget agree with the baseline. Permuting the unknown paths can preserve expected planner cost under exchangeability while changing the realized trace, so use common path ordering in both schedules if canonicalizing actions.

The proof concerns ready lists and row-local request semantics. It does not imply a wire reduction on every fixture or rule out additional fusions under a different dispatch order. One independent paper review. Inference usage unknown.
