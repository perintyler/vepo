# Minimum loss for every subset of supported newer callers

From the repository root run

    python3.13 -B research/possibility/all_callers.py --keep 924 1605 --verify-formatter
    python3.13 -B research/possibility/all_callers.py --all --verify-formatter

Build once in Python with `selector = Selector(Retention(Problem()))`.
Call `selector.model(required)` with zero-based chunk indices from
`selector.inputs`. The result is the loss numerator and one canonical
assignment. Divide by `selector.seed.problem.a.total` for mean labelled byte
loss. Omitted inputs are optional. No uniqueness guarantee.

This targets Git `6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b` to
`d6036f206787580a4b0f6d8548b43e1579589ecf`. See [caller retention](CALLER_RETENTION.md)
for the syntax filter and dependencies and [byte median](BYTE_MEDIAN.md)
for the loss and voter population. The decision inputs are the 503 newer
caller chunks with supported direct calls. Each retained caller needs both
its reach and its presence guard. Calls whose binding or arity falls outside
the filter have no such guarantee. Formatter acceptance, when requested,
applies to the returned image. Compilation and behavior remain open.

## Why each output is optimal

1. Express the objective as the sum of independent preference minima plus
   positive penalties. Append the same payment literal to every clause
   of a given preference. A failed preference therefore implies payment.
2. Give each demand one Boolean variable. Propagate hard units over all
   subsets as shared ordered decision diagrams. Each inference ANDs the
   prerequisites and ORs the result into its consequent. Induction over
   insertions proves soundness. The full input has a consistent unit
   closure, so any derivable sign on a subset occurs there. This orients
   possible implications once. Compulsory payments can be prepaid.
3. Reuse the verified seed conflicts. In `caller_cuts.json` each additional
   pair lists signed physical conditions and zero-based preference IDs.
   When those signs hold, at least one of the listed preferences must fail.
   Check this by imposing all those preferences and deriving contradiction
   directly or under both signs of switch 1627. Activate a row when all
   its conditions have been derived. Missing cuts only weaken the bound.
4. Disable rows where any payer was prepaid. Delete a residual payer
   when a strictly cheaper set covers all rows containing it. A solution
   using that payer can always be improved by this replacement. Recompute
   replacements after each deletion. Merge equal rows by OR, prepay
   conditional singletons, and repeat. Every step preserves the minimum
   for each demand subset. Prepayments survive residual deletions.
5. Separate rows by shared payers. Input variables may overlap freely.
   Within each component cofactor the tuple of distinct row predicates.
   At a terminal solve the active weighted hitting problem. Return one
   payment bit per payer and combine child outputs by the decision variable.
   This constructs the exact minimum for the relaxed problem on each input.
6. Propagate unpaid preference clauses and fill remaining switches from the
   reference. Treat this completion only as a proposal. Check every hard
   clause, demand implication, conditional hit, compulsory payment and
   actual preference failure by diagram identity. The upper witness now
   attains the lower bound everywhere. A failed check aborts construction.

This combines [knowledge compilation](https://arxiv.org/abs/1106.1819)
and [implicit hitting sets](https://karthik.ise.illinois.edu/pubs/implicit-hitting-set.pdf).
The extra hints came from following failed completion proofs back to
hard consequences and unpaid preferences. Some used a two-way split.
The build rechecks all hints and needs no experiment logs. Neither diagram
size nor the number of distinct active constraints has a polynomial bound.
The construction guards are specific to the pinned revisions.

## Scale and controls

The shared output graph has 1,056 nodes including terminals, with 2,136
switch and payment outputs. The 2^503 input contracts can map to the same
output. Construction allocates 105,123 nodes in the initial proof phase
and 31,498 in the compacted phase. The 420 additional hints occupy 10,160
bytes. The residual solver visits 1,344 tuples and calls the hitting solver
194 times. These figures exclude upstream parsing, marginals, seed
verification and the original conflict discovery. They are operation counts
and representation sizes, with no claim of an elapsed-time speedup.

The all-required map retains 503 callers in 135 paths with 3,895,011 bytes
at mean loss 2,065,989.3080190234. Both formatter controls passed. For
arbitrary rewards on the earlier 422-input domain, see
[caller rewards](CALLER_REWARDS.md). The present selector answers mandatory
queries on the larger domain.

Run the focused tests with

    python3.13 -B -m unittest discover -s research/possibility -p test_all_callers.py
