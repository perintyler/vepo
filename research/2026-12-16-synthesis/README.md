# Vepo research recap

> Earlier snapshot. See the [later integrated record](../2026-12-16-research-record/README.md) for the final Track A decisions, research trials and Core #26126.

16 December 2026 · [Research index](../README.md) · [Earlier synthesis](../2026-12-15-synthesis/README.md) · [Proposed trials](../2026-12-16-development-graph/experiments.md)

**The original idea was to keep many unfinished tasks cheap and easy to resume. The larger idea is to let developers ask questions about that unfinished work and run the experiment needed to answer them.** The first has measurable benefits in some workflows. The second still needs to earn its place against Git, CI and ordinary scripts.

## What we learned

| Question | What the evidence supports | What remains open |
|---|---|---|
| Can we keep many tasks without a directory for each? | In the [16-task Linux kernel trial](../2026-12-16-workday/README.md), Vepo used 3.90 GB of additional disk and 40.14 s of foreground time. Keeping 16 tuned Git worktrees used 31.12 GB and 269.10 s. | Recycling two plain Git worktrees used 3.90 GB and 36.23 s. The trial was a single round with scripted edits. Small projects, sparse checkouts and warm directories change the comparison. |
| Can developers trust their work and checks? | On [6b09f9c and its combination with draft #50](../2026-12-16-slot-correctness/README.md), equal-length writes with restored timestamps could disappear. A later task could pass verification on mixed source. | The parallel local patch addressed those cases, isolated native checks and preserved links through rebase. It keeps automated verified publication disabled. Writer lifetime, rescue on failed save, ownership changes, backend qualification and updated costs remain open. |
| Are review loops a real problem? | [40 recent merged Core and Scout PRs](../2026-12-16-workflow-problems/README.md) from one author included 11 with findings on multiple revisions. All 31 affected revisions in those cases had failed Bugbot checks. Four of 23 later findings pointed into files unchanged since the first finding revision. | Check failure alone cannot establish delay. Other files can make unchanged code behave differently. The sample excludes abandoned PRs. |
| Can the graph expose non-obvious interactions? | In the [synthetic dashboard](../2026-12-16-development-graph/explore.html), all individual edits, every pair and the complete release passed. Six of 24 landing orders included a failing intermediate. | The orders were inferred from 16 recorded source combinations. Stateful deployments need path replay. The [historical interaction sample](../2026-12-16-workday/graph/README.md) contained no confirmed real combination-only failure. |
| Does Vepo deliver better review decisions? | [The pilot](../2026-12-16-behavior-pilot/README.md) covered 195 executions including calibration. Git and Vepo agreed on all 16 real-task views twice. The base check showed a Packaging defect predated a proposed fix. | One of six AI proxy judgments moved from defer to reject. There was no human trial. The pilot handed both methods frozen changes, leaving the cost of recovering unfinished history unmeasured. |

The performance numbers predate the correctness patch. The parallel session's local [execution plan](../2026-12-16-research-record/track-a/plans/2026-12-16-trustworthy-execution/README.md) and [latest regression results](../2026-12-16-research-record/track-a/research/2026-12-15-architecture-review/link-rebase/README.md) report Milestone 1 and Milestone 2 units 03–05 and 07 implemented locally, with 561 Mac workspace tests passing and three ignored. These are unpublished, Slot-local records and their paths may change. This recap does not establish the state of the installed executable or remote main.

## The problems that kept coming up

Our [workflow study](../2026-12-16-workflow-problems/README.md) drew on 4,213 Codex history entries, project conversations, public reports and 58 PRs including 18 targeted examples. At least 12 requests across nine sessions asked for a diff before opening a PR.

- **Recover old work.** Find an unfinished idea by purpose. Bring only the useful edits onto today's base. Preserve the unselected work, tests and staging. Explain whether a branch can be discarded.
- **Review a changing PR.** Show what changed since approval, what the parent contributed, which findings still reproduce and what remains disputed. In [Core #25825](../2026-12-16-workflow-problems/review.html#25825) one SHA failed and later passed. In [Scout #791](../2026-12-16-workflow-problems/review.html#791) a parent changed during a split. A source change, a review decision, a check outcome and merge permission are separate facts.
- **Manage scope.** Recover the production changes separately from demo scripts. Split an enormous PR after implementation, preserve the complete tree and carry each test to the boundary where its promise starts.
- **Coordinate agents.** Identify duplicated work, changing interfaces, lost prerequisites, stale plans and work that can stop. Determine whether a session is safe to close and whether the combined feature satisfies its acceptance criteria.

## Twelve ideas, grouped by the developer's decision

The [first seven experiments](../2026-12-15-graph/archive/ROADMAP.md) and [five extensions](../2026-12-16-graph-lab/README.md) establish varying degrees of feasibility, mostly on controlled examples.

| Decision | Capabilities considered |
|---|---|
| What will another agent's unfinished work do to mine? | Interaction detection, future type errors, live cross-agent refactoring and discovery of complementary changes or fixes. |
| How do I direct and review the work? | Route a correction to its originating change, distinguish competing implementations through behavioral examples and turn an explicit choice into a test. For a complete finite model, distinguish inconsistent requirements from an unsuccessful search. |
| What can land or be removed independently? | Rescue compatible groups in a merge queue, detect conditional rollback dependencies and investigate which checks might be reusable. |
| What happens as the release rolls out? | Check compatibility along rollout paths and replay migration orders that produce different data from the same source files. |

## How the newer ideas fit

**Review by intent.** Link a versioned request to selected edits, a session or turn when known, check attempts and the decision they informed. Keep private references removable. An edit can serve multiple goals or have no reliable attribution. Show unassigned edits and retain access to the full diff. Vepo already has optional provenance fields. Automatic attribution is unproven. [Design and graph length](../2026-12-16-workflow-problems/INTENT.md)

**Queryable development history.** Preserve the difference between what happened, what someone intended and what a check established. Ask whether a workaround is obsolete, an abandoned approach passes a new test, or a previous approval relied on an assumption another agent invalidated. If the relevant version is missing, show the gap. If it exists, propose the smallest independent comparison that could settle the question. [History and architecture](../2026-12-16-development-graph/README.md)

**PR splitting and a living plan.** Review boundaries, landing boundaries and activation can differ. In the dashboard example, A → B → C → D produced 4, 6, 12 and 6 requests against a limit of eight. Moving D earlier yielded 4, 6, 3 and 6. C and D could also be reviewed separately and land atomically. Verify each cumulative state, the actual merge candidate and the recombined tree. Keep expected tests visible. Fifty tickets can each have a passing version while no single version passes all fifty. Tie each requirement to its observed result on the proposed release.

**Tagged experiments.** Freeze exact edits and a workload. Vary one change, replace an optimization or compare combinations. A change to one of three binary factors affects four of eight selections when everything else is fixed. Archived results can be queried instantly. A new implementation needs fresh evidence. For performance, rerun matched controls under equivalent conditions and confirm the winner. [Interactive example](../2026-12-16-development-graph/explore.html)

**Graph length.** Count sequential depth, total work across branches, review round trips and evidence a reviewer had to inspect separately. Compare equivalent outcomes and include active time, missed defects and uncertainty. A shorter path could mean better coordination or omitted verification. Never rank individuals by raw graph length.

## What to do next

1. **Complete trustworthy execution and recovery.** Establish which source actually ran and which tree would land. Qualify each backend before restoring verified publication. Repeat the two-directory workload after the fixes.
2. **Use Vepo's own benchmark work as the first experiment.** Replace one optimization in a small study. Compare with a Git script on reconstruction effort, time to a trustworthy answer, unnecessary runs and incorrect reuse. [Trial A](../2026-12-16-development-graph/experiments.md)
3. **Follow one real PR through a split and another review.** Start before publication. Compare with GitHub, range-diff and CI. Measure active review minutes, missed concerns, stale links and false confidence. Extend to a living plan only if the links pay for themselves. [Trial B](../2026-12-16-development-graph/experiments.md)

**The bet to test** is whether Vepo can preserve useful intermediate work and make a new question cheaper to answer than reconstructing the history manually. Keep the workflow as a script where ordinary tools do just as well.
