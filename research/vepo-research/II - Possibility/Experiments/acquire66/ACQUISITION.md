# How many additional file checks are enough?

Given a catalog of proposed variants, buy the smallest fixed batch of file
checks that still supports a requested volume of independent choices after
up to two negative outcomes. Select the actual file menus after the answers
arrive. Every selected combination must obey the lexical rules and worst
edit ceiling of [the catalog](CATALOG.md).

From the Vepo root, with the pinned histories available and CPython 3.13.12,
run

    python3.13 -B research/possibility/acquisition.py research/possibility/acquisition021.json --target 1000000000000 --extra 20 --failures 2

The result identifies 93 keys under plan ID
aa06a311fde64c04810725af5c981a69f5b3d68bf4ab32459e61369c3546c2a5.
Each key is a pair [path, local mask]. Its local bits are ordered as in
CATALOG.md. The manifest has 296 free choices and 170 proposed checks on
151 changed paths. It binds the sources, offers, constraints and partition
through a fingerprint. It does not authenticate the sources of the labels.
The 17 previously flagged paths stay fixed at their reference projections.
The other 134 require an affirmative Rust syntax receipt for each allowed
choice. Free choices are supplied assumptions. Empty bytes denote absence.
This is a research fixture, with no inference of compilation, object
retention or whole-program correctness.

The command does not invoke a parser or install candidates. To select a
product, repeat the command with --answers pointing to a JSON object with
fields "plan" (the exact plan ID) and "positives" (the list of confirmed
keys). Include a key only if the required check passed on that exact file
projection. Omissions are unavailable, even after two reported failures.
Unexpected keys, duplicates and mismatched plan IDs raise an error.
If more than two keys are missing, selection may still succeed. Supply
--address to decode a zero-based position in the recovered product. Save
the product ID with that address. Plan and product IDs have different uses.

## Python

With this directory on the import path and the manifest loaded as spec

    from acquisition import Catalog, Planner

    catalog = Catalog(old, new, target, spec["offers"])
    planner = Planner(catalog, spec["optional"], expected=spec["identity"])
    plan = planner.plan(10**12, extra=20, failures=2)
    if plan is not None:
        product = plan.recover(answers["plan"], answers["positives"])
        if product is not None:
            mask = product.decode(product.volume // 2)
            files = catalog.family.materialize(mask)

The caller supplies old, new and target as maps from paths to bytes.
The catalog and planner are trusted in-memory inputs. Treat them as
immutable. Each check costs one regardless of file size. A plan returning
None means infeasibility. An interaction left after filtering raises
ValueError, since the remaining solver assumes independent file menus.

## Method

1. Decompose the forbidden rectangles as in CATALOG.md. Compute a frontier
   of attainable costs and volumes inside each node. Propagate a frontier
   of compatible choices outside each node in reverse construction order.
   Copy contexts at alternatives. At products multiply by the sibling's
   frontier and add its costs. Merge contexts from all uses of a shared node.
   For each original leaf submenu, find the best context fitting the cost
   ceiling. This includes rows dominated locally that may uniquely carry an
   option. Saturating a submenu at fixed price and active constraints keeps
   every forced option. The same slack bound holds inside and outside since
   either can be replaced by its minimum independently.
2. Discard every option whose maximum inclusion volume misses the target.
   No restriction on available keys can make an excluded option useful.
   Check the union for residual rectangles. This fixture retains 129
   proposed options and 202 free ones with no surviving rectangle.
3. In a file some optimal batch buys the cheapest prefix. Substitute a
   cheaper item and transpose its identity in every possible failure set.
   The original witness still fits after substitution. Given a local
   number of failures the worst case loses the cheapest purchased items,
   decreasing counts simultaneously at all local ceilings.
4. Compile a decision diagram over pairs of purchase and failure counts.
   A label holds remaining edit budget and required suffix volume. A
   price c offering x choices consumes c edits and reduces the remaining
   requirement from v to ceil(v/x). Keep the disjunction of nondominated
   labels, pruning by an all-available suffix upper bound. For fixed purchases
   intersect the suffix languages across allowed local failure counts,
   debiting failures from the allowance. This shares purchases while allowing
   a separate allocation of edits for each full outcome. Minimize total
   purchases on the resulting graph. The count is over price-prefix vectors
   after pruning and folding constants.
5. Recover using the confirmed domains and the original rectangle solver.
   The absolute ceiling uses the all-offers minimum plus the requested slack.
   Restricting availability cannot decrease that minimum.

|Allowed failures|Checks in a smallest batch|Qualifying prefix vectors|
|---:|---:|---:|
|0|74|1059124494712|
|1|82|35582254736|
|2|93|570753024|

These numbers compare static batches on the example. A separate experimental
adaptive policy needs 87 worst-case checks at two failures. The CLI handles
fixed batches only. Query counts exclude discovering the model, any prior
checks, native batching and solver work.

## Bounds

Use trusted bounded inputs. Catalog limits apply. Extra edits range from 0
to 32. The inclusion pass permits 100000 circuit nodes and 2000000 context
checks in addition to the catalog work limits. After pruning and folding
constant free factors the diagram accepts up to 32 paths. It caps frontier
subproblems at 150000, retained label charges at 1 million, constructed
nodes at 180000, edges at 2.5 million, intersections at 250000 and price
transitions at 5 million label-option pairs. Limit exhaustion raises
OverflowError. These counters exclude snapshot reads, object overhead and
hashing. The algorithm can require exponential space.
