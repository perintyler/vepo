# The price of a smaller recovery code

Use PROGRESS.md with unit atomic jobs, unlimited workers and a deadline H. Mark first-touch jobs with the required witnesses. Preserve all original precedence and allow arbitrary added job dependencies. The new permitted interruption sets are the ideals of the extended order. This deliberately changes which progress is possible. The final exact guarded function stays the same.

**Theorem.** Minimize over all assignments of times in 0 through H−1 strictly increasing along each original edge. Write k(t) for the number of marked jobs at time t. The minimum possible recovery tag count is

    1 + min Σ_t (2^k(t) − 1).

Any feasible extension admits such an assignment by longest path. For that assignment put every marked job before every later marked job, using only complete bipartite barriers between adjacent occupied marked times. All new edges respect this schedule. The induced marked order is a sequence of antichains. A nonempty ideal ends in one nonempty subset of a single layer and contains all earlier layers. This gives the formula by PROGRESS. Extra order can only remove ideals. If a cross-time pair was incomparable, the principal marked ideal of the later job previously omitted the earlier, so the removal is strict. Thus **every** optimum has this form on marked jobs under every feasible schedule for it. No order within a layer is possible. There may be many different optimal schedules.

Even the threshold decision is NP-complete. A schedule with this price is a polynomial witness, using at most n times by deleting empty layers. Reduce precedence-constrained unit scheduling with m processors and deadline H from [Ullman, NP-complete scheduling problems](https://www.cs.montana.edu/bhz/classes/fall-2018/csci460/paper4.pdf). Handle H≥n or n>mH directly, cap m at n. Pad with isolated jobs to mH, mark all jobs, realize the marks with private newly created files. Strict discrete convexity makes 1+H(2^m−1) attainable exactly when every layer has m jobs, equivalent to the original scheduling decision. This reduction and the tag objective specialize the scheduling connection. No priority claim.

## Exact search

makespan.optimize accepts forward arcs and integral job IDs. Propagate lower and upper times along edges. If every interval survives, earliest times are feasible. Relax to independent marked assignments within these windows. Sell a slot at each time for marginal prices 1, 2, 4 and so on. In price order augment a bipartite matching to marked jobs when possible. At every prefix its cardinality is maximum by the augmenting path criterion, since only the newly introduced slot could start a new augmentation. Thus each price threshold takes as many cheap slots as possible. A full assignment exists by the earliest schedule, so no marginal tier beyond its maximum marked load is needed. This gives the exact relaxed lower bound.

Take proposed times as extra lower bounds and propagate again to get a feasible incumbent. Upper windows already propagate backwards, so this cannot break an upper bound. If a proposed marked time y is forced later, trace a binding path of length d back to a marked proposal x with x+d>y. Such a source exists because the initial lower bounds were closed. For c=floor((x+y−d)/2), either the source is at most c or the destination is at least c+1+d. Both branches exclude the proposal and together cover all valid schedules. Recursion terminates by shrinking integer windows. Prune on the incumbent. Search can be exponential. The result includes the root relaxation and number of feasible nodes visited. Budget exhaustion raises OverflowError. Python recursion limits apply.

For three jobs preceding all of another three in three rounds, the relaxed loads 2,2,2 cost 10 tags. The two sides require disjoint rounds. One side must share one round, giving optimum 12. Run python3.13 -B -m unittest test_makespan.

## Evidence

Checked all 4,306 combinations through four jobs of forward arc subsets, mark subsets and deadlines 1 through n. All 2,486 feasible cases matched literal schedule enumeration and ideal counts of returned orders. For 134 feasible cases through three jobs, also minimized directly over every partial order extension in either orientation. No relaxation gap at these sizes.

Git first-parent control d6036f206787580a4b0f6d8548b43e1579589ecf has 249 jobs, 774 consecutive-touch arcs, 92 marks, height 164. Before barriers 6,832 tags need 13 bits. Of 30,876 job pairs, 2,805 were unordered, including 526 marked pairs.

| deadline | root bound | optimum tags | nodes | newly ordered pairs | of which marked |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 164 | 100 | 100 | 2 | 1,548 | 519 |
| 165 | 97 | 99 | 8 | 1,549 | 520 |
| 168 | 93 | 96 | 43 | 1,554 | 523 |
| 176 | 93 | 93 | 25 | 1,575 | 526 |

All four use seven bits. Checked every optimal tag's minimal lift by exact composition and the reordered whole function against the original. These are particular optima. No minimization of collateral order on unmarked jobs, costs of adding edges, processor limits, build dependencies or wall times enter the model. The six-bit reduction at fixed depth sacrifices almost all marked independence.

Sat Dec 19 21:54:15 UTC 2026 parent 33117c62c5b9a85d7d63802887bb2380e2217e5be51d52d139917943d34d5911 new 0e13b6bb530c29533de1af5ca56221ff298d15ab7933f509c98ed15897507ac8 op 3403. Clean CLI MCP 2bb27f6. Verified 445 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 463 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol makespan_review confirmed layering and the reduction. Next maximize independent marked pairs within a bit budget.

Evidence manifest SHA-256 3e75cfdd61fc36326ccb36d02f1b8bbb7e8770caa0a6fab38ba079bc7ce346ed.
