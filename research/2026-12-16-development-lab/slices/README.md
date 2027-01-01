# Take the fee rule and leave points alone

**Constructed Python example.** The two goals were combined in one edit. A rewrite replaced named fields with two expressions in one tuple, reversed their order and renamed their shared helper. The destination already has a different function with the new helper's name. See [the four snapshots](fixtures.py).

Run from this directory with Python 3.10+ and the standard library. The first command prints the ready-to-inspect destination with just the fee change. Substitute `points` to select the other goal. The second runs the replay and negative checks.

```sh
python3 -B proof.py fee
python3 -B proof.py | diff -u evidence.txt -
```

[The proof](proof.py) uses the requested field's before and after values across all legal quantities (integers 1 through 9). It finds the unique rewritten expression with the after values, checks the destination still has the before values, imports the direct dependency under a free name and runs the result. Every other field must retain its destination value. Both projections remain available from the unchanged snapshots.

**Observed in [the replay](evidence.txt)**

- At quantity 3, copying the whole change gives (fee, points) of (2, 2). Taking only `summary[1]` with its helper gives (2, 1). Accidentally using the destination's helper gives (3, 1).
- Selecting by name picks `fee()`. It passes the first eight cases but returns 0 instead of 1 at quantity 9.
- Replaying points and fee in either order yields identical source, with one copy of the shared donor helper. An independent points edit survives fee extraction and blocks subsequent points replay. An exact duplicate blocks selection with both candidate names.

A manual edit of the old fee expression plus its old helper also works here. The useful extra evidence is whether the rewrite still contains a unique behavioral match and whether the destination retained its other behavior.

This establishes equivalence only on the declared domain. Even a perfect match cannot prove historical descent. The field names and domain come from the fixture author. The script executes only trusted fixtures, assumes pure single-return functions with direct leaf dependencies and emits reformatted source. It does not handle arbitrary repositories, side effects, or partial test coverage.
