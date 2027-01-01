# Choosing the next repository-space check

A goal-weighted selector diagnosed the repaired release candidate in two archived check requests. The simple coverage selector and exact goal-first selector needed the same two requests. Mapping the full fixture showed a small early advantage over coverage and no advantage in requests to classify the complete space. Prioritizing the engineering goal mattered more than the acquisition formula in this fixture.

The selector sees the complete fixture scopes and pinned composition model, starts with no observed verdicts, and asks for unobserved predicates at one candidate. The replay supplies only the requested entries of that candidate's exact archived receipt. The complete factor tables and undispatched labels are unavailable to the policy. Each completed prefix was subsequently compared with all 256 exact composition rows. No classified candidate or structural conflict disagreed with the archive. The fixed test design and its budget are in [PROTOCOL.md](PROTOCOL.md). The selector author had access to the prior fixture report, so this is blinded verdict delivery to the policy within a retrospective replay.

| Policy | Clean source decisions at 12 requests, out of 96 | Predicates at 12 requests | First full map, requests | First release pass, requests | Both instrumented decisions, requests |
| --- | ---: | ---: | ---: | ---: | ---: |
| Adaptive | 72 | 22 | 24 | 2 | 2 |
| Unresolved coverage | 72 | 22 | 24 | 2 | 2 |
| Fixed projected witnesses | 15 | 17 | 29 | 26 | 29 |
| Exact goal-first | 12 | 36 | Above 37 | 2 | 2 |
| Random projected, 32 seeds | 58.6 mean | 20.7 mean | 24–27 | 1–25 | 8–25 |

Adaptive classified 8 sources after two map requests and 28 after four, versus 2 and 24 for coverage. The sums of classified map candidates over the first 12 prefixes were 496 and 482 respectively. Both classified 46 pass, 36 fail, and 14 unknown across 96 distinct sources after 24 requests. The repaired release diagnosis used five predicates across the two adaptive requests versus six for exact goal-first. A separate full confirmation of the identical release candidate accounts for one additional request and three predicates when required. In this replay that confirmation reads the already archived exact receipt. The instrumented candidate without repair failed. The repaired variant remained unknown because telemetry was unavailable. A failed higher-order candidate and a passing repaired candidate coexist.

Each clean source has distinct exact histories as applicable. The cost data count requests and predicates in replay. They provide no measurements of materialization overhead, CPU, latency, resources, or production benefit. The fixed known-closed scopes are supplied to three comparators as well as adaptive. Exact goal-first uses only exact receipts. The original queue and watcher are separate comparators.

## Decision rule and separator

For each weighted target candidate, let (m) be its number of missing factor cells and (g) the number a request would reveal. Ignore already classified candidates. Under independent uniform ternary priors, a request closes that candidate with probability 1 when (g=m>0), since all verdicts then become available. When (0<g<m), it closes the candidate with probability (1-(2/3)^g), since a newly observed fail alone resolves the aggregate. For candidates whose observed cells all pass, also add ((1/3)^g[(1-(m-g)/k)^2-(1-m/k)^2]) when (g<m), where (k) is the candidate's factor count. This favors acquiring the remaining evidence for a pass. It only uses the hypothesized probabilities to rank queries. An absent receipt is unobserved. The validator certifies a candidate after observing a fail, or after observing the complete factor vector and aggregating pass and unknown.

The expected score is a weighted sum over the target support. The implemented symbolic evaluator accumulates missing and queried cell counts and whether an unknown has been observed. It discards failed candidates and eliminates each coordinate after its final factor use. For these unary-constrained equal-weight goals, retained coordinate assignments and the two counters plus one flag determine the suffix contribution. The state bound is proportional to the sum of frontier domain products times (O(k^2)), given a queried cell set and (k) checks. The test matched this evaluator against explicit scoring for 1,296 trial queries over seeded partial evidence, with a maximum of three live coordinates and 75 cached states. [Separator output](separator.log)

The score is greedy with one-step lookahead and a proof-progress term. Even the underlying expected closure objective can have increasing marginal returns. On two scoped checks pinned to pass, observing one produces no aggregate decision while observing it after the other closes the candidate. Consequently an adaptive-submodularity guarantee cannot be assumed. Use a small preregistered frontier and a fixed exact verification budget to test whether scoring produces earlier useful evidence on new workloads. Compare against coverage and direct goal-first, retain a random exact audit sample, and charge candidate generation and scorer work. If frontier width grows, bound proposals and revert to exact checks when incomplete scopes leave sharing uncertified.

## Evidence admission

Sharing requires the exact closed fixture pin, which includes the Git base, ordered immutable input heads, verifier digest, runner digest, and generation. A stale plan clears the saved verdicts and stops producing requests. A fresh plan with an unrecognized pin can consume exact receipts keyed by exact candidate identity. Known structural conflicts and alias equivalences are also cleared. Malformed or cross-target receipts are rejected. A disagreement between a bound complete exact receipt and any observed factor invalidates the plan, even when the aggregate decision would agree.

The independent native target move retained all 34 canonical witness answers and changed mask 181 from unknown to fail. A separate alias gained a new tracked path without changing the six-fact projection. The replay refuses to promote either prior scope reuse or the prior alias equivalence across those moves. The newly pinned mask 181 gets its failure only from the archived exact observation. These are diagnostics on controlled histories. A live planner needs an enforced complete verifier input identity and a composition-preservation proof before it reuses a factor verdict. For publication, verify the selected exact rebased candidate through the existing policy and reject any move between dispatch and result.

From the investigation root:

```sh
python3 -B choose/check_separator.py
python3 -B choose/replay.py > choose/evidence.json
```

The replay records the archive digest, native held-out digest, fixture pin, queries, exact Delta IDs, verdicts, and results by goal and budget. [Exact replay evidence](evidence.json)
