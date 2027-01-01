# Which approval needs another look?

**Reopen R12 on S2.** In this constructed example, zero retries now means disabled. Only an omitted count should inherit three. Amend T7's acceptance criterion, change C5's expected result from 3 to 0 and replace F1 (`n or 3`) with F2 (`3 if n is None else n`). Rerun the zero and omitted cases on that new combination before requesting review. Keep R11 as history for the archived S1. R13's omission rule still holds on S2. Neither approval automatically transfers to the replacement.

## Walk the evidence

Run in this directory with Python 3 and no dependencies.

```sh
python3 walk.py | diff -u evidence.txt -
for node in D1 T7 A8 F1 S2 C5 R12; do python3 walk.py "$node"; done
```

[Source and fixture](walk.py) · [Captured output](evidence.txt) · [Notes](NOTES.md)

The turn A8 explains why the agent used truthiness. The same fallback appears in two states. In the archived one, parser P1 converts zero to missing before the fallback runs. P2 preserves zero. Only P2 with F2 returns the corrected pair of results. This is a replay of four toy expressions, with no project build.

## Which links were worth keeping?

- **Find the review.** Searching review prose for “zero retries” found R11 and R13, missing R12. A four-column table of review, state, rule and observed value gave the same answer as the full walk. It encodes the same associations. A reader could also inspect all three records manually.
- **Defend the answer.** Removing any one of R12's citation, C5's state or C5's rule made R12 unknown. All runs originally passed with 3. A green result alone cannot distinguish them. Removing any ticket or turn link lost the documented rationale while preserving the review and repair recommendations.
- **Choose a fix.** Losing either component of S2 prevented a justified replay. A two-column component list per state suffices here. Keep the review table and the component list. Add the turn history when someone needs to know why F1 exists.

The [deletion matrix](evidence.txt) hides one link per row. Missing facts stay unknown. The prototype assumes one cited check per approval, distinct stable rule IDs and an externally supplied current state. It does not infer missing associations by elimination. **Counterexample** — swap the valid citations for R12 and R13. The tool confidently reopens R13 instead. An accurate citation at review time matters more here than a longer chain of references. This synthetic result says nothing about how often real citations are accurate or how well broader search would do.
