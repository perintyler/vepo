# Instance certificates and causal probe costs

2026-12-19T16:39:08Z. Independent paper challenge. No runs, native probes or external calls. Inference cost unknown.

## Model and instance optimum

Assume a trusted bipartite incidence graph with at least one incident class per required revision. In a stable epoch, the first edge probe at a revision must reveal its gate. A disabled gate returns only its named result. An active gate exposes the payload of the probed class. Class payloads, including file failures, can be reused across active revisions with that class. The benchmark allows independent unknown gate outcomes and independent unknown class payloads. A correct algorithm obtains all gate outcomes and all payloads in the active neighborhood.

Let (n) count revisions, (A) be the active set, (b=|N(A)|), and (
u) be the maximum matching size restricted to active revisions. Designate the first probe at each revision. The (f) distinct classes exposed by these first probes have a matching of size (f), by choosing one witness revision for each class. Each of the remaining (b-f) classes needs another probe. The total is therefore at least (n+b-
u). Conversely, take a maximum matching on the realized active set, use its edges as the first probes of matched revisions, and probe any incident edge first at every other revision. Probe one active witness for each remaining class. This realizes the bound as an instance certificate. Its scheduling can depend on the realized gates.

## A causal separation

Use three classes (x,y,z) and six revisions, two copies of each neighborhood (xy,xz,yz). Copy means a distinct revision with its own independent gate. By renaming the classes, the first probe of any deterministic policy is at a revision (u) of neighborhood (xy) and queries (x). Set (u) and both (xz) revisions active, with the other three disabled. There is a size-three matching, assigning (u) to (y) and the two (xz) revisions to (x,z). The certificate has cost six. Once the policy has queried (x) at (u), its three first probes at active revisions can expose only (x,z). A seventh probe is necessary. This response can be fixed in advance for a deterministic policy because the first edge depends only on the supplied graph.

Take (k) disjoint copies. Fix each active set by the same rule at the first touch of that copy. The resulting transcript defines a single input for the deterministic policy, with six probes per copy in the certificate and at least seven per copy for the policy. Interleaving copies does not change this argument.

The randomized gap also holds against an input sampled independently of the policy's random bits. In each copy choose uniformly a doubled neighborhood, make both of its revisions active, then choose exactly one of the other four revisions to be active. There are 12 equally likely active sets, each with a size-three matching. Conditional on any first edge in a copy, one of the 12 active sets is the bad case above. Prior probes in other copies reveal nothing about the local active set under the product distribution. Hence expected cost is at least (6k+k/12), and some fixed input has at least that expected cost. This gives ratios of at least (7/6) for deterministic policies and (73/72) in expectation for randomized policies. These are lower bounds on worst-case ratios.

## A causal upper bound

Visit revisions in any fixed order. On the first probe of a revision, choose a class whose payload has not yet been observed when one is incident. Otherwise choose any incident class. Defer all extra probes until every gate has been observed. Each first probe that exposes a new class adds a matching edge. The resulting matching is maximal on the realized active subgraph. Any unmatched active revision had all its neighbors matched at the time it was visited, and those matches persist. Thus its matching size (f) is at least (
u/2), since each edge of this maximal matching meets at most two edges of a maximum matching. Finish by probing one active witness of each remaining class. Cost is exactly (n+b-f), at most (n+b-
u+
u/2), and hence at most (3/2) times the certificate bound because (n+b-
uge nge
u).

## Native interpretation

The result counts singleton revision-path probes. The composition report exercises ordered lists at one saved ID with deliberately absent objects and a first-failure report that suppresses partial data. The gate model additionally needs evidence that disabled replies are independent of the chosen path, that other revisions' gate outcomes cannot be inferred from the response, and that any active response certifies the private gate while exposing a reusable class payload. Shared prerequisite failures, path-dependent error details, and list-based acquisition can change the information supplied per call. The result leaves realization of the six-revision gadget and the cost of acquiring or validating the graph open. Probe counts provide no bound on parses, object reads, or elapsed time.
