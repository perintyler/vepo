# How much work does an observation deadline force?

Each query on a set of paths costs one call and volume equal to the number of named paths, even if an unavailable path erases the result. Otherwise all named labels are returned. Require the exact loss set and every readable label. Static arbitrary independent labels and one stable outage from a specified family. Repeated names across queries cost repeatedly. Volume measures submitted obligations. It cannot be read as actual provider accesses, since a binder can stop early.

## One lost path or none

For n paths and at most D≥1 calls, bound the worst volume by n−1+B, B≥1 integral. Define

    Z(0,B)=1
    A(j,B)=max{a integer in [0,B] such that a≤Z(j,B−a)}
    Z(j+1,B)=Z(j,B)+A(j,B).

**Exact feasibility is n≤Z(D−1,B).** The planner tabulates this recurrence in O(DB) integer operations up to a supplied budget, with a monotone pointer for a. The executable uses an upper budget n.

With a known loss and j diagnosis probes before a final payload probe, Z(j,B) is the maximum resolvable number of candidate paths when failed requests may name at most B paths in total. Testing a candidates leaves those a on failure and spends a, or leaves the rest on success and spends no failure budget. Extra names only increase the cost of failure. The recurrence follows by induction and restriction to smaller instances. One final successful probe suffices to retrieve all remaining readable labels. Identification cannot be postponed through the final probe if two distinct losses remain possible. Both candidates are necessarily unread. Any last probe touching one could fail, leaving the other unread.

On the all-clean path partition paths by first request. At slot i<D a group of size a costs at least a failed names when the hidden loss is in that group. Every such execution needs n−1 successful names. Thus a≤A(D−i−1,B). The last group can contain at most one path. Summing telescopes to Z(D−1,B). Conversely test disjoint groups of those sizes truncated after n paths. On a failure use the known-loss recurrence, then request all unread survivors. No successfully returned path needs to be requested again. A final singleton can itself return a loss. The all-clean volume is n, explaining B≥1.

For B≥1, Z(j,B) has order min(2^j, B(1+max(0,j−log2 B))). Sum A(i,B)≤min(B,2^i) for the upper bound. For the lower bound Z(j,B)=2^j iff B≥2^j−1 by induction. Put q=min(j,floor(log2(B+1))). Beyond q each step can add 2^(q−1), since the residual budget is at least 2^(q−1)−1. Thus with 1+ceil(log2 n)≤D≤n the minimum B has order n/(D−log2 n). Indeed writing x=n/B≥1 in the upper bound gives x≤O(D−log2 n+log2 x), so x=O(D−log2 n). For sufficiency choose B a sufficiently large constant times n/(D−log2 n), capped at n, and apply the lower estimate or full binary saturation.

For n=64, deadlines 7,14,32,64 have exact worst volumes 126,70,67,64. No formula converting these to parser calls is implied.

## One extra call changes a chain's asymptotic volume

Order 2^D−1 path groups. An outage erases an initial segment, possibly empty or full. First take unit groups. A state with k consecutive possibilities f=L…U (loss up through group f) and all labels above U already read can use volume k−1. Choose pivot q with left size q−L=ceil(k/2) and right size U−q+1=floor(k/2). Request q through U. On success the left subproblem has all later labels, on failure the right does. Both satisfy the induction budget. The all-clean case forces total volume n. Minimum calls D therefore also attain minimum volume for unit groups.

Now make only the final group large, with P paths instead of one. Write n=2^D−2+P. At the same D calls the exact worst volume is

    n+(P−1)(D−1).

Fix all payloads zero. Every split must be balanced since there are 2^D loss states. On the full-loss path, consider each probe's success sibling followed exclusively by failures. The resulting loss prefix stops just before the pivot. That execution must read the entire remaining suffix on that single success, including all P last paths. These forced suffix volumes sum to the expression above. The unit strategy with the last group expanded incurs at most P−1 additional names per call, attaining it. One more call permits testing one member per threshold, then collecting all remaining live labels. No path repeats and volume is exactly n. For P comparable to 2^D this gives a factor growing as D. The reviewer also established the parallel example omitting full loss, where the final P are always live. An unresolved live obligation reduces capacity from 2^d to at most 2^d−1 at depth d because an all-erasure leaf could not discharge it. Thus at saturation each success child must clear all guaranteed live obligations, forcing the same suffixes, with one final successful terminal read.

For any known family with a D-call identifying tree, reduce each test to a minimal subset inducing the same split among remaining candidates. Each retained path has a distinct witness state on the failure side, hitting no other kept path. Its size is therefore at most the number of failure-side leaves, at most 2^(remaining calls after this test). Along a path these sizes sum to at most 2^D−1. One extra call can collect the entire readable set. This gives volume ≤n+2^D−1 without the chain assumption. It requires optimizing against the specified candidate set.

## Evidence and controls

[Dorfman's pooled testing](https://webpages.tuni.fi/uta_statistics/liski-arkisto/mtt-perusteet10/mttp-kurssi10/Materiaalia/Dorfman-Ann1943.pdf) studies relative testing costs with known prevalence. Here the requested path volume is adversarial, successful requests reveal full labels and the response budget is hard. The advance over F17 is the volume frontier and the counterexample to optimizing only probe count.

Sol volume_bound independently supplied an always-live variant and checked the exact star and asymptotic recurrences. Unknown inference costs. The full-subset oracle matched stars through nine paths, unit chains to nine and both terminal examples at D=2,3 with small P. The reconstruction ran all loss locations and feasible deadlines through 64 paths. **Count control deviation.** The memo-state guard accepted 145,552 states, then a separate loop added 79,433 traces. Combined 224,985 exceeded the prospective 200,000 under aggregate accounting. Original receipt retained. Future checks need one aggregate bound. No remote workloads or timings.

Unchanged 76c9776cbc90b85c8d093b5a0d05c2b211daa3267d85845933eff82708288e1b, clean CLI/MCP 2bb27f6, Git d6036f206787580a4b0f6d8548b43e1579589ecf. Private Python 3.13.12. Verify manifest db2e58749d1388650a12cba304714cad426c25a65ad1631c7d5986f24c7f245d with shasum -a 256 -c EVIDENCE.sha256 from Experiments/F18-volume. The full historical command python3.13 -B oracle.py produced trial.txt. Do not repeat that workload under the original aggregate ceiling.

Next distinguish the best achievable portfolio from the number of productive alternatives available without global coordination.
