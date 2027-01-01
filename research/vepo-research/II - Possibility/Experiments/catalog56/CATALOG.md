# Independent file choices with exact worst-case budgets

For a finite menu per changed path, select a nonempty subset per path.
Maximize the product of subset sizes subject to two guarantees.

* Every combination satisfies the lexical clauses from line_edits.py.
* Its total insertion/deletion distance to the target is within the budget
  (LF records, a substitution costs two, missing files contribute zero records).

The result is one optimal Cartesian product. It is a subset of the feasible
space. Combining choices from separately optimized products is unsafe.

## Example

From the Vepo root, with the three pinned Git histories available and the
same CPython 3.13.12 matching behavior, run

    python3.13 -B research/possibility/catalog.py research/possibility/catalog021.json --extra 20 --address 853298675712

The manifest names two endpoint trees and a third target. The command
reads their crates/**/*.rs projection, verifies the catalog fingerprint and
prints the global hunk mask at a zero-based address. No candidate is
installed or executed. The manifest is an input fixture. Its digest binds
the three byte maps, hunk groups, exact selected record streams and clauses.
It does not authenticate the author or attest to any parser outcome.

The example permits 462 file variants across 151 changed paths. A prior
Vepo 2bb27f6 syntax experiment froze 17 paths with issues to one reference
version and selected only positively checked Rust projections on the other
134. Empty bytes represented absence. The command uses those explicit
menus. It does not rerun the parser, establish future object availability
or certify compilability. The reference is the 021 witness in the private
native50 experiment. The additional menu is from freeze53.

| Extra edits | Worst total | Independent addresses |
|---:|---:|---:|
| 0 | 12243 | 16 |
| 11 | 12254 | 188116992 |
| 20 | 12263 | 1706597351424 |
| 32 | 12275 | 16588126255841280 |

With the example's unpinned +20 product, expect product ID
e5c0fa731ea86a157651814933aaaab7a22f205d4c5f077b55561c8d99fed20d.
Persist this ID alongside an address. Different pin sets or budgets may
change the product. Addresses need not carry over even between tied optima.

## Python API

From this directory, with old, new and target mapping paths to bytes

    from catalog import Catalog

    catalog = Catalog(old, new, target, offers)
    frontier = catalog.solve(on=0, off=0)
    product = frontier.best(extra=8)
    if product is not None:
        address = product.volume // 2
        mask = product.decode(address)
        assert product.encode(mask) == address
        source = catalog.family.materialize(mask)

Supply offers for exactly the changed paths. List integers whose bit zero
selects the second endpoint at the first differing hunk of that path. Duplicate
values are deduplicated. Use the full global hunk numbering for the on and
off bit masks, command-line --on and --off, and products returned by the
solver. Pins cannot overlap. Contradictory pins are rejected and infeasible
conditions return an empty frontier. Zero changed paths yield one address.

For each solve the base cost is the least attainable cost **after** pinning.
An extra budget is relative to that value. Use 0 through 32 or pass None to
best for the maximum volume without a cost cap. Intermediate budgets above
32 are unsupported. The worst cost of the returned product can be smaller
than the requested ceiling. To preserve an absolute ceiling after pinning,
subtract the new minimum before calling best and check the supported range.

## Proof and limits

An unsatisfied clause requires all its literals false simultaneously.
Intersect the falsifying subsets within each file, retaining a forbidden
rectangle over the files. A product avoids a rectangle exactly when some
participating file excludes all of its local bad choices. A local maximum
distance on every file can occur together, hence the exact worst cost is the
sum of maxima, including the constant contribution from unchanged paths.

On current domains drop impossible rectangles and remove coordinates
covering the entire domain. An empty rectangle description prohibits every
assignment. A single coordinate prunes its bad values. Iterate until stable
and solve disconnected components separately. At a branching file, a
submenu affects the other paths only via the set of incident rectangles
that some selected value can hit. Drop unhit rectangles, project hit ones
by removing this file and solve the remainder. Process values in price
order, taking unions of the active rectangle sets. At equal threshold and
active set, taking the union of realizing submenus preserves the active
set and maximizes cardinality. This computes all required local tradeoffs.

For independent parts add costs and multiply volumes. For alternatives
take the maximum volume at each cost. Dominated points can be removed.
At any node it suffices to retain points within 32 of the local minimum.
A product adds nonnegative child excesses, while alternatives shift each
branch's excess only upward. Separately retain the cheapest point attaining
the unrestricted maximum. One packed witness expands to numeric variants
per path. In sorted path order, the first path is the least significant
digit. Mixed-radix division and multiplication are inverse because the
global bit groups partition the hunk mask. The solver checks the final
volume, all forbidden rectangles, pins and worst cost for each product.

Search can be exponential even with two file domains (maximum-edge
biclique). Work limits raise OverflowError. Use trusted bounded inputs.
Each snapshot allows at most 10000 paths, 16 MiB and 15000 records per
path. Input menus allow 256 changed paths, 16 listed variants each and
600 distinct variants total. The alignment budget applies. Other limits
include 50000 search states, 4 million box incidences during propagation,
500000 profile updates, 300000 retained points and 5 million convolution
pairs per solve. Counters exclude input acquisition, hashing and Python
object overhead. They are not wall-time or total memory bounds.
