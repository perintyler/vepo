# Address attached source maps by their exact bytes

From the assigned Slot, with the same Python 3.13 and checksum-verified local grammar archives as [the item Atlas](SOURCE_ORDINAL.md), run

```sh
python3.13 -B research/possibility/attached_ordinal.py --check --ordinal 1000000000000
```

The indexed population has about 2.29408 × 10^392 distinct observations. The command prints the exact count. Pair every zero-based ordinal with its mapping ID. The order differs from the item Atlas because many full maps can have one observation.

```python
from attached_ordinal import Attached
from line_edits import read_snapshot
from visit_route import REFS

a = Attached(*map(read_snapshot, REFS))
visible, model = a.select(10**12)
assert a.rank(visible) == 10**12
files = a.atlas.materialize(model)
```

Import from the research/possibility directory. The visible dictionary maps paths to bytes. The second result supplies one legal completion, including choices on paths outside the observation. The ranker accepts the exact visible dictionary alone. Keep the index and returned model unmodified during use. The index caches one interval at a time and is intended for trusted bounded inputs and a single caller.

## Observation

Use the same 2,182 item switches and lexical constraints as [the source proof](VISIT_PROOF.md). Query conventional main.rs and lib.rs roots under crates/*/src. Follow the pinned unindented outlined-module declarations and path override in visit_route.targets. Each path contributes its exact bytes once, even on repeated declarations. Absence at a root is observable. Requested children must exist. Detached paths, tests outside src and other projections outside src are omitted. No mixed Rust is built or executed. This is a lexical traversal and gives no binding, syntax or behavior guarantee.

## Why one rank per observation works

1. Recheck injectivity on each file as in the item Atlas. Collapse switch equivalences. Eliminate every representative with no occurrence under src by [resolution](https://minisat.se/downloads/SatELite.pdf). Store the positive parents. Traversing this elimination in reverse, set a bit true exactly when some positive clause needs it. An opposing demand would contradict the corresponding resolvent. Include even representatives absent from the clauses.
2. Each queried file determines all its local switch values. An occurrence in any queried file makes its representative visible. The observed values determine the whole traversal, because each next request is decided by the bytes already seen. Changing only hidden bits cannot affect the observation. Compile the visibility tests both as ordered decision diagrams and as functional Boolean gates.
3. To canonicalize a hidden bit choose a signed literal t and prefer it false. In each clause containing t, check whether any other literal could still depend on a later hidden choice when this pivot is hidden. Disregard the clause if a known literal satisfies it. In particular, a previously fixed pure choice satisfies its preferred literal whenever hidden. The generator proves the needed exclusions with the visibility diagrams. Seven rounds order all 1,108 conditional representatives. When a clause would otherwise fail, t is forced true. Otherwise setting t false preserves every clause. These decisions are identical across extensions of the same observation. Induction gives a unique legal canonical completion within src. A residual cycle aborts the construction.
4. Count only fixed points. For a hidden true pivot require at least one forcing clause whose other literals are false. The original clauses imply the converse. Impossible witnesses can be removed using previously proved defaults. Only 136 pivots still need conditional decisions. Expand the small residual disjunctions and keep both implications of each reach gate. Each input has a unique gate extension.
5. Split both ways on each hint, compile the 17 residuals with integer bucket elimination and use reverse conditional counts for ranking as in the item Atlas. Each canonical assignment determines exactly one attached map. Even a split on a hidden canonical bit therefore gives disjoint observations between the two arms. The mapping ID binds the original Atlas, rules, lift archive, gates, conditioned orders, sizes and version. The full check recomputes all interval counts, both ends of each interval and a digest of the resulting images and lifts. It also checks both donor observations.
6. To rank a byte map, [match in parallel](https://www.cin.ufpe.br/~paguso/courses/if767/bib/Baeza_1992.pdf) at LF boundaries. A set bit marks a matching prefix length in lines. Shift and intersect with token positions to consume a line, and union the previous boundary set to permit skipping an optional chunk. Recover choices backward. Reconcile shared switches, fill missing bits by the canonical rules, lift to a full assignment and verify exact equality after traversal. An invalid map is rejected.

The static projection onto every src path has about 3.99 × 10^17 times as many distinct results. The dynamic count took more work. Recompiling the 17 intervals once used 3,700,344 diagram Apply calls, against 1,856,547 for the static projection with its own split order. The largest construction reached 199,782 of 200,000 permitted live nodes. Rebuilding intervals for additional queries incurs additional work. Caps abort on excess. These counts exclude Python integer costs, grammar work and allocation overhead and imply no timing result.
