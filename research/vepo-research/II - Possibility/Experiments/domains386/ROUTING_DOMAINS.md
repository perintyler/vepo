# Direct two-file routing domains

    python3.13 -B research/possibility/routing_domains.py
    python3.13 -B research/possibility/routing_domains.py --allow 952 1024
    python3.13 -B research/possibility/routing_domains.py --signatures
    python3.13 -B research/possibility/routing_domains.py --ranks 0 1000000000000 --moves

Use the repository root with the two Vepo projections available. DETOUR.md defines the staged lexical family. A domain is a set of representatives allowed to differ. Each representative groups switches that have to agree in every valid state. A direct route changes each difference exactly once, leaving all agreements fixed. A step can touch at most two files.

A domain is safe exactly when it contains none of the seven sets printed under `supports`. A safe answer guarantees a direct route for **every pair** in the staged family whose differences are contained in that domain. An unsafe answer includes a zero-based index into domain_pairs.json. This identifies a counterexample inside the allowed domain. An individual pair in an unsafe domain may still admit a direct route. For general navigation see OPTIMAL_DETOUR.md.

## How to use the result

- `--allow` takes representative IDs. With no IDs it tests the empty domain.
- `--signatures` enumerates all inclusion-minimal sets of coordinates whose agreement guarantees a direct route. There are 48 of size four, 114 of size five and 72 of size six. For example, agreement on 952, 1616, 1649 and 1787 suffices.
- `--ranks` takes two original ordinal addresses. It tests their difference domain and constructs a route when certified. Pair output is separate from the explicit domain query. Move lists use original switch IDs.

## Why the certificate works

Each mask in domain_pairs.json uses bit i for original switch i. For each pair verify both models, check expansion from the quotient, and exhaust all proper splices of the differing representatives. Only clauses incident on differences can change. Every such splice fails and moving all differences at once touches more than two files. Thus each listed support witnesses failure. The seven supports are checked to be incomparable.

For sufficiency, apply the two-sided progress proof of DIRECT_ROUTE.md to a hypothetical stuck wide pair. Add a clause of negated difference indicators for each support lying in the possible difference set. This preserves every stuck pair in a safe domain. At a stall, augment the move menu once with every group of remaining representatives covered by one or two paths. Propagation certifies progress in nine rounds with 95 groups plus singletons. Copy a legal group from one endpoint to the other and recurse. The new difference set stays in the same domain and strictly shrinks. On reaching width two, jump directly. Recheck each lifted move on the original staged clauses and emitted bytes.

To identify all minimal agreement signatures, intersect every obstruction by choosing at least one representative from each. Extend current sets by one member of the next obstruction and discard supersets. This implements [hypergraph transversal generation](https://arxiv.org/abs/cs/0204009). The output can be exponential even for disjoint triples. All conclusions are specific to the pinned lexical constraints. They do not guarantee a successful build or preserved behavior.
