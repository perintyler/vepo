# joint2 evidence audit — 2026-12-19

## Files read

- `PLAN.md`
- `availability.py`
- `raw.json`
- `again.json`

I did not need `../joint1/observer.py`. No builds or experiment runs were performed.

## Findings

The captured evidence supports the required-guard claim for the tested case. The availability slice checks repeated saved IDs in order `T,F,T`. The false case still succeeds only when all three files, including executable `guard.ts`, are available and returned. When the guard Git object is removed, all three occurrences are unavailable with a missing-object error; replacing it with another object's bytes makes all unavailable with an integrity error. Thus the explicit false result does not bypass the guard in these tested inputs. The missing-file control also fails first on `absent.ts`, before any parse results are reported.

After restoring the original object, `T,F,T` returns. I compared each `normal` and `restored` report recursively after removing only `delta_id` fields; all other fields, including status, ordered paths, digests, executable bits, tool, and report shape, are equal in both `raw.json` and `again.json`. The warm parser count is 4 for `normal` and 0 for `restored`, consistent with cached parse reuse after restoration rather than a fresh warm parse.

## Counts and limits

Both captures report 25 requests, 37 sessions/commands, and 135 occurrences; the plan's caps are 60 requests and 80 isolated CLI processes. Coverage is limited to two saved IDs (one true and one false probe), repeated in a three-row `T,F,T` batch, and the three paths `case.ts`, `probe.ts`, and executable `guard.ts`, on the captured tree-sitter path and pinned build. This does not establish behavior for other languages, tools, inputs, or unavailable-cell ordering beyond the included missing-file control.

Neither JSON capture records token usage or token cost. Those costs are unobserved and cannot be inferred from request, command, or occurrence counts.
