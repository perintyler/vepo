# Which abandoned cursor query merits a second look?

**Reopen the shelved query for review.** In this constructed SQLite example it alone returned the required pages on both probes among queries we could evaluate. Keep the pre-tenant schema unresolved. These are observed results on invented states, with no inference about real branches.

Today's test requests up to three events for tenant a after event 1, ordered by timestamp then id. Events 2 and 4 share its timestamp. Event 3 is later. Expect `[2,4,3]`. Copying the test body into each state and running it with local helpers finds the current bug, but gives four green results.

| State | Local result | Same question? | Today's helpers on original query | After event 4 |
|---|---|---|---|---|
| Current timestamp filter | Fail [3] | Yes | Fail [3] | — |
| Shelved pair comparison | Pass | Yes | Pass | Pass [3] |
| Old fixture | Pass | Unknown | Fail [3] | — |
| Old matcher | Pass | Unknown | Fail [4,2,3] | — |
| Pre-tenant schema | Setup error | Unknown | Unknown | — |
| Shortcut | Pass | Yes | Pass | Fail [] |

The old fixture moves event 1 from timestamp 10 to 9. Comparing the inserted rows and actual cursor exposes a test that no longer exercises ties. To check the assertion independently, feed both matchers every page of zero to three ids from the five seeded ids, including repeats. The set matcher accepts five extra permutations among 156 pages, including the observed wrong order. An unsupported column prevents setup even with today's helpers. No schema repair is silently included.

**Simplest useful alternative.** When the fixture and matcher can be carried over directly, run today's helpers on each original query. This gives the same actionable shortlist here. The comparison adds an explanation of which existing greens to distrust and a concrete failing page for the weaker matcher.

**Counterexample.** Even an identical question can be insufficient. The shortcut requires both a nondecreasing timestamp and a larger id. Every desired id exceeds 1. Ask the survivors for the page after event 4 and the shortcut loses event 3. Passing both cases warrants review only. Enumeration covers pure matchers on this finite domain, and row equality can reject harmless fixture changes. Schema compatibility beyond the demonstrated columns and arbitrary test dependencies remain untested.

From this directory run the built-in checks and compare the complete observations with [evidence.json](evidence.json).

```sh
python3 trial.py | diff -u evidence.json -
```

[trial.py](trial.py) uses only the Python standard library and fresh in-memory databases. [Notes](NOTES.md) record the plan and environment.
