# What a system can absorb

A useful capacity question specifies a class of possible worlds, the proposals available in each, the interventions legal at each history, what each intervention returns, and the reward and costs. For a budget vector B, maximize the expected reward of a policy that respects B on every required transcript. Replace the expectation by a minimum for guaranteed delivery. Count only outcomes justified in every world consistent with the evidence, or specify a risk allowance. This is a decision problem with several distinct answers even for the same codebase.

A working example comes from six proposals on two groups of three paths. Vepo can compose a target within a group. A stable file-local syntax issue can occur on at most one path in the diagnostic model. Direct receipts face no such limit. [Native comparison](Experiments/F10-native/REPORT.md) and [optimized replay](Experiments/F20-policy/REPORT.md)

| Obligation and planner | Worst syntax targets | File labels across seven worlds | CLI calls |
|---|---:|---:|---:|
| Collect all receipts |2|42|126|
| Identify one fault, fixed binary projection |4|56|182|
| Identify one fault, adaptive binary projection |3|38|122|
| Identify one fault, optimized named policy |3|31|107|

The seven equally weighted worlds are clean and the six singleton issues. The binary policies use a projection of the same native labeled output. Their counts describe the chosen schedules. The final policy minimizes CLI dispatch within its contract. It stopped at the first positive and silently missed a second fault in a separate stress case. Its result distinguishes inferred bits. Default to complete coverage when the promise lacks support.

## One construction explains four different costs

Follow a policy in the clean world. Write down the first probe or wave touching each proposed change. A missing change cannot be distinguished from a hidden singleton fault. If probes are hereditary and stable we can often remove repeated observations. What remains depends on the response.

* **Binary outcomes.** The first positive wave identifies a signature class. Its size is limited by the remaining bits. [F09](Experiments/F09-capacity/REPORT.md) gives necessary and sufficient assignments. [F12](Experiments/F12-allocation/REPORT.md) proves that two waves retain at least 5/7 of sequential unweighted capacity and that this bound is sharp. The weighted ratio can go to zero.
* **Named outcomes.** One positive names the culprit. The decision becomes an ordered partition with cost weighted by the probability that each block is reached. [F20](Experiments/F20-policy/REPORT.md) gives an exact recurrence with an integer syntax deadline. Extra slots can reduce CLI calls even after the minimum target count is feasible.
* **Possible second faults.** Every omission on a singleton transcript creates a specific double-fault ambiguity. [F21](Experiments/F21-audit/REPORT.md) turns the adaptive tradeoff into a linear program on mixtures of legal partitions. With equal weights each pair saves at most the lesser of its error allowance and its separation probability. Optimizing this sum can beat occasional complete checks. This measures file submissions.
* **Atomic erasure.** A missing path can suppress every label in a request. Even after the fault is located there may be payloads left to acquire. For one missing path or none and unrestricted subsets, [F11](Experiments/F11-erasure/REPORT.md) gives exact capacity 2^s times the middle binomial coefficient at w, for s earlier probes and w simultaneous final probes. [F18](Experiments/F18-volume/REPORT.md) gives the exact call versus submission tradeoff. At 64 paths the tight seven-call deadline needs 126 names. Fourteen calls suffice for 70 names.

A representation can change any of these answers. With certified common diagnostics, [F16](Experiments/F16-classes/REPORT.md) gives the exact class sizes that reach 2^b−2 paths in b simultaneous calls. With one lost object hiding an entire known group, [F17](Experiments/F17-outages/REPORT.md) proves that nested or disjoint effects allow acquisition within one call of the information lower bound. Arbitrarily crossing effects can require linear work.

## Deciding before spending inference

1. With matroid legality, binary sequential diagnosis admits a union of truncated matroids. The expected weighted rank of available proposals is submodular under an exogenous distribution. [F12](Experiments/F12-allocation/REPORT.md) gives greedy static recruitment at least 1−1/e of optimum. Fixed simultaneous tests can already break exchange.
2. An early signal consumes slots. [F13](Experiments/F13-signals/REPORT.md) computes the sharp worst-case benefit for a known finite channel and monotone submodular utility. A unit dual certificate rules out a gain for every utility in this class. Equal mutual information can give different answers.
3. When only exact d-person joint rates are available, [F14](Experiments/F14-logs/REPORT.md) proves the best worst-case fraction for hitting any productive member of a k-team is of order min(1,d²/k). Arbitrary dependence matters. [F15](Experiments/F15-samples/REPORT.md) separates population information from the number of partial episodes needed. At fixed additive error and d at least a sufficiently large constant times √k, the log sample complexity for selecting k of 2k is of order k/d + log k. The large ranges of general estimators limit their practical value.
4. If the system accepts or rejects an entire independently proposed batch, [F19](Experiments/F19-ensemble/REPORT.md) shows two single-conflict relaxations with matched numbers of admitted teams and opposite linear shifts in average accepted size. Count delivery per attempt separately. It increases under either relaxation.

## What a cache key has to preserve

[Earlier results](FINDINGS.md) show identical file contents can respond differently to the same continuation. [Round 2 synthesis](Experiments/F08-coupling/REPORT.md) separates reachability for merge decisions, observation of complete keys, retention at every intervening event and linear decoding. A coupled selection of product columns preserves rank exactly when its tensors span the product of the two column spans. Even rank two with identical marginal coverage can leave two versus four distinct continuation rows. A representation sufficient for a parser can lose the occurrence identities needed to justify an edit.

## Reproduction and scope

Private vfr-1219-foundations at 5042d7fca9f33db322bb06fa0335e1243a3783cc0c66041c11d7d3184f4538fc, Git base d6036f206787580a4b0f6d8548b43e1579589ecf, pinned clean 2bb27f6. Under research/foundations start with POLICY.md, README.md and the five topic guides for allocation, signals, moments, sampling and outages. The Slot contains Python research tools using the Vepo CLI. There is no production scheduling change. No cost calibration to human or model performance, elapsed time or cloud charges.

From the assigned Slot run python3.13 -B and the absolute path to verify-through20.py for the saved 23 files, checksums through F20, six seals, five releases and selected deterministic replays. See verify-through20.log. F21 has its own evidence manifest and replay. The F18 run exceeded its planned combined operation count by 24985 when separately counted states and traces were added. It is archived without an automatic replay. Later runs use aggregate guards. The latest configured check selected formatting only. Native syntax, 24 Python tests and the disposable native pilot ran separately. Historical Rust test limitations remain recorded in G01-direct and earlier notes. None of these examples establish a universal empirical rate of productivity.
