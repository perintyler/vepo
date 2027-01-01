# Five questions for a change graph

16 December 2026 UTC · [Interactive lab](lab.html) · [Replay guide](REPLAY.md) · [Environment](environment.txt) · [Offline audit](audit.py)

**First I would show a developer which change they just lost the ability to remove on its own.** A passing release can hide a dependency that the author of a change never intended. Ask about the effect of removing one change while keeping the others. A developer can use that answer to adjust the release, split a change or add a check before anyone needs a rollback.

**The bigger opportunity is to let people review behavior by answering questions generated from competing versions.** An agent can turn the answer into a test that every candidate must face, including the next version nobody has written yet.

All five experiments used constructed inputs. The first three listed below used a clean build of Vepo at [6b09f9c](https://github.com/perintyler/vepo/commit/6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b) for real source operations. We compared the requested files with independently known bytes and ran the checks outside Vepo's verification pool because of the [earlier false pass](../2026-12-16-slot-correctness/README.md). These are experiments on what questions the graph can help answer. No production automation or speed claim follows.

## 1. What can’t I roll back on its own?

[Turn batching off](lab.html#rollback) · [All 16 views and Vepo operations](rollback.json) · [Driver](graph.py)

An agent adds comparison panels (A), another adds trends (B), a third prefetches the next page (C) and a fourth batches requests (D). Each change touches a different file. The dashboard has an external budget of eight requests per refresh.

| View | Simulated requests | What the reviewer learns |
|---|---:|---|
| Baseline | 2 | Two panels |
| A+B, A+C, B+C | 6, 8, 8 | The three feature pairs all pass |
| A+B+C | 12 | The features interact |
| A+B+C+D | 6 | The entire release passes |
| A+B | 6 | Disabling prefetch together with batching restores the budget |

Every pair including D also passes. All 16 subsets were checked twice against expected panel and page coverage. Exactly one exceeded the budget. A passing full release and six passing pairs would have missed it. D could once be removed without violating the budget. C changes that for the release with A and B.

The UI recomposes source versions from a common base. It does not simulate a live rollback of persistent data. A production pilot could start with the full candidate and one omission per contributor, then inspect a small number of follow-ups only after a failure. A structurally invalid combination, broken setup or flaky result needs an explicit unknown outcome. Never infer safety for untested subsets.

## 2. Which other agent has my missing change?

[Try the alternative fixes](lab.html#contracts) · [Vepo donor replay](borrow.json) · [Broader search](contracts.json) · [Method](contracts/README.md)

A proposed tariff charges three units per started minute. A meter rounds down before the tariff gets the duration. A 60,001 ms call is charged three units. A test from a constructed future Delta expects six.

Two inclusion-minimal sibling sets worked. One replaces the meter with a rounding implementation. The other combines the configurable adjustment with the flag that enables it. Each half of that alternative fails alone. A direct search for a single useful sibling would hide this route.

The broad simulation compared 29 sets of zero to two siblings with and without the tariff. Of 58 configurations, 13 had conflicting file edits. The remaining 45 ran twice. Deleting a test did not suppress the independently supplied assertion. An implementation handling only the showcased duration failed three additional examples. A missing import was inconclusive. Five sets passed with the tariff, including supersets of the two minimal solutions.

For the second experiment we composed a working version, forked it, added the test, read that exact test from Vepo, and replayed it twice on each of 16 views of the tariff and three compatible siblings. None of those views contained the test file. Both minimal sets survived. The donor was selected by the researcher. Finding a relevant test automatically remains open. Passing the invoice examples does not prove other meter consumers are unaffected.

## 3. Can I choose a change without reviewing ten diffs?

[Answer the questions](lab.html#choices) · [Git observations](choices.json) · [Nine exported checks](recipes.json) · [Results](recipe-results.json)

Ten candidate Deltas built from Vepo’s own .gitignore all pass four original checks. Git sees eight different behaviors across six additional paths. Repeatedly choose the path that minimizes the larger set of remaining behaviors. A hundred duplicate implementations would have the same weight as one. Three yes/no answers identify one of eight observed groups, the minimum possible worst-case depth for these eight groups.

A reserved example, examples/golden.log, separates a ninth behavior. The all-ignore path asks a fourth question. Two distinct refs still agree on every sampled file. The lab keeps both. Every answer can be saved as an executable check. We replayed the nine resulting scripts against all ten policies and a rule that ignores everything. The 99 outcomes matched the shortlists. This verifies the export against the sampled cases. The chosen examples and four original checks cannot establish general policy equivalence.

## 4. When did deployment order start to matter?

[Swap the migrations](lab.html#order) · [SQLite evidence](order.json) · [Method](order/README.md)

A moves a legacy member to basic. B approves the member. C discounts approved basic members. Swapping any pair on the seed produces the same projected business rows. After A, swapping B and C changes the customer's price. Of six deployment orders, two produced 80 cents and four produced 100 cents. The final migration file hashes agree. All paths start with independent seeded databases.

The useful report is a short replay that makes an order matter, with one affected customer row. Deciding the intended price requires product knowledge. The study covered 37 SQLite databases including benign insertion-order differences, lost information, a rejected operation and a missing-data control. This extends the [previous migration proposal](../2026-12-15-field/independent/architecture-ideas.md) with a three-way case that eludes pairwise checks.

## 5. Should we ask another agent to try again?

[Change the promises](lab.html#promises) · [All possible outputs](promises.json)

The feed must show two pinned cards and two sponsored cards within three slots. Each pair of requirements is satisfiable. Four distinct mandatory cards make all three promises incompatible. Let one pin count as a sponsored card and exactly one set works. The same three proposed layouts fail in both models, so the right responses differ. In one case renegotiate a requirement. In the other give the missing example to an agent.

The independent reviewer predicted the counts before the program enumerated all 32 subsets per model. The proof uses a closed finite universe with one card per slot. For an open-ended program, exhausting known branches only establishes that no observed proposal works.

## What to test next

Run a paired study on real, opt-in groups of changes. Give the same pinned candidates, tests and execution budget to a Git script and a Vepo implementation. Blind the reviewer to the mechanism. Compare both with a reviewer seeing only the full passing candidate. Record when the example changes an actual release decision, reproduces on an independent checkout, costs extra runs or produces an unhelpful warning. Include projects with no interactions. Stop investing in automatic previews if developers rarely need the answer or ordinary Git gives it just as easily.

The more speculative test is to ask two agents to deliberately implement different plausible interpretations of one underspecified request. Keep the visible tests fixed. Generate a distinguishing example and let the maintainer save their answer as a test. Compare with asking the maintainer to review both diffs. Measure whether a later, independently written implementation preserves that answer on unseen examples.

Earlier work already explored [interaction detection and rollout paths](../2026-12-15-graph/archive/ROADMAP.md). The additions here are the single-removal question, positive combinations that rescue a task, selection among multiple passing behaviors with executable answers, an enabling prefix for a three-way migration, and a controlled distinction between inconsistent requirements and incomplete search. These are product hypotheses. Git plus scripts can reproduce them too.

## Audit and cleanup

Three subagents developed or challenged the ideas. Independent reviews checked the archived results and exposed gaps in the first draft of the UI, including a missing negative control in the exported script and an unjustified assumption about which price was right. The final report includes original checks and neutral price labels. Desktop and narrow Chrome layouts, downloads and all five tabs were exercised. [UI log](ui-check.log).

Experimental executions ran on the existing RentAMac. The local workstation handled editing, JSON checks, report rendering and UI inspection. No cloud VM was created. The remote lab directory, fixture stores and build were removed by 03:30:21 UTC. [Raw input checksums](raw.sha256) and [follow-up checksums](extra.sha256) cover the transferred evidence.
