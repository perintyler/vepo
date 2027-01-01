2026-12-19T14:25:56Z

# Independent paper challenge

Inference cost unknown. This audit uses the axes70 plan and the spans63 and piece65 reports. The examples below are logical instances of the score representation.

## Orientation bound

Each score has at most two unit-charge rank intervals. Under whole-run alignment, a single interval contributes to the slope pair, in units of 30, by (1,0), (0,1), or (1,1). Thus each score has both coordinates in {0,1,2}, and a difference has coordinates in [−2,2]. A positive common multiplier of a difference preserves its orientation. Divide each nonzero pair by the gcd of its absolute coordinates and canonicalize the sign by making the first nonzero coordinate positive. Exactly eight unoriented directions remain: (1,0), (0,1), (1,1), (1,−1), (1,2), (1,−2), (2,1), (2,−1). A zero slope is a constant test.

The bound is sharp for the local representation. A single run supplies each axis and a single interval spanning both runs supplies (1,1). Subtracting the second run from the first gives (1,−1). Add one single-run interval to a spanning interval to obtain (2,1) or (1,2). Two copies of one single-run interval minus one copy of the other give (2,−1) and, after sign normalization, (1,−2). This establishes representability of directions. A trace-level claim requires evidence of reachability.

## Exact compression and hole bound

For each direction ν, set t = ν·(x,y). Substitute the signed gcd and any scaling into the scalar affine test before applying rounding. On integers, a strict upper bound t < r becomes t ≤ ceil(r)−1 and a strict lower bound t > r becomes t ≥ floor(r)+1. A required equality fixes t to its root and a denied equality removes its root only if that root is integral. Conjoin all such bounds and deduplicate the excluded offsets. Intersect the resulting slabs with the count box, omitting each excluded lattice line. This set equals the conjunction of the recorded scalar tests wherever their arithmetic and lexical premises hold.

For a direction ν, let L and U be the extrema of its projection on the box. With two nonempty runs of sizes m and n, this projection contains every integer from L to U. The axis and unit-coefficient diagonal cases follow from adjoining consecutive integer intervals. For a coefficient of magnitude two, consecutive choices of that coordinate translate the interval supplied by the unit coefficient by two. That interval has at least two integer points, so consecutive translates leave no missing integer. A negative sign can be removed by reflecting the corresponding box coordinate. If an axis has width zero, count attainable projected values directly.

Within a final slab [a,b], let D be the number of attainable offsets and q the number of denied equality tests in that direction. A successful anchor leaves at least one offset admissible, so the number of distinct retained holes is at most min(q,D−1). A required equality reduces D to one and leaves no holes. This is sharp under the affine representation by denying equality at each of any min(q,D−1) chosen offsets other than the anchor's offset. A normal's box width is |ν₁|m+|ν₂|n. The eight widths sum to 9(m+n), an upper bound on stored distinct excluded lines across the eight slabs. This sum counts lines per direction before removing redundancies induced by other directions. It gives no lower bound on storage for an optimal joint encoding or on parser-reachable holes.

## Failure cases and conditional guards

Take one editable slot in each run and the sole recorded predicate x+y≠1, anchored at (0,0). The point (1,1) also passes. Any integer interval containing both passing projections 0 and 2 contains the forbidden offset 1. The two nonempty binary runs give the smallest such box. Keeping only the anchor-side interval instead drops the valid point (1,1). Independently, x>y distinguishes (1,0) from (0,1) despite equal LF totals.

Conditional unsigned arithmetic must be justified on the domain of the earlier tests. For example, let an earlier test retain x≥1 and let the current unsigned gap be x−1. The signed representation of the gap is valid throughout the retained domain. At x=0 the machine gap wraps, so a certificate that removes the earlier test while reusing that justification can accept an incorrect transcript. Retaining all earlier constraints, or proving their consequences over the replacement domain, preserves the implication. Check multiplication bounds before interpreting a wrapped product as an affine function. If a guard itself restricts membership, retain its exact constraints and account separately for any directions outside the bounded slope family above.
