# Synthesize a median of the attached byte maps

From the assigned Slot with the inputs in [Attached ordinal](ATTACHED_ORDINAL.md), run

```sh
python3.13 -B research/possibility/byte_median.py --verify-formatter
```

The default candidate family requires a measured local syntax condition on reconcile.rs. Omit `--verify-formatter` to use the frozen result without invoking rustfmt. Add `--without-local-cut` to optimize over the original family. Use `--ordinal K` to select another zero-based optimum. Pair each ordinal with the corresponding mapping ID. The output also gives its ordinal among all attached maps.

For programmatic use, import from research/possibility in the same environment.

```python
from attached_ordinal import Attached, read_snapshot, REFS
from byte_median import Medians

a = Attached(*map(read_snapshot, REFS))
m = Medians(a)
image, full = m.select(10**12)
assert m.rank(image) == 10**12
assert a.select(a.rank(image)) == (image, full)
```

Use unmodified objects in one reader. The returned image maps attached paths to bytes. The full assignment supplies one legal extension to the item family. No mixed code is built or executed.

## What the score means

Give each distinct original attached map one vote. Label each byte by its path, stream chunk number and offset. Charge one for each label present in exactly one of two maps. Identical text at distinct positions can have distinct labels. The alignment comes from the pinned item streams. No probability model of developer preferences or runtime behavior is assumed.

A candidate minimizes the sum of distances to all voters. The JSON reports that integer as `total_loss`. Divide by `population` for the mean. A chunk of length b present in v of N maps costs bv if omitted and b(N−v) if present. Its cheaper choice is a preference with penalty b|N−2v| for violating it. Ties drop out. Keep exact integers even for nearly even votes.

## Counting preferences

Each occurrence requires its path to be requested and its guard to hold. Both have signed literals in the existing gate representation, allowing constants. Across 1923 nonempty chunks there are 1115 distinct pairs of different variables. For 971, a binary clause makes one joint cell impossible. Row and column totals then determine the other three. For each remaining pair, either an interval pins one variable or the pair shares an elimination bag. The implementation checks this during construction.

Use a [downward sweep](https://arxiv.org/abs/1301.3847) on the same bucket products used for addressing. For a variable and its separator, the archived product counts the subtree. Summing out that variable gives the separator message. Divide full separator counts received from the parent by this message to recover the outside multiplicity on positive support. A zero message requires zero full count. Multiply by the archived product to recover full counts on this bag. Restrict to the requested positive literals and sum, doubling for each skipped free coordinate. Marginalize to every child separator. Refine three of the 17 intervals for memory limits and add disjoint counts. Check each original interval size and the full digests for singles, pairs and signed occurrences.

The reference run used 4341554 forward and 16070829 reverse diagram Apply calls plus division, summation and pair work. It peaked at 193977 live nodes in one construction. The index can abort on a cap. The 393-digit population is a count of represented outcomes. It provides no timing comparison.

## Certifying the minimum

Trace unit propagation with a set of preference IDs attached to each reason. A contradiction implies at least one of those preferences must lose. Remove redundant members and search for another conflict after setting aside all members of this one. This is a restricted [hitting set](https://karthik.ise.illinois.edu/pubs/implicit-hitting-set.pdf) method. A second propagator verifies each conflict in isolation.

Disjoint conflicts give additive lower bounds. When each cheapest loss is unique, equality forces exactly those losses. Constrain every other strict preference to win. A nonempty residual diagram proves attainment and counts every optimizer. Rank and select use its conditional counts. With weights 2, 3, 2 on three preferred units and constraints excluding adjacent pairs, a disjoint conflict gives only 2 while the true minimum is 3. The program declines the shortcut on failed attainment or a cheapest tie.

## Scope of native validation

Under rustfmt SHA-256 `c62df63e460313be5b330d02ee95735fb170f5e57f7211606bc145ce3c09f9a5`, edition 2021 and empty configuration, the standalone skip-children check rejects exactly variants 4 through 7 of the 16 reconcile.rs projections. They combine a leading old item and a second inner doc block, triggering [E0753](https://doc.rust-lang.org/error_codes/E0753.html). Require switch 2006 to imply 2005 on candidates. Bind the rule to the original mapping and all projection hashes. Voters stay unchanged.

With this cut the proof uses six groups. About 8.68 × 10^71 maps minimize the mean at 874099.947438 labelled bytes. Without it the minimum is 873749.280772. The optional verifier rechecks the 16 variants, then reports batch and recursive formatter outcomes with exact emitted path coverage for the selected map. Success on a minimizer establishes the same optimal value with those added requirements. The count covers only the candidate constraints, including the local cut by default. A pass gives no type, binding, build or test guarantee.
