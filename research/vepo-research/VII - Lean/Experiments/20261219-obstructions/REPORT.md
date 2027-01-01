# Why a schedule fails and how many losses it tolerates

19 December 2026. Extends checked Round 13 Algebra (a030b3491f357e6ea1bea49382586b101cd6cceb3d5b61a2a728cc1b07aadbbd) with Round 5 Computation (296fe35d3b3f2b0f74fa2b5d9d7b5661d9f7308467f7627bd1c878356c80d5fd) log certificates. Both manifests and prior proof evidence indexed below. New results concern assigning queries to fixed opportunities.

## Exact dual

For k ordered slots, any set of queries, reflexive transitive precedence D, and an arbitrary predicate A(q,i) saying slot i can handle q, these are exclusive and exhaustive.

* Serve each query in an eligible slot, respecting precedence with ties allowed. Simultaneous service is unlimited.
* Give one query per slot in nondecreasing order, repeating if useful, each ineligible at its own position.

For the second witness at zero slots require at least one query. Lean uses a total sequence with just the first k entries constrained, so the empty query set always has a plan. A witness of length i below q delays q at least i slots. At each slot keep waiting precisely those queries having a predecessor, possibly themselves, still waiting and ineligible now. Serve the rest of the waiting queries immediately. This needs no future information. If any plan could succeed on this input, these decisions succeed and are pointwise earliest.

In namespace Obstructions, EarliestSlot.lower, first and feasible prove these statements about waiting, BadChain.witness constructs the sequence and dual proves the alternative. SlotLoss.causal and online establish dependence only through the current slot and exact once-only service on feasible streams. These are predicates, using classical logic on arbitrary types. The finite control runs the waiting rule directly. For context, [Hell et al., Min-Orderable Digraphs](https://cs.indstate.edu/~arash/publication/min-order.pdf) discuss list homomorphism via arc consistency. The finite feasibility problem here maps into an ordered reflexive target with lists. The additional statements specify the ordered negative certificate, prefix behavior and loss cost.

## Slot losses and proof obligations

A particular loss pattern defeats every assignment iff it contains all positions where some nondecreasing sequence is eligible. Therefore for a downward-closed family of possible losses the schedule survives them all iff every such sequence has an eligibility mask outside the family. With nonnegative integer costs, the cheapest way to prevent service is to minimize the sum of eligible-position costs over these sequences, when queries exist. Zero costs are allowed. SlotLoss.lost, tolerance and budget give the exact threshold test including equality. Decisions can adapt to losses at the affected slot. A fixed assignment made before any loss has a different guarantee.

FailedSlots.assignment translates alternative proof selection on given inventories into eligibility. A query must have some valid certificate inside its assigned inventory. No least certificate is needed. For trace observers it suffices to test the entire inventory by monotonicity. countermodels turns the negative witness into a chain with a legal world for each time agreeing with the anchor on all rows in that inventory and changing the selected response trace. These worlds may differ across slots. Loss of service in a slot leaves the inventory plan fixed. Loss that destroys rows needed later or changes future inventories needs an explicit model of those effects.

## An unbounded separation

Fix any positive n. With 2n+1 slots, repeat n times a list of queries each excluding one time, in descending order of that time. Each list also starts with an unrestricted query whose excluded index is beyond the horizon. The resulting total order tolerates any n lost slots. Yet any two plans share a slot.

More generally for k slots, at most one surviving time can be rejected per layer by a nondecreasing obstruction sequence. Conversely, with at most n survivors, assign each to the next layer, padding lost positions by the next unrestricted query or the last query of the final layer. Thus feasibility means more than n survivors. ReverseOrder.atMost and QuotaLaw.obstruction prove the bounds. quota, threshold and intersect prove the exact minimum and the impossibility of even two disjoint plans, for arbitrary positive n. Counting disjoint backups can underestimate actual tolerance by an arbitrarily large amount even with total precedence.

SlotStore.realize transfers every eligibility relation to deterministic Boolean observations of an unlisted reference row. A slot holds one physical copy, or none if erased. Each row is a vector indexed by queries. The legal domain requires agreement with the reference on eligible bits and leaves the other bits free. The all-zero anchor is legal. Changing just one reference bit and all its constrained copies witnesses failure of an ineligible slot. single, contiguous, eligible and reliable verify the storage and the sharp threshold. This measures rows, with unbounded bit width across instances. An inventory row certifies a classified logical read at a different site. There is no identification with an actual native row, receiver, bandwidth limit or provider error.

## Checks

A fresh Sol independently derived the waiting rule and supplied a three-query incomparable separation. A second Sol audited the actual types, including tied assignments, empty inputs and the role of the logical reference row. CPU and inference cost unknown. chain_control.py checked direct assignments, every rejection sequence, weighted thresholds with a zero cost and causal earliest service in 36,222 small eligibility and loss instances. It tested all 10,920 masks for the quota family from n=1 through 6 and enumerated 32 legal states in a three-bit copy example. No Vepo operation corresponds to an abstract slot outage here. Next test whether uninterrupted eligibility restores equality with disjoint backups.

## Replay

Slot 29 vfr-1219-lean, owner ~/repos/vepo, Git d6036f206787580a4b0f6d8548b43e1579589ecf, pinned CLI/MCP 2bb27f6. Guarded op 3190 from 3bf7ed6ef5414a96b1ab355624d07a6c26316072c94a6a3919e24a256d3f2281 to 6667b2521e6afdcb191b6c0f7ba777f6af207c29fa0117eb82a51a6cc56564bf. Sync and verification of 225 paths by revision, bytes and mode. Configured check selected cargo fmt only and passed with the inherited host lock advisory. No Rust tests selected. Usage review showed no recurring Vepo failure.

    set -eo pipefail
    for round in 5 13; do python3.13 -B ~/repos/vepo-research/Tools/exchange.py check "$round"; done
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-obstructions/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/chain_control.py
    CHECK_CHANGED_FILES="$(vepo ls 6667b2521e6afdcb191b6c0f7ba777f6af207c29fa0117eb82a51a6cc56564bf research/lean)" vepo check

Pinned Lean 4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36), Std. Clean audit checked 999 theorems in 183 modules. 83 axiom free, others within propext, Classical.choice and Quot.sound.
