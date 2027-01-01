# Budgeted consensus of visible repairs

Run from the Slot root with the [source spectrum](SOURCE_SPECTRUM.md) prerequisites.

```sh
python3.13 -B research/possibility/source_consensus.py
python3.13 -B research/possibility/source_consensus.py --delay 2
python3.13 -B -m unittest discover -s research/possibility -p test_effect_consensus.py
```

Every distinct visible change set in one distance layer gets one vote. Distance is the minimum physical switch count over admissible old aliases and new realizations. Candidate and voter sets use the same layer, by default the most populous. Only candidates must meet the labelled byte budget. The objective minimizes the sum H of symmetric difference sizes to all voters, then the labelled byte bill B. A labelled byte charge sums occurrence prices and can differ from a file diff. The population is a constructed family. Votes express no observation about user preferences.

For the example the script uses a 65536 byte cap and a suggested ceiling of 434.05 mean disagreement. Use `--budget`, `--hundredths`, `--model` and `--distance` to change the query. The hints in GUIDE were learned on this same fixture. They are performance inputs, with no answers, ranks, counts or exact losses. The first split asks whether occurrence 400 changes. On the absent side split on 1464 and then, if also absent, 1275. Each integer leaf supplies a price multiplier in units of 10⁻¹⁰ mean disagreement per byte. Any well-formed tree partitions the candidate layer, including when signs are equivalent or fixed. The Layer API accepts any such tree with up to 16 leaves and a nonnegative price per original occurrence in the original order.

## Why a successful answer is exact

1. Rebuild the distance spectrum. Reverse the requested coefficient through its labelled circuit. At a product each child receives the outside count times the number of opposite assignments at the complementary degree. At a sum the alternatives are disjoint. At a literal accumulate its number of full derivations. Each variable has exactly one sign per output, so sign counts sum to the layer size N for every variable. If occurrence j changes in f voters, its local H charge is N−f when selected and f otherwise. This is [reverse differentiation](https://arxiv.org/abs/1301.3847) with coefficient shifts. The electorate stays fixed across splits.
2. For each leaf minimize aH+bB at every proof and relative degree after forbidding opposing signs. Fixed occurrences add the same bill to all candidates and zero loss. The root slack is a times the integer loss cutoff plus b times the remaining budget minus the scalar minimum. A negative slack excludes every eligible candidate. Every split spends the difference between its scalar minimum and the parent minimum. Pass the remaining slack to each child, maximizing over incoming offers. Induction from the root keeps every eligible derivation. The scalar is a lower bound. An unsupported budget optimum can escape all [weighted sums](https://coral.ise.lehigh.edu/~ted/files/papers/BICRIT2.pdf).
3. In surviving states, combine children by exact bill addition. Add counts across disjoint choices at the same minimum pair and multiply across disjoint domains. Keep strictly improving losses with increasing bills. At equal degree a cheaper suboutput with no larger loss could replace a discarded one in any optimal context and improve the pair. Thus all optimal pairs and their full multiplicities survive. Up to two distinct representatives travel with each count.
4. Select the best pair across the exhaustive partition and sum matching counts. Finding any result under the suggested H cutoff proves that all better or tied feasible results were covered. An empty bounded search establishes only that both limits cannot be met. The script checks representative ranks and reconstructs physical witnesses and source images. These checks do not establish executable behavior.

The exact mean is `disagreement / population`. When the cheapest winning bill equals the cap, every minimum-loss solution attains that bill. Otherwise `loss_ties` is withheld because a costlier equal-loss alternative may have been dropped. The field `lex_ties` always counts the returned pair. On the example the mode is 426 and the two winners each change 441 occurrences across 90 paths. Their symmetric difference contains 464 and 467.

## Limits

For a fixed compiled circuit the vote pass is linear in the visited degree states and degree splits. The scalar pass repeats per leaf. Exact bill tables are pseudo-polynomial for integral budgets. Products can require quadratic work in the table length. With binary prices, independent choices trading each extra unit of price for one unit less loss at powers of two can give exponentially many distinct nondominated pairs in the general additive problem. The compiler itself is sensitive to elimination order.

The default guards include 2 million outside states for voting, per-leaf limits of 2 million candidate products and 250000 retained records, 80000 temporary distinct bills per state, bounded integer sizes, periodic process memory checks and operation counts. A guard yields `unknown`. Work counters separate compiler, votes, leaf scans, candidate products, retained records and direct audits. An astronomical population size is never a measured speedup.
