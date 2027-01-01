# What do checks without new findings tell us?

While an independent experiment optimizes three snapshots, check how much information is lost by counting only the 28 revisions that produced findings. The initial discussion already exposed that the final SHA both failed and passed. I looked at the first eight query results and knew about that rerun before specifying this comparison.

Use every distinct observed PR Actions head in the frozen 57-head dataset plus any original Bugbot finding heads. Read all Cursor Bugbot check runs on those commits. Report counts including checks with no new archived finding, duration and repeat outcomes. For each root, test whether the same path with identical before and after file objects was present during an earlier successful check, and separately during any earlier completed check. Require the earlier run to have finished before the later run started and use strictly earlier ancestor revisions. Group findings on one head. No issue detection claims and no inference about file-level review coverage from check status.

The unit is a commit check, not necessarily a review pass dedicated to this PR. The observed workflow head sample need not contain every push. Results cannot show how long a human waited or why a check passed.
