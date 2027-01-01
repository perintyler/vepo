# Capacity depends on what must cross each boundary

This continues the [first synthesis](SYNTHESIS.md). Fix a class of worlds, legal interventions, their observable replies, and a reward justified by those replies. Dispatch asks which investigations actually get attempted. Verification asks which claims those attempts can certify. Receipt acquisition asks which observations themselves must be returned. The budgets for these three tasks can differ by exponential factors.

## Dispatch with and without worker names

A planner with h named slots can assign h jobs deterministically. If workers choose independently from a common distribution, a batch can collide even when every worker does exactly the requested work. At most w synchronized waves and a shared list of attempts give an exact finite recurrence. For bundles of rank r, completion of a uniform hidden r-subset is the sharp guarantee when value is a maximum over nonnegative weighted bundles of size ≤r. For eight jointly required tasks, the 90% thresholds are 33,17,13 workers at one, two, three waves. [Model and proof](Experiments/F26-anonymous/REPORT.md)

At large r with fixed w and h≥r, choose positive loads summing to ln r + z. Minimize the sum of each load times exp(−sum of previous loads). A worker budget of h times this minimum gives limiting coverage exp(−exp(−z)). Consecutive optimal loads obey x_next=exp(x)−1. For w≥2 the cost per task is ln iterated w times on r, plus one and a vanishing error. This concerns iid dispatch inside a wave. Distinct deterministic assignments can be statistically independent too.

Communication changes the optimum.

* At that critical worker budget, if s_i=h exp(−sum through i) at z=0, the update after wave i requires s_i(x_i+1+o(1)) nats. This applies separately to every intermediate cut. [Causal proof and finite timing reversals](Experiments/F31-causal/REPORT.md)
* [F27](Experiments/F27-broadcast/REPORT.md), [F28](Experiments/F28-curve/REPORT.md) and [F29](Experiments/F29-transition/REPORT.md) give two-wave regimes from exact ranked lists to deliberate enlargement. [F30](Experiments/F30-cells/REPORT.md) gives a simple fixed-width encoder with sharp worst-case penalty below two bits per pending task up to rounding. It requires no table. A block alternative improves the asymptotic gap under stronger preparation assumptions but can lose to plain exact rank on small inputs.
* Finite symmetry can fail. With four required tasks, eight draws and one bit, the best uniform start succeeds with probability 1621/2048 even if the two second laws vary continuously. A biased start attains 602/729. [F34](Experiments/F34-finite/REPORT.md) resolves the finite comparison left open in the verified Round 11 exchange.

These costs exclude collecting telemetry, authenticating task order and actually performing or checking each job. Transmitted extra tasks can consume worker slots. There is no inference-speed model here.

## Identification, delivery and exposure to failure

[Several faults](Experiments/F22-many/REPORT.md) turns a promised-exact diagnosis with an error allowance outside the promise into isolation of one remaining mark. Savings are bounded by both transcript capacity and the number of larger fault sets that would be misdiagnosed. [Occurrence guards](Experiments/F23-guards/REPORT.md) shows a different information deficit. Even if exact final bytes are known, the source occurrences that survived deletion may be ambiguous. Counting portfolio hits goes from a direct dynamic program to counting hardness as soon as alternatives can each require two guards.

For anonymous all-or-nothing requests, put one row per potential live domain and one column per path. The fixed cost of acquiring every live receipt is exactly the Boolean rank of this matrix. Adaptivity can reduce 2^t−1 calls to t. An example has nested readable prefixes. Binary search both finds the boundary and collects the whole prefix. Each possible endpoint requires its own fixed probe. In general the adaptive compiler needs the remaining row family and one bit telling whether all labels common to those rows are in hand. [F32](Experiments/F32-guards/REPORT.md) and [F33](Experiments/F33-rectangles/REPORT.md)

Overlapping local dependencies can force an asymmetric decision tree. [F24](Experiments/F24-crossing/REPORT.md) and [F25](Experiments/F25-packing/REPORT.md) isolate the role of branching geometry and give exact small packing tools. With two groups of three paths each, one provider loss anywhere leaves one survivor in one group. The Director's [native experiment](../Joint%20Experiments/20261219-r9-native-groups/REPORT.md) showed that validating an overlay ancestor can instead erase an entire original target. A supported rename restored the local footprints. The moved fixture's 441 world/request pairs in both orders support the binary model at its tested revision. The native raw errors retain more information.

| Two-group model | Worst adaptive calls | Fixed calls |
|---|---:|---:|
| Both tree losses target-wide | 3 | 4 |
| One tree loss localized | 4 | 5 |
| Both localized | 4 | 5 |

The middle row is a prediction. The first collapses both target-wide causes into one observational class. The last matches the observed moved schedules. Placing a guard globally can make the call count look better simply by destroying useful observations. Count successful receipts and the set of distinguishable causes as well. A model that also needs the exact cause may have no solution under binary erasure.

## Reproduction

Private vfr-1219-foundations 1e50245af97eba79149322beb717679fd999066e6045f7a162a3f515911fc05e, Git base d6036f206787580a4b0f6d8548b43e1579589ecf, clean 2bb27f6. In research/foundations see GUARDS.md, PACKING.md, ANONYMOUS.md, FEEDBACK.md, CELLS.md and BUNDLES.md. The libraries are research prototypes. No native product behavior has been changed. The latest configured check selected formatting. Saved syntax, 44 direct Python tests and the new example passed separately. From the assigned Slot run python3.13 -B on the absolute path to verify-through33.py. Its log covers 41 saved paths, frozen records F08–33, eleven seals, ten releases and 27 selected replays. F34 has a separate verified.txt and the eleventh release was separately checked.

F18's combined counter overrun remains recorded in the earlier synthesis. F32 stopped at its aggregate ceiling during the fixed search. F33 changed the algorithm and completed that case. Neither stop is automatically retried. Native traces in the verification scripts are historical evidence. The original broader Rust gate limitations remain documented in G01-direct.
