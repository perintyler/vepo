# Maximum independent acceleration of every winning history

A reduction grant lets a job's duration fall independently by any integer from zero up to the grant. Masks and feasible routes stay fixed. Require the same Pareto routes, with **each** winning triple translated by (−D,−D,0) for every exercise of the grants, where D is the sum exercised. Here span means weighted longest overlap chain. Only jobs common to all winners can receive a positive grant because of work. Durations remain nonnegative.

**Theorem.** At the full grant corner it suffices to check the span translation on the old winning paths alone. Under per-job integer caps, the maximum total grant is attained by scanning jobs in topological order and assigning each the largest feasible grant with later grants still zero.

## Endpoint and exchange

Every chain can lose at most D. Every path therefore loses at most D in span and work. If every winning path realizes both bounds at the full corner, it must do so at every intermediate exercise by applying the same bound to the remaining reductions. Any old loser retains at least one strict disadvantage to its old dominating winner. The winners remain incomparable across distinct triples. Sol speedup280 independently gave this endpoint argument. It depends on the full amount being reflected in both costs. A smaller shift could let a loser catch up.

On one winner fix an original longest chain B of length H. Omitted jobs on that chain must receive zero. For any competing chain C, the total grants on jobs absent from C must be at most H minus the weight of C. This is necessary and sufficient. In particular, consider replacing one contiguous segment of B by a competing chain segment with the same bounding jobs, allowing artificial source and sink boundaries. This gives an interval constraint in the common topological order after ignoring forced zeros. Conversely split any C at all its intersections with B. Each piece splices into B to give such a constraint. Summing accounts for every omitted grant and exactly the total weight difference. Thus **all** winners together impose only upper bounds on interval sums, plus individual caps and nonnegativity.

Given an optimum agreeing with the greedy prefix, increase the current grant toward greedy's amount one unit at a time. Take the unit from the earliest positive later grant. A constraint gaining a unit must contain the current position but end before that later grant, hence sees no positive later grants. The greedy check ensures it holds. With no later grant, the same argument would strictly improve the optimum. This proves optimality and was independently verified by Sol greedy280. Unlike general [project cost curves](https://doi.org/10.1287/mnsc.7.2.167), this uses one-for-one span reduction and a common order across multiple route families.

## Two sweeps

Use the minimized reverse path languages of ATLAS. Count original job occurrences across each family to detect common jobs. In a backward sweep store maximum chain length and maximum chain length beginning on each file over suffixes at every state. Then sweep forward in original job order computing analogous prefix maxima at granted costs. The recurrences commute with coordinatewise maxima.

For an occurrence joining two states, the longest chain omitting that job is the maximum of prefix height, suffix height and the maximum sum of prefix and suffix clocks on a common file. Every prefix and suffix at the occurrence can be combined. Take the minimum across occurrences of the current family height minus this bypass length, clipped by the grant cap. This is the maximum safe increment. Chains containing the job lose the full increment. Propagate the granted cost at all occurrences. This avoids listing either all histories or all interval constraints.

## Evidence and scope

Run python3.13 -B -m unittest test_acceleration. Of 300 seeded instances, 294 were feasible including 79 with multiple winning paths. Checked 10,995 grant vectors against full recomputation, including every exercise of the returned grants. Maximum totals agreed throughout.

On 264 Git data and the verified 277 report, the winning languages have 2,822 edge occurrences and 166 common original jobs. With unit caps the maximum is 110. With caps equal to full durations the maximum is 4,171 units across 102 jobs in the returned solution. Both full corners were also checked by replaying the scheduling recurrence on all 19,620 winners.

Combining this with CONCESSIONS permits 279 independent one-unit discounts off the winners plus 110 on them. Apply the former first. Their certificate leaves the winner languages and costs intact, so the latter certificate still applies. Conversely either group alone must pass its own test. Thus 389 is optimal for this mixed contract, counting only winner discounts in D. The reductions here are hypothetical changes in job costs. They are not evidence that the corresponding engineering work can be eliminated.

Next derive actual safe reductions by eliminating redundant guard checks and test how many can be exercised without losing this translation.

Sun Dec 20 04:12:02 UTC 2026 parent 0671c51685b9fbef7e49a833aa0742738d5e3f59dd9f06b77facfa956ff811fd new 6eb05e80072b95b931c8d955e9e4630a257c4632791a70fc3463cb8ddbaf0f4f op 3578. Clean CLI MCP 2bb27f6. Verified 763 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 776 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol speedup280 checked endpoint and Sol greedy280 independently proved the interval exchange. panel.py reads 264 and 277. Next realize grants by safe guard deletion.

Evidence manifest SHA-256 689c96753023c38902ef5c8b097433223ae7e74aae6a9f1d705bad9c367860cb.
