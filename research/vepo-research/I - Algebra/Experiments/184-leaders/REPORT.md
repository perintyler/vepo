# Minimize the guard work by choosing the blocks

Use EQUITABLE.md with a given h-clique of forbidden waits. Fix the minimum report width h bits, require persistent bypass, and aim for the minimum unrestricted number of required pairs at that width. SYNCPRICE.md forces equitable blocks whenever that pair count is attained. In this experiment every block has size at least two. By PERSISTENT.md no individual test can be remembered at h bits. Bypassing each block exactly when it first writes is optimal.

For workloads with all checks done and monotonically growing sets of first writes, let t_i be the number of stops before file i first writes, including the all-tested cut. Then the guard work to minimize is

    Σ over blocks B of |B| min_{i in B} t_i.

The same mathematical objective can be used with singleton blocks, but a singleton's check can actually be bypassed at no extra bit so the recovery interpretation assumes no singletons.

## Lower bounds and certificates

Sort by time with index tie breaks. The first member of each block is its leader. For any given leaders the cheapest assignment of prescribed sizes places larger sizes at earlier leaders, by swapping inverted pairs. Choosing the h earliest files as leaders therefore gives a lower bound for any graph and the exact unconstrained optimum if memberships and sizes can be assigned freely. With no restrictions just fill those blocks arbitrarily from the remaining files.

A clique supplies exactly one anchor per block. A leader must be its anchor or be a compatible earlier nonanchor, in which case at least one size must allow two members. Match candidate leaders to anchors in increasing time order, augmenting when possible. Every prefix has maximum matching size because a new augmenting path must start at its new vertex. Previously matched leaders stay matched. Thus the k-th accepted leader is no later than the k-th leader of any feasible partition, simultaneously for all k. This is greedy optimization on a [transversal matroid](https://kluedo.ub.rptu.de/frontdoor/deliver/index/docId/3535/file/Nr.147_Turner18Juni2013.pdf). Pair these times with descending sizes for the stronger bound.

leaders.design attempts to fill the resulting blocks. For each remaining depth, deepest first, match every slot to one compatible later file. Give candidates of higher forbidden degree priority. Verify full coverage and equity. Any returned solution attains the bound. Failure leaves the lower bound valid and says nothing about feasibility. On the path with center weight 7 and leaves 4 and 5, the naive bound is 13 while the anchored bound and optimum are 15.

Run python3.13 -B -m unittest test_leaders. Compared with 8,733 anchored assignments across all 1,099 graphs through five vertices with seeded weights. The anchor bound improved 216 times. Certified 569 optima, missed 499 feasible cases and abstained on all 31 infeasible cases.

## Historical design

Use the same independent 432 file chains and first-parent workload at d6036f206787580a4b0f6d8548b43e1579589ecf as PERSISTENT.md, with co-change forbidden waits. The 133 earliest leaders include 39 members of the anchor clique. All remaining 94 can match its other members. An initial construction reserved the first 17 remaining candidates for 17 slots and matched just 15. Letting each depth use all remaining candidates attains both lower bounds of 25,963 guards over 250 possible stops, at 133 bits and 1,428 required pairs. This eliminates 21,913 of 47,876 repeated guards relative to the first equitable solution, holding both other optima fixed.

| bits | original groups | new groups |
| ---: | ---: | ---: |
| 133 | 47,876 | 25,963 |
| 134 | 47,642 | 25,822 |
| 144 | 43,664 | 23,452 |
| 160 | 37,523 | 20,112 |
| 192 | 26,998 | 13,965 |
| 256 | 9,704 | 4,334 |
| 432 | 0 | 0 |

Checked all stop counts and seven exact compositions per budget on the new design. Extra bits use optimal persistent selection for each fixed grouping. Only the 133-bit case here uses a matching lower bound for the joint grouping objective. Initial checks, physical file IO, code construction time and actual commit dependencies are outside the reported counts.

Sat Dec 19 22:30:54 UTC 2026 parent d7d75f6735c8eb02b4589033218a0b6cd7998b21ba9f93cc02db36d23d81076b new 67738c401c93587099841d106993be43577d54153488c5e8a5834cc4b1092def op 3420. Clean CLI MCP 2bb27f6. Verified 475 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 493 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol leaders_review supplied the prefix matching bound. Next test simultaneous optimality across all persistent budgets.

Evidence manifest SHA-256 da5ec11c2f1f1d43f8eab11fdaccdd433a1fcf01354bc6809c1ddfa32606325d.
