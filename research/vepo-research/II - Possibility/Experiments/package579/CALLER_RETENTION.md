# Choosing which caller chunks to keep

Run from the repository root with the pinned snapshots and grammar archives
used by [the screened median](SCREENED_MEDIAN.md).

```sh
python3.13 -B research/possibility/caller_retention.py --keep 429 952 1425 1700 1845 --verify-formatter
```

Use `--all` to require all 50 chunks. With no selection the solver can drop
any caller. The JSON lists allowed indices in `requests`. A request requires
presence, and an omitted request permits either outcome. To run many queries
construct `r = Retention(Problem())` once. Then `r.index.query(ids)` returns
the exact numerator and an XOR patch relative to `r.index.reference`. For
actual attached bytes use `r.select(ids, Work())`. The denominator is the
number of distinct maps in the original voter population.

## What the inputs mean

The instance binds a fixed workload to Vepo snapshots
`6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b` and
`d6036f206787580a4b0f6d8548b43e1579589ecf`. The 50 zero-based indices are
the callers with a missing provider in at least one of 43,995 selected
representatives from the [budget experiment](DONOR_BUDGET.md). This list
is supplied as input. The present objective minimizes uniform mean labelled
byte loss with no donor budget. The older budget experiment uses a weaker
candidate policy.

Tree-sitter collects free functions and [direct calls](https://doc.rust-lang.org/reference/expressions/call-expr.html)
with plain ASCII path spellings. Bare calls look in the same file. Qualified
calls use the conventional module paths from the import screen. For every
request with known providers of the same spelling and argument count, require
one such provider if every donor containing that call has one. A caller with
reach and guard both true implies both the provider file's shared reach and
the disjunction of provider guards. The verifier checks the shared reach
before factoring. 2,375 supported requests yield 917 additional rows including
overlaps, bringing the list to 4,021 rows.

This is a syntactic policy. Generic call syntax, methods, aliases, shadowing,
types, conditional compilation and macro expansion are outside the guarantee.
Chunks with local parse errors may lose records. Inspect parser flags in the
output. The chosen image is reparsed for filtered inventory agreement and
round-tripped through the attached ordinal index. Formatter checks are
optional. Compilation and behavior remain open.

## Global proof from local checks

`retention_proof.json` is a 7,171-byte proof for this instance. It supplies
the workload, a reference assignment, ten diagrams and 270 conflicts.
The checker reconstructs the clauses and voter counts and verifies all claims
before answering. The compact size excludes source data, inferred counts,
code and working memory.

* Each strict preference has positive weight equal to its chunk length times
  the absolute difference between its present and absent voter counts. Paying
  for every violated preference plus the sum of unconstrained minima gives
  exact loss. Each conflict names requests and preference IDs. Unit
  refutation with the requests and preferences enforced proves at least one
  payment necessary. Six proofs split on switch 1627 and refute both signs.
* Group conflicts by shared payers. Every group has conditions in at most
  one input block. Independent minimum hitting costs add because the sets
  of payers are disjoint. Recompute them for all 274 local inputs and check
  the zero-request bound against the reference. Each block contributes the
  difference from its own zero-request minimum.
* A nonzero node ID is a one-based row index, with the last row as root.
  A row stores the request ID, low and high child IDs, then a list of switch
  positions to XOR on the high edge. Zero is the terminal. Recover high-edge
  costs from the difference between two prefixes completed with zeroes and
  check every local path's sum. Low edges are free.
* Verify every local patch's actual cost and requested labels. Each changed
  variable belongs to one block. Every hard clause has a fixed true literal
  or a block satisfying the clause under every local patch. Each nonconstant
  request literal belongs to its own block. Each strict cost depends on at
  most one block. Thus arbitrary combinations remain feasible and achieve
  the summed lower bound. In particular the 33 untoggled requests are always
  satisfied. The argument covers all 2^50 inputs, with 17 effective inputs.

The 21 internal nodes encode both cost and a chosen optimum. For comparison
there are 24,576 distinct optimum numerators, so a diagram storing whole
scores only at terminals needs at least that many terminals. A fresh solve
and proof discovery cost substantially more than a query. The verifier uses
the supplied decomposition and certificate. It does not discover a new
certificate on other revisions. Neither block width nor conflict count has
a general polynomial bound. Related methods include
[implicit hitting sets](https://karthik.ise.illinois.edu/pubs/implicit-hitting-set.pdf)
and [edge-valued diagrams](https://mpedram.com/Papers/kluwer_evbdd_chap.pdf).
