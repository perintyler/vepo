# Discover retention policies from two Vepo revisions

Run from the repository root with the source revisions, grammar archives
and other prerequisites of [caller retention](CALLER_RETENTION.md).

    python3.13 -B research/possibility/discover_callers.py --donor old --per-byte 1 --verify-formatter
    python3.13 -B research/possibility/discover_callers.py --donor new --all
    python3.13 -B research/possibility/discover_callers.py --donor new --keep 924 --per-byte 1/3

Each invocation constructs a policy from the source pair. It needs no
precomputed caller cuts, split indices, reference assignments or solver
outputs. The corpus, extraction rules, [byte objective](BYTE_MEDIAN.md)
and syntax screens remain pinned. The two donors define separate sets of
permitted requests. Choosing one restricts the requests, while the
implementation can still draw from both sources. A retained caller means
that its chunk is present under its reach and presence guards. The
[call filter](CALLER_RETENTION.md) checks only a subset of syntactic
relationships. Even a formatted image can fail compilation.

To reuse the extracted data and policy, put `research/possibility` on the
Python import path and use

    from discover_callers import Inventory, LearnedSelector, Optimizer, Problem
    inventory = Inventory(Problem())
    policy = LearnedSelector(inventory, "new")
    numerator, switches = policy.model([924])
    engine = Optimizer(policy)
    objective, loss, switches, retained = engine.optimize({1605: 5000}, [924])

The domain is `policy.inputs`. Supply zero-based chunk indices and
nonnegative rational rewards as in [all rewards](ALL_REWARDS.md).
Requested labels are mandatory. Additional labels can be retained.

## How the compiler proves optimality

1. Start with a positive price for each strict preference. Give its
   clauses one fresh, private positive waiver literal. Compute the signed
   consequences of requests by unit propagation, with a Boolean decision
   diagram for each sign. An implication ANDs its antecedents and ORs
   into its head. Each update is sound under exactly the input predicate
   that produced it. The all-request unit closure bounds possible signs
   since every subset has fewer premises. A forced waiver is prepaid.
2. A learned clause requires paying at least one listed price on a
   specified region of inputs. Initially there are none. In order of
   increasing size, remove regions already covered by a smaller clause.
   Simplify and split into connected components by shared prices as in
   [all callers](ALL_CALLERS.md). For a large component, condition on
   paying or forbidding its most frequent price. Recompute components in
   each branch. Choose the cheaper branch by testing the sign of the
   difference of the two sums of Boolean functions. Restrict to reachable
   regions and prune when interval bounds fix the sign. Smaller components
   use the exact hitting solver. The resulting payment is a pointwise
   lower bound since the learned constraints are necessary.
3. Propagate unpaid clauses. Track the earliest justification for each
   newly covered region. Strip false literals and discard satisfied rows
   pointwise. For every residual clause keep a predicate saying where it
   applies. OR coincident predicates. Eliminate a bit by resolving every
   positive occurrence against every negative one with the AND of their
   predicates. Drop tautologies. At any input a pivot is forced both ways
   exactly when an active resolvent fails. This proves existential
   projection and provides a reverse construction.
4. Trace a direct contradiction or empty resolvent on one failing input.
   Replay every original row with proofs of the stripped literals and
   every resolution pair. Keep the signed demand facts and all unpaid
   leaves. Their conjunction still implies contradiction even if other
   variables change. Thus whenever those facts are derived, at least one
   listed waiver must be paid. This excludes the disproved payment on that
   input, often on many others too.
5. A substitute for a direct proof must supply every physical clause used
   from that preference. Fresh private waivers allow independent choices
   even if the same substitute is chosen twice. Sharing a waiver clause
   would break this argument. For example, given false x, the clause
   (x OR p OR q) requires at least one of p and q. It cannot force q
   alone. A different strengthening drops one unpaid premise and tries
   unit propagation again. Each newly forced waiver yields a separate
   clause with the remaining premises. These clauses use independent
   proofs and cannot in general be combined by substitution.
6. With no failures, set free residual bits false and recover pivots in
   reverse, choosing true wherever a positive row needs them. Restore
   known signs. Check every hard clause, demand, price, learned obligation
   and actual preference violation by Boolean identity. The constructed
   witness attains the lower bound for every input. The reward query
   proof follows [all rewards](ALL_REWARDS.md).

This combines [implicit hitting sets](https://karthik.ise.illinois.edu/pubs/implicit-hitting-set.pdf),
[Boolean functional synthesis](https://arxiv.org/abs/2005.06922) and
[variable elimination](https://ics.uci.edu/~csp/R48a.pdf). Enumerating
one input to trace a refutation does not require constructing a software
variant. With finite domains and no resource guards, each failed pass
eliminates a distinct input and payment pair. This bound is exponential.
Elimination width, the order of decision variables and the number of
distinct activation tuples can all cause blowups. Guards abort on excess
work, including a 35-pass limit. Jointly incompatible demands fall outside
the interface. No partial optimum is returned.

## Pinned observations

| Donor | Requests | Passes | Learned rows | Joint nodes | Scalar decisions |
| --- | ---: | ---: | ---: | ---: | ---: |
| Older | 203 | 29 | 2,279 | 862 | 617 |
| Newer | 503 | 23 | 1,014 | 1,066 | 941 |

Joint nodes include two terminals. These are final sizes. For example,
the initial newer propagation constructed 105,123 nodes and cached 368,288
Apply results before compaction. The subsequent passes used 2,595,951
propagation charges and 11,001 hitting states. The older run used
3,185,413 propagation charges and 25,824 hitting states. Output JSON
separates extraction, learning, reward compilation and verification.
The numbers of request subsets are neither counts of distinct images
nor measured speedups.

Unit reward per labelled byte retained 183 older or 478 newer labels.
Both images had 134 paths and passed the two formatter checks. The
newer result had the same retained set and exact loss as the seeded
optimizer, with 249 fewer image bytes. The objective does not break
ties by total file size.
