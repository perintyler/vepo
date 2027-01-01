# Exact price of sharing a branch

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1. Verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Same private unit arms as in the two preceding experiments. Both paths have length d>0 in one DAG and d+1 in the other. Leaves 0 and 1 precede the common root 2 in the lexical order.

## Decision

Let M count all fresh vertices, m≥2 the surviving operands, and q the allowed number of fresh vertices with at least two distinct parents. Put j=M−m. Observing only the winner after stable reduction distinguishes the two histories for some common extension exactly in these cases, with M≥m.

* q=0 is impossible.
* If 1≤q<m−1, require (m−1)j > md+m−q.
* If q≥m−1, require (m−1)j > md.

These thresholds hold both with unlimited parent counts and with at most two parent entries per added vertex. They apply to any extension predicate accepting all binary extensions. Repeated parent entries do not make a fork. The same fresh graph applies to both histories, with names disjoint from old IDs. Disconnected components count.

At fixed m≥3 one branching vertex costs exactly one extra vertex over the unrestricted optimum. For m=2 it suffices at the unrestricted minimum. Allowing the arity to vary gives

    unrestricted            U = d+1+ceil(2 sqrt(d+1))
    at most one branch          min(2d+3, U+1)

The second equals U at d=1,2 and U+1 for all d≥3. Thus the cost of maximal reduction relative to a full word is of square-root order for this family.

## Proof and map

Envelope.Arms.Limited uses the same observation and unit histories as Reduced. It adds ForkInputs.Forks, counting IDs that satisfy Multi, and an arbitrary extension predicate. Binary caps parent-list length at two. ForkLaw.forkLaw proves the criterion. ForkNeed.EnoughF retains the baseline requirement even when it follows from the stronger inequality.

Fix a changing pair of winners, the root and a nonroot target. As before each input is fresh. Charge the root at least d+1 per input. RouteCaps.caps gives a bound of v+1 per path to the target and m+(m−1)v overall, where v≤j. Either v<j or the target ranks before the root. This preserves the strict inequality despite possible ties.

When every fork is on the query, a unary input has no fork along its chosen route because inputs are incomparable. Its root path follows that same route at least until reaching the target and the remaining root cost is at least d. ForkCharges.localCost bounds the total saving over the root's prefix costs by qv. A switch requires v≥2. For q<m−1, qv≤(m−1)v−(m−q).

With a fork elsewhere at most q−1 inputs branch. Each unary input either pays at least d+2 to reach the root or has a path to the target of length at most one. In the former case apply the total incidence bound. In the latter, save v on that one path and apply individual bounds to the others. sharedCost propagates the disjunction through the sums and sharedLimit combines the bounds. ForkNeed.forkNeed and forkChange handle ties, absence and both directions.

When q≥m−1 reuse the preceding fan. Otherwise Relay.relay attaches a shortcut to leaf 1 at the head of the chain to 0. Keep the anchor pointing to 0. Of the m−1 inputs attached to the head, exactly q−1 also point directly to 1. PortPrices and RelayCosts give the nonroot cost m+(m−1)j and root cost m(d+1)+m−q in the shallow graph. The deep cost increases by m. RelaySwitch.relayFit chooses the least sufficient chain for strict separation. The construction may leave budget unused.

ChooseArity.tile factors the criterion into two positive widths r=m−1 and s=j−d with rs≥d+1 and r+s≤M−d−1. The integer halves of a given total maximize the product. balanced and chooseArity prove the square inequality without real arithmetic. oneMore and oneLess work at fixed arity. chooseOne handles the arity-two exception, and oneOptimal uses r=2 and s=d−1 for d≥3. The first two values follow by direct substitution.

## Tests and limits

A fresh Sol critic independently supplied the same construction and proposed using a longest shortest path. Local charges avoid having to choose compatible shortest paths. A separate Sol type audit confirmed counts, scope, ranks and the free-arity result. Costs unknown.

fork_control.py checked 13,312 tiny queries over every forward extension of three fresh vertices in one fixed rank order, with no switches. More discriminating controls used d=1..15, m=2..13 and all q=1..m−1 at threshold and one below. All 2,340 predictions held. Independent enumeration of arities agreed with the two optima for depths 1..128.

relay_fixture.py built three-input, six-fresh-vertex witnesses with one shared branching vertex. BFS on stored edges chose the root at total eight and the first tip at total nine respectively. With Git marker 0, the anchor also carried 0 and both edits to 2 agreed. Composition was clean in both histories. This defeats an inference from changed winner to changed conflict status. After adding an older Git baseline with marker 3 and editing it to the common root marker 0, all inputs differed from Git. The extra ancestor is dominated by the root. In both input orders the shallow history composed cleanly to 2, while the deep history conflicted with marker 3. These observations do not prove which internal path ran.

The saved crates/vepo-core/src/store.rs around lines 1492–1589 reduces operands, computes BFS totals and uses a lexical tiebreak. crates/vepo-direct/src/lib.rs around lines 3166–3353 passes the pinned inputs into repair and returns early when no repairs are needed. These are source observations on the Slot. The CLI was built at a different revision. Neither source correspondence nor rendered merge is part of the Lean claim.

[Princeton's common ancestor specification](https://www.cs.princeton.edu/courses/archive/fall23/cos226/assignments/wordnet/specification.php) uses minimum combined path length for pairs. This result prices branch reuse and query arity for distinguishing two histories. The integer product bound is elementary. No priority claim.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. Clean CLI and MCP 2bb27f6. Guarded op 3210 from b0bb2db9091e013797c4fb0b270d3c8e264555b39e506463cd2775c122ee6f2d to d13b5b04b0d381c94ce83c63ce4a81b6be37699df19a7ba152974819f0f5228d. Sync and 291 files checked for path, full revision, bytes and mode. Configured cargo fmt passed with host lock advisory. No Rust tests selected. Usage review found no recurring Vepo failure.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-forks/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/fork_control.py
    python3.13 -B research/lean/relay_fixture.py
    CHECK_CHANGED_FILES="$(vepo ls d13b5b04b0d381c94ce83c63ce4a81b6be37699df19a7ba152974819f0f5228d research/lean)" vepo check

Next quantify duplicate sensitivity of the raw winner and test whether an unchanged maximal list can hide an actual CLI conflict change.

Pinned Lean 4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36), Std. Clean audit checked 1,260 theorems in 238 modules. 94 axiom free, others within propext, Classical.choice and Quot.sound.
