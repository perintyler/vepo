# Vepo research recap

16 December 2026 · [Research index](file:///Users/tyler/repos/vepo/research/README.md) · [Earlier synthesis](file:///Users/tyler/repos/vepo/research/2026-12-15-synthesis/README.md) · [Proposed trials](file:///Users/tyler/repos/vepo/research/2026-12-16-development-graph/experiments.md)

**The original idea was to keep many unfinished tasks cheap and easy to resume. The larger idea is to let developers ask questions about that unfinished work and run the experiment needed to answer them.** The first has measurable benefits in some workflows. The second still needs to earn its place against Git, CI and ordinary scripts.

## Three versions of the product

1. **A better workspace manager.** A Delta saves a version of the work. A Slot gives a live task a directory when its tools need one. Preserve fast virtual editing, search and composition. Keep builds warm while the same task owns its directory.
2. **A coordination system for concurrent development.** Help people and agents discover work in progress, understand interactions, split large changes and decide what can land together.
3. **A queryable history of software development.** Connect requests, experiments, corrections and review decisions. Reconstruct the evidence behind an answer, try another combination, and run the smallest missing experiment.

## What we learned

| Question | What the evidence supports | What remains open |
|---|---|---|
| Can we keep many tasks without a directory for each? | In the [16-task Linux kernel trial](file:///Users/tyler/repos/vepo/research/2026-12-16-workday/README.md), Vepo used 3.90 GB of additional disk and 40.14 s of foreground time. Keeping 16 tuned Git worktrees used 31.12 GB and 269.10 s. | Recycling two plain Git worktrees used 3.90 GB and 36.23 s. The trial was a single round with scripted edits. Small projects, sparse checkouts and warm directories change the comparison. |
| Can developers trust their work and checks? | On [6b09f9c and its combination with draft #50](file:///Users/tyler/repos/vepo/research/2026-12-16-slot-correctness/README.md), equal-length writes with restored timestamps could disappear. A later task could pass verification on mixed source. | The parallel local patch addressed those cases, isolated native checks and preserved links through rebase. It keeps automated verified publication disabled. Writer lifetime, rescue on failed save, ownership changes, backend qualification and updated costs remain open. |
| Are review loops a real problem? | [40 recent merged Core and Scout PRs](file:///Users/tyler/repos/vepo/research/2026-12-16-workflow-problems/README.md) from one author included 11 with findings on multiple revisions. All 31 affected revisions in those cases had failed Bugbot checks. Four of 23 later findings pointed into files unchanged since the first finding revision. | Check failure alone cannot establish delay. Other files can make unchanged code behave differently. The sample excludes abandoned PRs. |
| Can the graph expose non-obvious interactions? | In the [synthetic dashboard](file:///Users/tyler/repos/vepo/research/2026-12-16-development-graph/explore.html), all individual edits, every pair and the complete release passed. Six of 24 landing orders included a failing intermediate. | The orders were inferred from 16 recorded source combinations. Stateful deployments need path replay. The [historical interaction sample](file:///Users/tyler/repos/vepo/research/2026-12-16-workday/graph/README.md) contained no confirmed real combination-only failure. |
| Does Vepo deliver better review decisions? | [The pilot](file:///Users/tyler/repos/vepo/research/2026-12-16-behavior-pilot/README.md) covered 195 executions including calibration. Git and Vepo agreed on all 16 real-task views twice. The base check showed a Packaging defect predated a proposed fix. | One of six AI proxy judgments moved from defer to reject. There was no human trial. The pilot handed both methods frozen changes, leaving the cost of recovering unfinished history unmeasured. |

The performance numbers predate the correctness patch. The parallel session's local [execution plan](file:///Users/tyler/.vepo/slots.noindex/vepo/slot-1/plans/2026-12-16-trustworthy-execution/README.md) and [latest regression results](file:///Users/tyler/.vepo/slots.noindex/vepo/slot-1/research/2026-12-15-architecture-review/link-rebase/README.md) report Milestone 1 and Milestone 2 units 03–05 and 07 implemented locally, with 561 Mac workspace tests passing and three ignored. These are unpublished, Slot-local records and their paths may change. This recap does not establish the state of the installed executable or remote main.

## The problems that kept coming up

Our [workflow study](file:///Users/tyler/repos/vepo/research/2026-12-16-workflow-problems/README.md) drew on 4,213 Codex history entries, project conversations, public reports and 58 PRs including 18 targeted examples. At least 12 requests across nine sessions asked for a diff before opening a PR.

- **Recover old work.** Find an unfinished idea by purpose. Bring only the useful edits onto today's base. Preserve the unselected work, tests and staging. Explain whether a branch can be discarded.
- **Review a changing PR.** Show what changed since approval, what the parent contributed, which findings still reproduce and what remains disputed. In [Core #25825](file:///Users/tyler/repos/vepo/research/2026-12-16-workflow-problems/review.html#25825) one SHA failed and later passed. In [Scout #791](file:///Users/tyler/repos/vepo/research/2026-12-16-workflow-problems/review.html#791) a parent changed during a split. A source change, a review decision, a check outcome and merge permission are separate facts.
- **Manage scope.** Recover the production changes separately from demo scripts. Split an enormous PR after implementation, preserve the complete tree and carry each test to the boundary where its promise starts.
- **Coordinate agents.** Identify duplicated work, changing interfaces, lost prerequisites, stale plans and work that can stop. Determine whether a session is safe to close and whether the combined feature satisfies its acceptance criteria.

## Twelve ideas, grouped by the developer's decision

The [first seven experiments](file:///Users/tyler/repos/vepo/research/2026-12-15-graph/archive/ROADMAP.md) and [five extensions](file:///Users/tyler/repos/vepo/research/2026-12-16-graph-lab/README.md) establish varying degrees of feasibility, mostly on controlled examples.

| Decision | Capabilities considered |
|---|---|
| What will another agent's unfinished work do to mine? | Interaction detection, future type errors, live cross-agent refactoring and discovery of complementary changes or fixes. |
| How do I direct and review the work? | Route a correction to its originating change, distinguish competing implementations through behavioral examples and turn an explicit choice into a test. For a complete finite model, distinguish inconsistent requirements from an unsuccessful search. |
| What can land or be removed independently? | Rescue compatible groups in a merge queue, detect conditional rollback dependencies and investigate which checks might be reusable. |
| What happens as the release rolls out? | Check compatibility along rollout paths and replay migration orders that produce different data from the same source files. |

## Twelve product experiences worth testing

| Idea | Question a developer could ask |
|---|---|
| Review by intent | Which request explains these edits? Which edits remain unexplained? |
| Incremental review | After this rebase, what actually needs my attention again? |
| Tests applied to earlier versions | When did this example start failing? Did an abandoned approach already solve it? |
| Automatic PR restructuring | Which pieces can be reviewed separately and still land through passing intermediate versions? |
| Review history | Which concerns were fixed, disputed, deferred or reopened? What evidence supports each answer? |
| Cross-agent discovery | Has another agent implemented what I need, even if the work is unpublished? |
| Future diagnostics | Which caller breaks when a sibling's interface change lands? |
| Behavioral decisions | Which example distinguishes these implementations, and can my answer become a regression test? |
| Living plans | Which version satisfies all current requirements together? |
| Tagged experiments | Which optimization only pays off when another change is present? |
| Development efficiency | Where did we duplicate effort, backtrack or make a reviewer reconstruct the same decision? |
| Simplification | Can we delete a workaround now that another agent fixed the underlying problem? |

An illustrative review could show seven prior concerns, five independently verified corrections, one remaining failure and one unknown. Each would link back to the request, corresponding edits, original observation and current evidence. Keep the full diff accessible even when attribution is incomplete.

## How the newer ideas fit

**Review by intent.** Link a versioned request to selected edits, a session or turn when known, check attempts and the decision they informed. Keep private references removable. An edit can serve multiple goals or have no reliable attribution. Show unassigned edits and retain access to the full diff. Vepo already has optional provenance fields. Automatic attribution is unproven. [Design and graph length](file:///Users/tyler/repos/vepo/research/2026-12-16-workflow-problems/INTENT.md)

**Queryable development history.** Preserve the difference between what happened, what someone intended and what a check established. Ask whether a workaround is obsolete, an abandoned approach passes a new test, or a previous approval relied on an assumption another agent invalidated. If the relevant version is missing, show the gap. If it exists, propose the smallest independent comparison that could settle the question. [History and architecture](file:///Users/tyler/repos/vepo/research/2026-12-16-development-graph/README.md)

**PR splitting and a living plan.** Review boundaries, landing boundaries and activation can differ. In the dashboard example, A → B → C → D produced 4, 6, 12 and 6 requests against a limit of eight. Moving D earlier yielded 4, 6, 3 and 6. C and D could also be reviewed separately and land atomically. Verify each cumulative state, the actual merge candidate and the recombined tree. Keep expected tests visible. Fifty tickets can each have a passing version while no single version passes all fifty. Tie each requirement to its observed result on the proposed release.

**Tagged experiments.** Freeze exact edits and a workload. Vary one change, replace an optimization or compare combinations. A change to one of three binary factors affects four of eight selections when everything else is fixed. Archived results can be queried instantly. A new implementation needs fresh evidence. For performance, rerun matched controls under equivalent conditions and confirm the winner. [Interactive example](file:///Users/tyler/repos/vepo/research/2026-12-16-development-graph/explore.html)

**Graph length.** Count sequential depth, total work across branches, review round trips and evidence a reviewer had to inspect separately. Compare equivalent outcomes and include active time, missed defects and uncertainty. A shorter path could mean better coordination or omitted verification. Never rank individuals by raw graph length.

## One dataset, several decisions

In the archived dashboard fixture, A and B add panel groups, C prefetches a page and D batches requests.

| Proposed landing steps | Requests per refresh after each landing | Eight-request limit |
|---|---|---|
| A → B → C → D | 4 → 6 → 12 → 6 | Fails at ABC |
| A → B → D → C | 4 → 6 → 3 → 6 | Passes throughout |
| A → B → (C and D together) | 4 → 6 → 6 | Passes throughout |

Batching halves requests in eight matched comparisons. Only one changes the decision under the original limit. The same measurements tell us what the optimization bought, which release order would fail and when removing batching becomes unsafe. The archive contains simulated requests. Stateful rollouts still need transition tests.

For Vepo itself, consider three experimental factors such as prewarming, index reuse and capture. Freeze each edit and a common workload. Before measuring speed, prove the same source and outputs and the same protections for user edits. Make missing or incompatible combinations explicit. Ask which smallest combination delivers the desired improvement, then confirm on fresh remote runs.

## What to do next

1. **Complete trustworthy execution and recovery.** Establish which source actually ran and which tree would land. Qualify each backend before restoring verified publication. Repeat the two-directory workload after the fixes.
2. **Use Vepo's own benchmark work as the first experiment.** Replace one optimization in a small study. Compare with a Git script on reconstruction effort, time to a trustworthy answer, unnecessary runs and incorrect reuse. [Trial A](file:///Users/tyler/repos/vepo/research/2026-12-16-development-graph/experiments.md)
3. **Follow one real PR through a split and another review.** Start before publication. Compare with GitHub, range-diff and CI. Measure active review minutes, missed concerns, stale links and false confidence. Extend to a living plan only if the links pay for themselves. [Trial B](file:///Users/tyler/repos/vepo/research/2026-12-16-development-graph/experiments.md)

**The bet to test** is whether Vepo can preserve useful intermediate work and make a new question cheaper to answer than reconstructing the history manually. Keep the workflow as a script where ordinary tools do just as well.


---

# Addendum · Effect of the unit 07 update on the plan

16 December 2026 · Assessment of the parallel session's local work. This update describes a proposed sequence. It does not authorize publication or change the installed executable.

**Keep the product direction. Change which parts we can safely build on now.** Unit 07 exposed a failure in the saved representation itself. A symlink became a regular file containing the same target text before the check ran. Even a perfectly isolated runner can faithfully execute the wrong saved tree. The experiment graph needs a reliable chain from intended change to saved version to observed execution and, eventually, to the published tree.

## Where the evidence stands

- The local containment patch blocks verified publication, including automatic queue landing. Ordinary landing and diagnostic checks remain separate.
- Native private execution and source validation are implemented locally in units 03–05. The extra startup and storage cost is unmeasured.
- Unit 07 preserved file and link identity in the tested rebases. The new regressions went from 0/7 to 7/7. The independent suites passed 16/16. The Mac workspace reported 561 passes and three ignored. Changed rename endpoints are conservatively refused.
- A separate warm-directory update path failed at 64 changed paths while the 63-path control passed. The earlier draft #50 comparison passed this case but retained other failures. Linux qualification and verified landing remain open. All these patch results are local and unpublished.

## Recommended sequence

| Work | Decision |
|---|---|
| 08 · Warm base updates | Address next. Prefer disabling the divergent bulk writer or falling back to a fresh projection until equivalence is demonstrated. Compare 63, 64 and 65 paths, including file kinds, targets, executable bits, bytes and deletions. Recheck any newer fix before duplicating it. |
| 06 · Capture and recovery | Require each edit to be saved, proven unchanged or recoverable after a failed save. A refused operation must leave the original work accessible. |
| 09–10 · Ownership | Ensure a stale writer cannot alter or clean up another task. Test overlapping owners and interruption during publication and recovery. |
| Milestone 3 · Verified publication | Bind the actual executed inputs and mutation safeguards to the prospective Git tree. Recheck the destination before publishing. Qualify Mac and Linux independently. |
| Performance | Preserve warmth for the current owner. Start a new owner with fresh writable state. Compare this safe design against two recycled Git directories before adding reuse across owners. |

## What can proceed in parallel

**Continue now.** Build the read-only intent and PR review prototype. Save benchmark queries, label prior measurements and surface missing evidence. Use the 63/64/65 boundary as the first practical experiment with typed source checks. Work from controlled disposable inputs. A failed correctness case is a finding, never a winning optimization.

**Keep conditional.** Do not use historical passes to skip required CI or authorize automatic landing. Re-run the workday benchmarks on the corrected architecture before making new performance claims. Use RentAMac for execution. Any new Linux study should follow the Vepo project budget and cleanup rules.

**One design principle.** Make versions cheap to preserve and experiments easy to repeat. Share immutable inputs where qualified. Keep mutable execution state private to its owner.
