# Ordered regions with repeated decisions

`optimize_zones([(x,a,b), (y,c,d), ...], header=H, extra=E)` takes
one pair of token words per distinct name. It returns a minimum-cost
plan in the prescribed order, allowing repeated tests. A single-word
tuple is literal. Each stage costs H and each named stage an additional
E. Charge positive integer token weights in all stored words.
Observation is exact output on every Boolean assignment. Reads have
no effects. The unrestricted optimum is at most (k−1)H cheaper for k
positive, and agrees exactly when H=0. Both charges may be zero.

Across any between-stage boundary separating the first i names from
the others, the change of length on the left depends only on the left
inputs and is the negative change on the right. Hence it is constant.
Negative shifts consume a common suffix of the preceding product.
Positive shifts consume a common prefix of the following product.
Each pair extends by these shared contexts. Any incoming and outgoing
shifts in range that leave both lengths nonnegative crop two subwords
from this extension. They are actual contiguous pieces of every target
output and the pieces tile each row, even if a shift crosses several
regions. Optimize each layer with all incoming and outgoing shifts at
once. Between-stage boundaries suffice even with literal headers.

Minimize headers minus fixed weight since twice the uniform mean
emitted weight is stored weight plus fixed weight. Equal token pairs
extend fixed runs or begin new runs. A prefix-minimum tree finds the
cheapest dominated source or completed run that can reach a point by
one test. Sources, sinks and equal pairs suffice since consecutive
tests of the same name can merge. For input size N including stage
count, and M total sources, sinks and matching pairs in the extended
rows, expected O(N + M log(N+2)) work and O(N+M) space under constant
token operations. Repetition can make M large. The event cap raises
OverflowError without claiming an optimum.

## Why arbitrary interleaving has limited value

In a competing plan immediately before a literal token let f count
earlier literal tokens. Let p_j(b) count tokens emitted by earlier
tests of j at setting b, and D_j(b) the target arm length. Define

    z_i = f + sum_{j<=i} max_b (p_j(b) − D_j(b))
            + sum_{j>i} min_b p_j(b).

Here z_0 ≥ 0 and z_k < 0 since even the longest relative prefix
leaves the current token. Assign it to the first negative index i.
Each z_i is nondecreasing in time, so these indices never decrease.

For each i with assigned tokens take the entire competing span from
the first through the last of them. Fix smaller names maximizing at
the start and larger names minimizing at the end. This span fits in
arm i at both settings. Its start relative to the left boundary is at
least z_(i−1) at the start. Its end relative to the right boundary is
at most z_i just after the last token, still nonpositive. Retain its
tests of i and specialize all others to constants. Fill any missing
prefix with one test of i if such a test preceded the span. Otherwise
that prefix is constant and joins the first literal. Use the symmetric
rule at the end. Between retained tests, constants join literals or
are absorbed into a test when no literal was present. A region with
no assigned token takes just its original pair if essential, else
constant text, likewise absorbed or merged.

This pays at most the old test count separately for every essential
name, retains all old literal weight and splits literal stages at
most k−1 times. Inessential names can first be specialized. A constant
target needs at most one literal. Thus only the stated extra literal
headers can be lost. No claim of strict loss is known here.

## Scope and proof checks

The projection above implies unrestricted global optimality for H=0 even with an arbitrary test surcharge and unboundedly many Boolean names. It is constructive even given an interleaved competitor and does not expand the truth table. At least one original test pays for a constant nonempty output with no original literal token. Each surviving literal header can otherwise be associated with a fragment containing an old literal token by absorbing runs that contain none. The number of splits is bounded by one less than the number of nonempty spans, when positive. For a common arity d, storage instead equals d times the uniform emitted mean minus (d−1) times literal weight. The projection proof works unchanged, even with different per-name test prices at least H. The implementation and sparse complexity claim are binary only.

