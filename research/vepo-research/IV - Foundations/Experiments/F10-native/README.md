# Verification capacity of small change portfolios

Use Python 3.13 from this checkout. The planner enumerates masks and probe combinations exponentially. Each bit represents one proposal with one owned path. Legal probes form a downward-closed family supplied by the caller. A portfolio is the set to diagnose. Its members need never merge into one release.

    python3.13 -B research/foundations/test_capacity.py -v

From this directory try the following.

```python
from capacity import plans, choose, diagnose
from portfolio import named_cover

legal = [m for m in range(64) if not (m & 7 and m & 56)]
pool, value, waves = choose(plans(legal, [1, 1, 1]), [1, 2, 3, 4, 5, 6])
assert (pool, value) == (63, 21)
bad = 8
assert diagnose(waves, lambda probes: [int(bool(m & bad)) for m in probes]) == bad
assert named_cover(legal, pool) == (7, 56)
```

Each wave has a fixed number of slots. A binary probe reports whether any member fails. The planner assumes at most one bad proposal and no interactions, changing inputs or observation errors. A first nonzero response signature identifies a class contained in one legal probe. With r slots left at most 2^r members can be distinguished there. Conversely, binary numbering of that class realizes the bound because every subset is legal. Follow the all-clean branch to assign each proposal to its first wave. Removing already cleared members preserves every later first-hit signature. This proves completeness of the enumeration. Use only witnesses from plans on the same mask indexing and legality. An inconsistent oracle may silently return a wrong answer.

## Native research bridge

Run the fixture from the root of the assigned Vepo Slot on base d6036f206787580a4b0f6d8548b43e1579589ecf with the clean 2bb27f6 CLI matching the hash in native_trial.py.

    python3.13 -B research/foundations/native_trial.py

This creates a disposable repository with the checkout as a read-only Git object alternate and synthetic proposal revisions. It creates private composition refs and checks selected Python sources with Vepo syntax. It issues hundreds of subprocess calls. No proposal code is executed. UUIDs, revision IDs and temporary paths can vary.

For another trusted disposable store use `Session(repo, [(full_id, path), ...], legal)` from portfolio.py. Pass an isolated env and executable as in the fixture. The session leaves fresh composition refs in that store. Use regular UTF-8 Python text on distinct logical paths. Only observed text and executable flag are compared. Trust the pinned CLI, repository and full immutable ID/path binding. The syntax digest is checked for shape only. No symlink, file kind, byte encoding, malicious receipt or object integrity guarantee. Require per-path labels to be stationary across admissible contexts.

- `session.named(pool)` returns a bitmask of all observed syntax issues using a minimum disjoint cover. No fault-count promise.
- `session.binary(waves)` simulates one-bit observations on the same labeled receipts, under the stronger promise above. A second fault can alias a singleton.
- `Refused` means abstain. Discard any partial trace as a solution. No inferred answers after a failed acquisition. Counters record attempted calls, requested files, validated targets and verified file labels.
- Every probe here has a single target. Native processes run serially even for a simultaneous wave. No comparison to a multi-target invocation, incremental parsing, build correctness, validated software value or wall time.
