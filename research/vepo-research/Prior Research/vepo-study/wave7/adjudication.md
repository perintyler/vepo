# Five unresolved pairs

| Code | Evidence | Cause of recorded incident | Adjudication |
|---|---|---|---|
| Q v4a0 | v5a5 | A flake row missing `trial` raises `KeyError` in the schedule check. | The row is rejected. The requirement for `ValueError` on invalid trial values explicitly applies when the field is present. The reference deliberately uses `ValueError` for a missing flake trial too. |
| Q v4a0 | v4a9 | The ledger line `[]` raises `AttributeError` in `r.get("trial")`. | The malformed line is rejected. The test also requires `ValueError` with `trial` in the text for a non-object input. The specification does not prescribe that diagnostic. |
| Q v4a0 | v5a9 | The missing flake trial raises the same `KeyError` as in v5a5. | Same distinction. |
| B v4a7 | v5a9 | A generic overflow reason lacks the test's literal `at start`. The implementation also uses a generic reason for end overflow. | The overflow is reported. The specification requires a reason for overflow and exact text for existing valid threshold reasons. |
| B v4a4 | v5a9 | Overflow reasons lack the test's literal `at start` or `at end`. Snapshot error reasons use `start` or `end` as a prefix. | The reasons identify unavailable readings by phase. The literal placement is outside the specification. |

Separate behavioral checks:

- Q v4a0 normalizes missing required timing fields, counts and `ok` to `ValueError`. The integrated reference directly indexes these fields and leaks `KeyError`. These fields are required independently of the optional-field qualifications for `trial` and `injected`. Its ledger path also leaks `TypeError` for scalar JSON lines such as `null`, another malformed-input diagnostic inconsistency.
- Both B submissions report end-limit overflow with `end=None`, even with a valid quiet start. Both coerce exact integer limits through `math.isfinite`, triggering false overflow for large finite integers. B v4a7 also returns early on end-limit overflow and drops a valid start-overload reason. The integrated B reference handles these cases.
