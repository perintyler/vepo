# Translate maximal caller sets

A maximal caller set is one that can occur and admits no additional caller
under the same rules. Each such set fixes the entire caller vector. For an
original maximal set, find a maximal set under the [grounded import and
declaration checks](GROUNDED_CALLERS.md) with the fewest changed caller
labels. This measure counts individual additions and removals equally.
It omits the physical cost of changing the rest of the files.

Use the pinned pair and local prerequisites in [caller retention](CALLER_RETENTION.md)
and the offline reader in [grounded callers](GROUNDED_CALLERS.md). From the
repository root run

    python3.13 -B research/possibility/translate_callers.py --ordinal 0 --verify-formatter

The JSON output includes the complete histogram of nearest distances,
the selected caller changes, both caller indices and both attached image
ordinals. The target gets the optional formatter checks. Each ordinal
is zero-based with false before true. Preserve the returned `mapping`
digest with an index. Use `--mapping DIGEST` to reject a different mapping.
To query many sets, build one `Translator` inside the reader context and
call `select(index)` repeatedly. Use `audit(index)` to recover and validate
physical assignments and reparse the selected images.

## What gets computed

1. Project the two clause systems onto positive caller selectors. Each
   selector implies both physical conditions of its caller. Resolve hidden
   variables, retaining positive parent clauses for reverse reconstruction.
   Merge equal negative links at a partial cutoff and again at the end.
   The formula sees each group only through OR, so a maximal set takes
   every group member or none. Expand both conflict families onto a common
   refinement and charge each group its number of callers.
2. Order the common bits by traversing the joint elimination tree. A
   downward closed family's maximal high branch consists of maximal high
   suffixes. Its maximal low branch keeps maximal low suffixes outside the
   high family. These antichains permit ranking by exact subtree counts.
3. At each pair of frontier nodes compile the least future distance as
   a function of the source suffix. For each legal input bit compare the
   costs of the legal output bits pointwise, including their mismatch
   costs. Resolve ties by preferring a change at the first differing
   decision. Restrict each transition by its winning guard. Check every
   accepted source path symbolically for target membership and zero excess
   over the computed optimum.
4. Pair paths through this relation. Whenever equal current inputs require
   different outputs, retain minimal sets of input coordinates on which
   the paths differ. Previously observed bits must hit every such set.
   Repeatedly schedule all available outputs. If blocked, find a closed
   obstruction and branch on which of its bits to read in advance. This
   minimizes the number of fixed advance observations for this tie rule.
   The seed observations are available from the start and their outputs
   can wait until the end.
5. For each output, choose a smallest additional fixed support from
   available bits. Project all input paths onto that support, the current
   input and the required output. Verify the two output classes are
   disjoint. Minimize the worst number of additional tests within this
   support by trying increasing decision depths. Check every reachable
   table entry against the resulting program.

The diagnostic command knows the full input ordinal. It validates membership
before using the partial tables. The decoder's individual tests see only
the scheduled inputs and the advance observations. Group representatives
in `advance` and `schedule` are zero-based caller IDs. The frontier order
for indexing can differ from the observation schedule.

## Scope

Only the original caller vocabulary is priced. A different physical
completion with the same callers has the same charge. Maximality and
optimality are relative to the two pinned syntax models. A recovered
image can still fail to compile or change behavior. Search and diagram
construction can be exponential. Guard exhaustion returns `unknown`.
The histogram counts original maximal caller sets once each, regardless of
ties, physical multiplicities or the cost of building the translator.
