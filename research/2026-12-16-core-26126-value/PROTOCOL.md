# Case study protocol

Before reading the local reports I know #26126 merged with 176 paths, 116 commits, 43 Bugbot findings and a linked #26406. The earlier static graph lost on repeated review. This is retrospective, with one deliberately selected PR.

* Prefer a consecutive pair of review rounds with intervening author fixes and a moving parent. Among eligible pairs, prefer the largest round of findings at the starting point with an identifiable next reviewed head. Also inspect a real extraction if recorded. Document any departures or hindsight.
* Freeze at that next head, after fixes but before its comments. Only use past comments, commit topology and trees available at that point to propose a scope. Validate against the next round and, separately, any later evidence. Use original comment revision, never today's GitHub remap. Distinguish reviewed heads from when pushes happened.
* Success would be eliminating identifiable redundant work relative to a competent Git user with the same data while preserving every observed relevant follow-up and required dependency. A missed follow-up defeats any claim the narrow view suffices. Compare GitHub, Git diff/range-diff and straightforward scripting. Distinguish path counts from effort or bugs prevented.
* Negative control is unrelated upstream churn between heads, which should not reopen review. A same-path upstream edit should remain visible. If the chosen window has no such case, test another window or record absence. Pin a reproducible human trial if retrospective evidence cannot show time or reviewer outcomes.
