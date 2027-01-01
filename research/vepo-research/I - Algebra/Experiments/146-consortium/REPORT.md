# How many comparisons establish agreement among independent replays?

Take k evaluators of the history of CHECKPOINTS.md. All start equal.
On each step every evaluator preserves all keys outside the common
allowed frame and can independently replace any key inside. A chosen
comparison checks the entire typed snapshot of two evaluators at
one revision. Require agreement among all evaluators at all revisions.
Agreement with a trusted reference implies correctness relative to it.
Without such a reference, identical mistakes can pass.

## Temporal connectivity

For each lifetime [a,b] of a key after a possible write, form the
undirected graph on evaluators using passing comparisons anywhere
in [a,b]. All these graphs must be connected. Each comparison there
establishes equality of that key throughout its lifetime. Connectivity
gives equality by transitivity. If disconnected, change just this
key on a component of evaluators throughout just this interval. This
passes all selected comparisons. No time order within the interval
is required. The initial common values require no tests.

It suffices to check the inclusion-minimal intervals from
checkpoints.line. Process them by increasing right endpoints. Keep a
maximum spanning forest of past comparisons weighted by their times.
For every possible left endpoint, the forest edges at least that
recent have the same connected components as the full suffix, by
descending Kruskal. Newer edges therefore need only be processed
together with that forest. consortium.check implements this test.
The retained past graph has at most k−1 edges, excluding storage for
input, kernels and incoming batches.

## Exactly separable costs

Suppose one fixed connected network of pairs is available at every
revision. Pair e at time t costs c_e p_t with nonnegative integer
pair prices and positive integer time prices. The exact optimum is

    minimum spanning tree cost under c × minimum checkpoint cost under p.

Buy the same cheapest tree at every optimal checkpoint. For the lower
bound use the integral lifetime packing of AUDITS.md for snapshots
only, with capacities p_t. Charge each comparison's c_e to every
packed interval containing its time, counting multiplicity. This
never exceeds its price. Each such interval contains a connected
graph, so its bill reaches the minimum spanning tree cost. The sum
matches the construction. This proof generalizes to requiring a
fixed family of feasible edge sets closed under adding edges, with
the minimum spanning tree replaced by its cheapest feasible member.

## Hard even with a single paid time

[Gupta, Talwar and Wieder §3.2](https://arxiv.org/pdf/1404.3768)
give the underlying Set Cover star construction for multistage graph
maintenance. Our extra restriction is that availability across
obligations must be induced by actual comparisons at **one instant**
inside the lifetimes of a single shared history. Arbitrary short-lived
scenario-specific edges cannot be assumed.

Give m elements numbered 0 through m−1 lifetimes [i,i+m] by writing
one key at i and again at i+m+1. Only paid probes are unit edges at
m−1 from a root evaluator to each set evaluator. For each i, split
the main evaluators into the sets containing i and the remainder
including the root. Within each part choose a spanning tree. For each
tree edge uv make one private auxiliary evaluator w. Offer free
comparisons uw at i and wv at i+m. Window i sees both, joining u and
v. Every other element window sees exactly one of them. It therefore
attaches w without joining u to v. A free spanning tree at 2m covers
the post-reset tails without entering any element window. Connectivity
in each element window now requires exactly that a bought set covers
that element. This preserves optimum price and implies NP-hardness.
The two-endpoint construction also realizes arbitrary partitions
of the main evaluators in the element windows. It uses additional
evaluators, so leaves the fixed-k case open here.

## Evidence

Run python3.13 -B -m unittest test_consortium. Use product_plan for
the separable case. An exhaustive oracle tried 171,072 subsets on
160 small instances, checking all bipartition witnesses independently.
A heuristic buying minimum price per uncovered lifetime cut lost
three times. All 3,192 small cover choices matched their compiled
connectivity verdicts.

Git d6036f206787580a4b0f6d8548b43e1579589ecf supplied 249 frames.
The evaluators were Git tree enumeration, a fresh independently
authored literal transaction interpreter, direct serial Index and
compiled Index execution. The two Index paths share machinery. These
are different computations, with no assumption of independent bugs.
For unit prices we rotated the center of an optimal star at each
chosen checkpoint. All 516 comparisons passed. Removing any one
breaks the connectivity certificate. Each evaluator participated in
258 comparisons, reaching the lower bound from the 1,032 total
endpoints divided among four evaluators. This balances comparison
counts only. It does not measure time, message delivery or personnel.

Checking all six pairs at every revision would require 1,494
comparisons. A spanning tree per revision would require 747. The
actual run used 172 Git snapshot calls and compared 64,884 leaf rows
counted once per pair. The guarantee trusts frame confinement and
accurate comparison. If local pre-write observations are independently
accepted, as in AUDITS.md, the optimum may be smaller.

Sat Dec 19 20:03:49 UTC 2026 parent d27d1a9d640e5053bcfec8e8d715aa3363b3d56a09c14b2b490299a8ee7ef1a0 new aae64ead9d6bbc7c490221c0c1d879320d000041e8f0a48d61e43d40f28d63b8 op 3353. Clean CLI MCP 2bb27f6 sync lifted zero. Verified 361 retained and 3 new files bytes modes. Scoped vepo check passed fmt only with Cargo.lock advisory. 381 direct tests passed. Export PYTHONPATH="$PWD/research/delta-algebra:/Users/tyler/repos/vepo-research/I - Algebra/Experiments/146-consortium" from Slot then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Sol consortium_review confirmed product and reduction, Sol literal_author supplied independent interpreter and adversaries, costs unknown. Next exact continuation quotient and optimization for fixed k.

Evidence manifest SHA-256 7dfb821c1c233d1a14ff11b1c872b53605bb3a92cb8612dcc6e69a490d3d0363.
