# Repricing a family of visible source repairs

Use the environment and pinned revisions in [SOURCE_IMAGES.md](SOURCE_IMAGES.md).
The input in `effect_example.json` is a deliberately constructed stress case on
that source model. It is a static combination of real source switches.

```sh
python3.13 -B research/possibility/source_effects.py --compare
python3.13 -B research/possibility/source_effects.py --price 2 --rank 1 --compare
python3.13 -B research/possibility/source_effects.py --unit --rank 105553116266495 --compare
python3.13 -B research/possibility/source_effects.py --protect 3 --conflicts --compare
python3.13 -B research/possibility/source_effects.py --protect 3 --protect 4 --compare
```

The program compiles all potentially optimal repairs for one input. It then
chooses one price and one visible repair at that price. It materializes the
selected source and checks its fingerprint, parser results and inverse.
It never executes the mixed program. Static checks do not establish compilation
or runtime behavior.

## Choosing a price

Minimize three quantities together, keeping every tied visible change set.

1. Count changed paths once each. Repeat `--prepaid PATH` to waive particular file fees.
2. Sum positive prices on changed labelled occurrences. Defaults are byte lengths.
   `--unit` uses one per occurrence. `--weights FILE` accepts JSON with
   `mapping` equal to the input mapping and `weights` a list of positive integers
   in occurrence ID order. A custom list replaces the default prices.
3. Count physical mismatches between legal old and new representations.
   Old representatives may vary while producing the same visible input.
   The new version must satisfy the additional grounding constraints and
   preserve the observed caller activities.

`--model FILE` accepts the same input as `source_images.py`. Price indices are
zero-based in lexicographic order. `--rank` is zero-based within that price,
visiting the unchanged branch before the changed branch at each occurrence.
The default for both indices is zero. `actual` always reports the original
path, byte and physical charges. `--compare` checks the frontier prices against
a separate numeric solve without path discounts. It also checks every effect
when there are at most 512 numeric plan traces. Multiple traces may encode a
single visible effect.

For the example the union over positive occurrence priorities has
63,331,869,759,897,600 visible effects. The byte prices leave 14 winners
at seven prices. Under unit prices 105,553,116,266,496 tie at (40,54,54)
and 26,388,279,066,624 at (41,56,53). These are counts of represented
answers. The work fields separate source analysis, constraint search, diagram
construction, price evaluation and witness recovery. None measure elapsed time.

## Protecting source

Repeat `--protect ID` for zero-based occurrence IDs or `--protect-path PATH`
to preserve all labelled occurrences on that path. A prepaid path can still
be protected. Locks concern the visible source, so physical aliases may vary.
The `possible` field describes the original unrestricted family. Frontier
prices, ranks within prices and witnesses respect the protections.

If infeasible, `conflict` gives one smallest blocking subset of the protected
occurrence IDs, expanding paths into occurrences before measuring size.
It is empty if even the unprotected problem fails. With `--conflicts` the
command also counts all inclusion-minimal blocking masks by size, and counts
successful masks over just the IDs affecting feasibility. Other IDs may
affect price. On the example there are 52 pairs and four triples. Protecting
3 and 4 together blocks all repairs.

## Why it works

For an edit set D retain its minimum mismatch count f. A competitor changing a
proper subset at no greater f wins under every positive price vector because
its path set is contained and its occurrence bill strictly smaller. Conversely,
when no such competitor exists, give weight 1 to members of D and |D|+1 to all
other IDs. No competitor outside D can dominate it, even with prepaid paths.
Thus the subset test is exact for the union of potentially efficient repairs.

Compile a paired flip formula with one positive flag for each possible
occurrence change and a physical fee for each mismatch. Unneeded flags cannot
survive minimization. Clearing variables outside positive reach preserves
satisfiability and can only decrease fees and the changed set. A winning
effect therefore retains at least one witness. Products of disconnected
residuals add physical fees and union disjoint ID sets. A strict subset across
such a product must shrink at least one component, where its fee must rise
if both alternatives survived local pruning.

The zero-suppressed diagram stores ordered occurrence IDs. Missing IDs are
unchanged. Edges carry additive offsets so a common shift of every fee can
share the same subgraph. Alternatives take pointwise minimum, then remove
supports covered by cheaper or equally cheap proper subsets. At a pivot,
reduce both branches, then remove each high suffix covered by any weakly
cheaper low subset. Equal suffixes count here since the low side lacks the
pivot itself. This leaves one trace per surviving visible repair.

To query, remember the node and paid paths still reachable below it.
Future charges depend only on this state. Drop dominated suffix prices and
add the counts of equal-price branches. Rank and selection walk those same
branches with the remaining bill. The search keeps assignments separately
from the projected diagram. At a choice take a branch realizing the exact
support and fee. At a product route changes by disjoint component masks.
This recovers a physical pair without a second solve. With `--compare`,
an independent solve also pins the selected output and checks the bill.

Locking IDs preserves every surviving support's subset competitors. Skip
the corresponding changed branches during pricing. In the failure diagram
a lock requires failure of the unchanged branch alone, while a free ID
requires both branches to fail. Its shortest path to failure, allowing
only requested locks and paying one for each lock used, gives a minimum
conflict. Counting successes accounts for omitted free variables. Unioning
minimal conflicts of the low branch with those of the high branch extended
by the current lock, then dropping supersets, gives all minimal conflicts.
This second diagram can also grow exponentially.

For repeated queries reuse `EffectFamily` and construct `EffectPrices` with
the same ordered chunks. Diagram width depends on occurrence order. Pricing
can grow exponentially in the number of paths crossing a split, and Pareto
sets can also grow exponentially. A resource refusal returns `unknown`.
The bounded checks target this research model.
