# Keeping evidence resident across ordered queries

19 December 2026. Checked Round 13 Algebra, SHA-256 a030b3491f357e6ea1bea49382586b101cd6cceb3d5b61a2a728cc1b07aadbbd, manifest 93ba41bed2d9637615fefd56b2b9d3e7673b69f2872a34e8647130dba77adb02. Uses the response model of Round 5 Computation, 296fe35d3b3f2b0f74fa2b5d9d7b5661d9f7308467f7627bd1c878356c80d5fd. Both integrity checks passed.

## Decision rule

The released fixed-evidence scheduling claims survive. A block contains all its proofs simultaneously. A row can have just one uninterrupted stay, possibly across unused slots. A schedule has k slots with unused slots allowed. Multiple queries may occupy one slot. The supervisor can compare two proposed rows at a time even when queries have precedence constraints.

Given the proposed inventories in slot order, for each prerequisite p of q, each row r of p and each row s of q, check that some occurrence of r is no later than some occurrence of s. Include p=q and r=s. With contiguous stays, these tests plus a slot for every query are necessary and sufficient. Place each query at the earliest time by which every row it or its prerequisites use has appeared. If an own row has already disappeared, each prerequisite row must have appeared strictly earlier by the pair tests. That contradicts earliest placement. The rule works even with infinitely many requirements and finitely many slots. It is an existence theorem with no throughput constraints.

## Map to Lean

All statements use namespace Resident. OrderedBags.earliest and pairLaw (file and theorem names) require a reflexive transitive precedence relation. BagChoice.pathLaw gives the free-order case for every budget k and any predicate on the inventory. The graph is on used rows, with diagonal pairs ensuring vertex coverage. For ordinary nonempty finite graphs, imposing cardinality at most C gives the pathwidth convention C−1 when minimizing C over all path lengths. The formal statement uses predicates on bags, avoiding a subtraction convention on empty graphs. Compare [Fomin, Heggernes and Telle](https://fedorvf.github.io/articles/2005/2005a.pdf) on pathwidth and linear layouts. No novelty claim.

BagCuts.fromIndex and fromCuts convert nondecreasing assignments to cumulative half-open cuts and back. LiveRows.mandatory shows every feasible inventory contains every row with first use before the right cut and last use at or after the left cut. interval and realizes prove that this exact inventory works. fixedLaw needs downward closure to drop surplus rows. downward proves that even for one query and one slot, uniform replacement by the actual demand forces that assumption if arbitrary extra inventory is allowed.

GreedyCuts.extensionLaw characterizes monotone advancement by the longest possible block. When a feasible endpoint is beyond a later start, some feasible block from that start must end at least as far away. Exact suffix trimming suffices. wins proves endpoint dominance after every number of steps, and optimal handles dead ends. ResidentLaw.greedyLaw proves exact feasibility by slot budget, even for zero slots and zero queries. Positive budgets require that the empty inventory fit. Padded interior cuts keep rows spanning the gap. The Lean maximum uses classical choice. Neither the linear scan time nor the released panel counts are formalized.

## What changes with alternative proofs

BagChoice.choices must choose the evidence sets jointly. Necessary rows alone give a lower bound via necessary. They suffice when valid via core. For deterministic adaptive observation traces, ResidentLaw.mandatoryBound applies to all legal domains. leastLaw is exact given least certificates and traceLaw specializes it using the earlier anchor-relative replacement property. This concerns equality of complete response logs. A weaker final-answer contract may have other proofs.

A fresh Sol reviewer supplied the abstract failure sequence. WitnessBits and PrefixTrap realize it with actual legal worlds and deterministic queries. Use four rows a,b,c,d, two bits each and the all-zero anchor. Require the first bit of b to be zero when the first bits of c and d are both zero. Read the first bit of a, the first bit of b, the first bits of c and d together, then the second bit of b. shape gives exactly the upward closures of {a}, either {b} or {c,d}, {c,d}, and {b}. Capacity two admits the first two queries together, forcing b. That row cannot leave before the last query, crowding out {c,d}. No complete schedule at any budget starts this way. Instead use {a}, {c,d}, {b}, serving the middle queries together. localMax, blocked and threshold prove the failure and the exact three-slot minimum. Trying to reuse a as one of c,d would let the first three queries fit jointly and loses this control.

A separate fresh Sol audited the types including the distinction between slots and nonempty blocks, diagonal checks, log scope and absence of performance results. CPU and inference costs unknown.

## Controls and scope

resident_control.py checks 1,023 fixed-order instances, including zero queries, against all assignments of queries to slots until success or exhaustion. It evaluates 21,952 precedence instances by explicit placement, including componentwise earliest times. The 224 legal bit states recover the predicted minimal certificates. With reload allowed, the failed first choice can finish in three slots. Even a,b,a at capacity one separates reload from continuous residence. With gaps in residence, inventories {a,b}, {b,c}, {a,c} cover every pair while never containing the triple.

This tests an abstract memory contract. There is no assumption of a native verifier supporting these choices. No real Git panel counts, timed claims, perceptible reads, asynchronous failures, receiver implementation, or changes to Vepo follow from the proof. The next question concerns certification of impossible placements when least proofs do not exist.

## Replay

Slot 29 vfr-1219-lean, owner ~/repos/vepo, Git d6036f206787580a4b0f6d8548b43e1579589ecf, pinned CLI/MCP 2bb27f6. Guarded op 3186 from acd8659399e1928af722e5a902a209248762a86fc222c592c02609243ff12ea8 to 3bf7ed6ef5414a96b1ab355624d07a6c26316072c94a6a3919e24a256d3f2281. Sync and verification of 217 paths by revision, bytes and mode. Configured check selected cargo fmt only and passed with the inherited host lock advisory. No Rust tests selected. Usage review showed no recurring Vepo failure.

    set -eo pipefail
    for round in 5 13; do python3.13 -B ~/repos/vepo-research/Tools/exchange.py check "$round"; done
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-resident/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/resident_control.py
    CHECK_CHANGED_FILES="$(vepo ls 3bf7ed6ef5414a96b1ab355624d07a6c26316072c94a6a3919e24a256d3f2281 research/lean)" vepo check

Pinned Lean 4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36), Std. Clean audit checked 964 theorems in 176 modules. 80 axiom free, others within propext, Classical.choice and Quot.sound.
