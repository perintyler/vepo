2026-12-19T13:47:43Z

# Independent paper audit

Let `T` be the baseline LF mask, `F` the flip mask and `A0,A1` the low and high planes of one score. Coordinate `i` contributes `30*(1-2*T[i])*(A0[i]+2*A1[i])*F[i]`. Every operand must use the same baseline and coordinate indexing.

For operands `A,B`, the mask `L` of coordinates with multiplicity `A<B` is `(~A1 & B1) | (~(A1 ^ B1) & ~A0 & B0)`. Swap the operands for the mask `G` of `A>B`. Write `P=(G & ~T) | (L & T)` and `N=(L & ~T) | (G & T)`. These are the positive and negative coefficient masks of the difference. For a mask `M`, let `w(A,M)=popcount(A0 & M)+2*popcount(A1 & M)`. With signed arithmetic and `v = A.v - B.v`, the extrema are

    lo = v + 30*(w(A,N & ~T)-w(B,N & ~T)+w(B,N & T)-w(A,N & T))
    hi = v + 30*(w(A,P & ~T)-w(B,P & ~T)+w(B,P & T)-w(A,P & T))

Taking `F=N` or `F=P` attains the corresponding endpoint. Compute absolute score bounds with a zero second operand. Separate bounds on the operands can lose exact cancellation, such as when both operands carry the same variable charge. Keep the masks unsigned 64-bit, including complements, and cast bases and weighted counts before subtraction. Strict, non-strict and equality decisions then use the same endpoint rules as cost58. For equality, preserve its conservative refusal when a nonconstant interval contains zero, including when zero lies in a gap.

For addition, carry from the low plane is `c=A0 & B0`. The new high plane is `A1 ^ B1 ^ c` and overflow is `(A1 & B1) | ((A1 | B1) & c)`. Check overflow before using the result. A single coordinate with weights 3 and 1 exercises carry out despite a zero result in both planes. For row differences, forming a plane from `X & ~Y` requires `Y & ~X` to be empty. A coordinate in that latter mask would reverse the assumed coefficient sign. Check both conditions on the whole word, including bit 63. Both restrictions can cause additional declines compared with dense cost58 even when a subsequent comparison would cancel the problematic coefficient. Admission parity on the 18 families needs measurement.

Keep score range checks at the same intermediate operations as cost58. Check the mathematical baseline independently of the native unsigned result, including the multiplication in a row charge. Keep rejection sticky. For the threshold test use the joint difference interval, require a nonnegative lower bound, require a nonzero unsigned factor, and require `hi <= UINT_MAX/factor` before multiplying. Include a gap of 2^31 with factor two, a factor that wraps to zero, and products equal to the threshold. Preserve the original recovery branch and short-circuit evaluation on the concrete baseline. A rejected path may continue for diagnostics only.

## Incremental controls

Hold the byte input, coordinate mapping, parser settings, recovery and diagnostic extraction fixed. In the copied-anchor control, edit a separate copy of the common old tree for each target. For multi-site targets, account for each edit and compute its old and new byte and point coordinates in the intermediate document. In Gray traversal, edit the retained tree against the immediately preceding text. Charge any bridge from the chosen anchor to start the traversal and count bridge parses if there are any. Confirm both traversals visit the same requested inputs, including their anchor treatment. The one-bit property only holds for adjacent vertices of the complete Gray sequence. Filtering or reordering it can require multiple edits. A refused or mismatching incremental diagnostic is evidence to retain alongside the direct labels.

Count anchor construction once per strategy, symmetric reuse of any answer already computed at the anchor, tree copies, edits, parse invocations, generated lexer transitions and diagnostic work under consistent definitions. For symbolic refusals include both the attempted symbolic run and the direct fallback for the requested answers. Give the incremental controls the same starting anchor and family workload. If multiple anchors are scored independently, show totals per anchor before aggregation and avoid charging a shared cache to only one side. State which instrumentation events are comparable across methods and report affine operations, word operations and copy or edit work separately. Diagnostic parity and step savings cannot establish elapsed savings.

Paper-only audit. No experiments or builds run. Inference cost unknown.
