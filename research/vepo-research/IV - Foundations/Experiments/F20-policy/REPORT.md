# The cost of stopping with a named diagnosis

A new planner runs on the same Vepo Session as F10. At a three-target deadline it spent 107 CLI dispatches across seven instances, versus F10's 122 for a particular adaptive binary projection and 126 for complete named coverage. Only the last comparison strategy guarantees a direct receipt for every requested file. The common one-fault assumption matters. A second fault hidden outside the observed set escaped.

## Reduction

In a portfolio of n distinct Python paths let each legal subset have an invariant vector of parser labels. Legality is hereditary. Assume zero or one path has a parse issue. Prior masses c (none) and w_i (i faulty) are nonnegative integers of positive total W. The requirement of exact recovery extends even to zero-mass cases. Each fresh session first charges n reads. Probe S then costs C(S)=1+|S|+2[|S|>1], charging syntax, reads, and where applicable compose and op. All commands succeed with their specified statuses. No parallel discount or hidden observation from payload inspection enters the policy. The initial reads bind inputs, and the policy treats source contents as opaque.

The whole decision is an ordered partition of paths into at most b legal blocks. Follow the all-clear branch. Every path must appear, since a missing one would have the same history if faulty. Remove repeated inspections without losing information by heredity, stability, and monotone cost. After the first positive the label resolves the world. Conversely any such partition works. For a deterministic partition the charge for a block equals its cost times the probability of reaching it. Thus the minimum unnormalized remaining charge obeys

    V(U,b) = min over nonempty legal S inside U of
             (c + sum_{i in U} w_i) C(S) + V(U minus S,b−1).

Empty U costs zero and a nonempty set at zero budget is impossible. Return n+V(all,b)/W. Induction proves optimality, including against mixtures of exact policies. For full receipts each path is obligatory regardless of observations. Replacing the parenthesis by W gives the optimum even under multiple faults, since every transcript costs at least a minimum-cost cover. On the same physical channel named feedback weakly dominates OR at every budget and prior by projection. That argument says nothing about a cheaper physical binary oracle.

For a fixed partition, interchange adjacent blocks A,B. Choosing A first saves w(A)C(B)−w(B)C(A) in the numerator. This is [Smith's weighted completion rule](https://doi.org/10.1002/nav.3800030106). For variable subsets this is related to [min-sum submodular cover](https://arxiv.org/pdf/2209.03054), with a deadline on selected blocks and a terminal clean case. The scheduling principle and dynamic programming are standard. The contribution here is the exact contract-sensitive reduction and verified realization on the pinned requests.

## Discriminators

Two triples admit any within-group subset only. Clean and the six singleton issues have equal weight. Total over seven worlds follows.

| Max syntax targets per world | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|
| One-fault recovery |108|107|102|101|96|
| Full receipts |126|126|126|126|126|

A pair costs five calls, a singleton two, a triple six. Having extra targets allows more chances to stop cheaply. With mass only on clean the gain disappears at every budget. Fresh Sol independently enumerated unordered pairs of triple partitions and matched all five optima. Its preferred tied schedule differs from the implementation. The separate oracle includes overlapping inspections, arbitrary observed histories and repeated probes. It matched 180 small cases on all nine covering hereditary families on three paths and 15 six-path sparse cases, including infeasibilities. Agreed outcomes are finite checks.

The actual three-target all-clear schedule was masks (1,56,6). Seven worlds spent 73 reads, nine compositions, nine history checks, 16 syntax requests, 31 directly verified files. Eleven labels were inferred by contract. Under faults mask 9 the sparse planner saw only 1. Full mode saw 9. At budget two both faults in mask 3 were observed together, leading to refusal in sparse mode. This requires explicit opt-in. A positive does not prove the promise. No inference about wall time, invalid source acquisition, interactions, compilation, merging or unrestricted agents follows.

## Evidence

Base d6036f206787580a4b0f6d8548b43e1579589ecf. Clean CLI/MCP 2bb27f6. Native SHA-256 b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6. Parent 76c9776cbc90b85c8d093b5a0d05c2b211daa3267d85845933eff82708288e1b. Saved 5042d7fca9f33db322bb06fa0335e1243a3783cc0c66041c11d7d3184f4538fc on vfr-1219-foundations. EVIDENCE.sha256 digest 8c52133f98ac8e0cbbc07dafadd0287df105682fbdfc799e9a87ee70ff020fed. No random input selection. Generated refs and receipt IDs are ephemeral.

Use Python 3.13.12 with assertions. From evidence run python3.13 -B oracle.py. From the pinned Slot run python3.13 -B followed by the absolute path to the evidence pilot.py on a fresh authorized replay. It creates a temporary repository outside the Slot pool, uses the Git object directory as a read-only alternate and never commits. The audited run spawned 197 of 260 allowed processes. The combined cases, states and events including conservative reserves charged 32463 of 150000. Configured scoped vepo check ran formatting only. Saved native syntax passed, 24 direct Python unit tests passed and the example ran. No Rust tests selected. Model cost unknown.

Can randomized audits buy guarantees against a second fault without paying for complete coverage every time?

