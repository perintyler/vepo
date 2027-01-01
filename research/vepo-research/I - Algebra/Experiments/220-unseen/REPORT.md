# Certifying the notice optimum on unseen schedules

Keep the add-only, sender-history, independently delayed model of CAUSAL. Use the ONLINEVOTES policy without knowing the order. On each directed channel a vote interval runs from the last direct parent p to the last sender prerequisite d of a receiver job j. Its upper price is the maximum number of disjoint intervals. RETURNING proves that each interval without a return forces a change there even for unrestricted causal labels. Here are two ways to certify equality when exceptions exist.

## Two polynomial certificates

certify conservatively abstains if a receiver has more than one structurally exceptional vote. Its trace argument initializes the channel data on any legal order. The actual sufficient conditions concern the whole poset.

**Containment.** Another vote on the same channel has all its sender prerequisites among j's. Its direct parents together imply all of j's direct parents on this sender. That other interval lies inside j's in every order and has no exception. It therefore forces a change in j's interval too.

**Separate charge.** Otherwise enumerate every RETURNING witness triple (p,u,d) on the exceptional vote from A to R. Here p is the last direct parent, a foreign job lies strictly between p and u in the poset, and u is scheduled before d even though it is outside the prerequisites of j. Require the following for each triple.

1. In the downward closure of all A jobs not at or above d, there is just one foreign job x at or above p. Its team B differs from R. On B the only job at or above p that is not at or above d is x.
2. Every B prerequisite of j, of d, or of any A job not at or above d lies at or below x.
3. Every B vote to R has all its B prerequisites strictly below x or a direct parent at or above d.

Suppose the return occurs. Then x precedes u in the poset and is executed before d. Take the union of the strict prerequisites of j, the downward closure of A's measured prefix through d, and that of B's through x. This ideal enables j. Restrict the actual order to it. The A projection ends at d by execution order. On B the projection ends at x by condition 2, which also covers B jobs incomparable with p that might otherwise extend the prefix.

Delete the upper cone of p. The original prerequisites lose only p because p covers from below. A's added closure loses no foreign job except x. No B job before x can be above p by the first condition, so its predecessors survive as well. The receiver history is unchanged. If there is neither a change on A to R in the exceptional interval nor a B to R change at x, independently stale labels just before p and x duplicate the ready view. Deletion can leave unrelated A jobs after p, so the stale-label allowance matters.

Take a maximum disjoint interval packing per channel. Every selected interval can be charged its own change except possibly the exceptional interval. If it must charge B's event at x, condition 3 ensures this event is outside every packed B interval. Uniqueness per receiver prevents double charging. Summing proves universal optimality. An abstention gives no negative conclusion.

## A constructive relay rule

Delegate uses local downward closure as evidence. At a vote deadline send this closure unless every outstanding parent p is backed. A receiver job already known above p suffices. So does knowing every B prerequisite of some R job with a direct B parent strictly above p, for B distinct from A and R. This certifies that the higher parent's deadline has passed. Follow omissions through strictly increasing parents until reaching an actual report or receiver knowledge. On fresh labels the proof is complete, and independently stale reports contain only true facts. No shared global state is needed for the decision. Every actual send has a witnessing direct parent completed since the preceding send, so these sends are bounded by the ONLINEVOTES packing. If every returned parent is backed by its deadline, the marginal lower price of RETURNING is attained. The rule can still miss savings through unrelated reports.

## Evidence

Run python3.13 -B -m unittest test_unseen. The small panel includes all naturally directed graphs, owner partitions and orders through four jobs, both RETURNING examples and an added higher obligation. Across 4,943 cases and 81,270 decision checks the relay rule saved on five and was suboptimal on one. All 4,856 order cases where the structural checker succeeded matched DELAYED prices.

On d6036f206787580a4b0f6d8548b43e1579589ecf the six exception-free designs of RETURNING remain certified. For two random teams the exceptional vote for job 152 contains the clean vote for 145. Constraining the order by each triple (144,151,143) and (144,153,143) gave 110 changes. For four random teams the only triple for job 138 is (135,143,54), charged separately at job 137 on team 3. A legal order realizing this triple gave marginal sum 194, true optimum 195 and online price 195. These zero-based jobs are indices into the pinned first-parent order. Across the three adversarial schedules checked all 186,003 job/status combinations.

Thus all eight assignments admit an online sender achieving the unrestricted directed optimum for every linear extension of this particular history. This is a structural guarantee for fixed teams and dependencies, without extrapolation to new histories or actual network latency.

Sun Dec 20 00:43:47 UTC 2026 parent 17786ce9788a1a57d99c85b9076dbaae988cfd1d42ac901d4bdb19b31ac87b39 new 080537753c44885411e371d2f5023db084a564948bb4f4a68bda9cde8fda34ba op 3482. Clean CLI MCP 2bb27f6. Verified 583 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 602 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol unseen_review assessed relay sufficiency and charge_review checked charging. Retained draft and reran verification after strengthening the B prefix check. Next optimize order and group approvals simultaneously.

Evidence manifest SHA-256 9d88995a730ed1ba87cbd12097f39357b894cb5d4e5233194d17d33166d35b79.