Sol boundary verified the full-product crop argument and sparse recurrence. Sol additive verified projection and extended to common arity. The position sweep uses comparison sorting, expected linear-time token indexing in the total extended input, and a prefix-minimum tree. Total extended input lengths are O(N+M) as the common contexts also appear in boundary ranges. At the final layer use the rightmost sink to pin the final boundary to shift zero. Compare [Eppstein, Galil and Giancarlo on sparse dynamic programming](https://ics.uci.edu/~eppstein/pubs/EppGalGia-IAWS-91.pdf#page=1). The projection and shared boundaries address reordering decisions in a family of exact output functions.

A different route fails. Even if a common prefix is attained as a whole output, stripping it from a linked function can destroy realizability. See strip.md for the independent three-stage counterexample from Sol strip, valid even for a prefix of a read-once product with realizable complementary suffix. Our own seed 790 strip.py found a separate distinction in 15 eligible probes. After removing a, the two nonempty singleton words abbba and baa must interleave to abababba. At least five runs are needed by shuffle DP, exceeding the original three tests. Empty baseline forces positive one-arm stages, so this is a lower bound on tests after stripping.

## Replay

Guarded op 3221 from e268bcc0a3077f2eddaa5a22641b1c256c0c2035f121a973c2768dc2f557fb91 to 8094fa25134ae959b0da54e7471d14b5541ed5af4f57ee6c1e440bea53a47ee0. CLI MCP clean 2bb27f6 same as checked upstream. Explicit Slot 19 sync. Verified 158 retained and three added paths by saved bytes and executable modes, with MCP digests for additions. Scoped vepo check ran fmt only and reported lockfile advisory. Direct Python 3.13 unittest suite passed 89 (direct.txt). As in 78, saved research/delta-algebra first on provider PYTHONPATH with python3.13 -B -P. oracle.py, free.py and panel.py replayed identically.

* For H positive oracle.py compared all 729 triples over empty or one binary letter per arm and 4,250 random triples or quadruples seed 791 to unrestricted 75. All outputs and optima matched. 979 also agreed with independent recursive ordered search. Ordered matched 140,676 token pairs with 59,302 boundary occurrences and 677,527 tree visits. Unrestricted used 2,854,226 complementary cells and expanded 492,620 states. Additional 1,024-name fixture with unique interiors selected 3,072 stages using 1,024 matches, 2,048 boundaries and 10,240 tree visits. No enumeration of its assignments.
* free.py called 75's internal solver at zero fixed header (the public entry validates positive H). All 729 triples and 1,250 random two to four-name controls seed 792 matched unrestricted optima and all assignments. The ordered method used 25,557 matches and 20,480 boundaries versus 586,063 cells and 73,999 expansions. These are different operations. No timing comparison.
* Git panel as 78, except three regions split after floor(n/3) and twice that stage count. H=T=41, four plus line bytes, all eight assignments checked, 71/71 exact unrestricted optima under the caps. Against three whole pairs even for constant regions, modeled storage fell from 507,443 to 297,164 with all 71 improving. Reads fell 213 to 126 overall, increasing on four cases. Ordered used 49,295 matches, 12,053 boundary occurrences and 439,936 tree visits. Unrestricted used 1,636,410 cells and 5,739 expansions. Same candidate bytes 1,999,775 and alignment cells 399,992. Provider read 1,591 blobs, 48,886,358 bytes. Synthetic decision bindings, no claims about deployed build or coordination savings.
* Usage after sync showed 210 MCP and 8,014 CLI commands, unchanged single known missing read. Retention audit alone reads both versions of each of 158 files. A mode-aware diff of two immutable Deltas could eliminate this multi-call check.

Independent Sol zones gives an additional exact case with positive H. If some optimum has components of at most two names in the intersection graph of their first-to-last test intervals, it can be sorted. Freeze outside each component. The two names in it must give the ordered product in the target with common outside prefix and suffix removed. Peeling preserves that order. After consuming the shorter first arm as a common prefix the residual first arms are empty and r. A further common prefix p starts both second arms and rp, hence rp=pr′ and we strip p by rotating r and trimming both second arms. Reverse for a suffix. Apply 78 locally and unfreeze since the component uses only its own names. Then apply the same operation to adjacent inverted runs until sorted.

Next exploit the H=0 case via actual binary encoding of decisions and implicit literals. Determine when independent optimization completely removes the need for coordinating boundaries.

Evidence manifest SHA-256 f140e948e47065ae9440e9dbc4c74460f07742188a73899989828f0a57730ff7.
