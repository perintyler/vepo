# Optimizing a whole-file spelling index

Run from the Vepo repository with Python 3.13 and the same pinned inputs as [the independent word compiler](SPELLING_COMPILE.md).

```sh
python3.13 -B research/possibility/spelling_layout.py
python3.13 -B -m unittest discover -s research/possibility -p test_spelling_layout.py
```

## What varies

For each of 151 changed projected Rust paths, independently take the whole file from either pinned Git snapshot. A missing path supplies no words. Use bare ASCII function names occurring once within their file. Take their union across selected paths. The observation makes no assumptions about module reachability, name resolution or buildability of the resulting source. Six names present at both endpoints can be absent in between. A name moved from A to B disappears if A changes first.

Each word is fixed or enabled by a disjunction of old and new file literals. For each candidate first position, partition possible words by byte. Project the enabling clauses onto files for that class to build both the reachable keysets and the weighted score table. An empty dictionary has zero cost and requires no probes. The latent position scores then all tie. Queries follow the fixed newer lexical profile. A probe reads one byte of the query. Positive membership needs every position, while a negative can terminate when no compatible word survives.

## The two optimization problems

First choose a menu of positions per length ensuring **zero excess probes on the weighted workload in every file assignment**. Minimize the number of resident (position, byte, reachable keyset) entries, then position count. A class is charged once for each distinct reachable local set including an empty set when reachable. Each local mask extends to a file assignment. Even with correlated lengths, zero total excess requires zero local excess, so independent exact covers suffice. Separation and tie handling are shared with the independent word compiler. The output has 400 positions and 12956 entries across 80 lengths.

Then hold these particular menus fixed. Write each position's score as a constant plus an integer multilinear polynomial. A shared product tracks how many of its file literals are false. A flip updates all incident products and adds or removes their score contributions at zero crossings. Choose one polarity for each of 121 active file switches. For every used nonconstant product of degree d, charge 3 + 2d bytes plus 4 per attached score. This covers one initial count, one cumulative offset, two bytes per file link and two bytes each for the score ID and signed delta. The fixed part, including score baselines and the extra final offset, is excluded. This optimization is specific to that layout and does not jointly optimize menu ties, speed or mutable memory.

## Proof and limits

* For a polarity change, the new coefficient of a support receives contributions from every original superset whose extra bits flip. Signs agree up to the original coefficient and a common parity. Form Boolean predicates for nonzero coefficients, then OR across scores to charge each product once. Include previously absent subsets.
* Start near a good orientation to make the predicates sparse. All changes of orientation are still represented. Shared ordered decision diagrams classify signs by interval bounds and splitting. Set an orientation bit only when its preferred setting is never worse. Check unary dominance or bound the signed difference after canceling identical restricted roots. This can lose tied optima but preserves the minimum.
* Convert the remaining weighted predicates back to one polynomial. To eliminate x from G + xH add min(0,H) to G. Evaluate H only over its neighbors using subset sums, save signs, invert the minimum values, and recover the chosen bits in reverse order. Reindex the original local tables independently to check the resulting fee.
* Inclusion-maximal supports in each output keep their magnitudes. They force minimum element widths for the emitted array layout. Compare maximum zero-based ID against the largest representable ID and cumulative offsets against the full count. The returned width floors are lower bounds on maximum field values.

On these pins the optimum is **34476 bytes**, with 1452 products, 5374 links and 4843 score attachments. The all-old and all-new orientations cost 75544 and 38614. Local descent from all-new already finds an optimum. The proof uses 144323 local predicate rows and 222791 elimination rows with maximum bag 17. The work counters include discovery and verification. These counts measure different operations. No timing inference is intended.

Dense interfaces can require exponential space. A work limit raises an exception and invalidates the run. The calculation combines [arithmetic transforms](https://webhome.cs.uvic.ca/~mmiller/publications/rm2001.pdf), [decision diagrams](https://www.sciencedirect.com/science/article/pii/089054019290017A) and [bucket elimination](https://ics.uci.edu/~csp/R48a.pdf).
