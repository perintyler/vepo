# When is a maximal list a safe key?

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1. Verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Answer for a fixed DAG

Fix the history, visible names and a possible ordered maximal list u of at least two inputs. The cache wants to answer every request having this same list, including repeats and arbitrary insertion positions. The Round 2 answer includes the maximal list, the raw winner or absence and the reduced winner or absence. Scores and merge payloads lie outside that answer. This changes requests in one history. The original substitution theorem changes histories on identical requests.

If u has no winner then every request in its class lacks a winner. Otherwise let b win on u. Consider every visible ancestor x of any member of u, including the members themselves. The list is a safe key exactly when

1. every such x can reach b, and
2. for each candidate c common to u that x also reaches, x is at least as close to b as to c.

Visibility of just the candidates common to u suffices for a simpler test under unit rows. Require b to be the sole common candidate and require every visible ancestor of any input to reach it. To see why uniqueness is necessary, take x=c and use the unique zero distance. The second requirement still matters for a branch leading to a disconnected sink.

If any request of length at most |u|+k loses b, the same loss can be exposed by appending exactly k copies of a single allowed ancestor to u. Loss can mean a new winner or disappearance. It need not preserve which of these happened. Even two sinks reachable from both inputs can jointly eliminate all answers when each sink repeated by itself leaves a winner.

## Lean map and boundaries

Namespace Envelope.MaxKey. MaxClass.Class fixes the entire first-occurrence maximal list. Free means distinct and pairwise incomparable. members recovers that ordered sublist. permPick uses shortest-cost sums to move other operands to the end without changing the winner. Admits permits existing members and inputs reached from u that cannot displace a member. extendMax preserves the exact order.

Covers requires that every operand in the class be admissible. MaxCover.covers obtains it from transitivity of distinct reach on visible inputs via a finite maximal-element argument. OneAncestor.loses splits infeasibility from a rival gaining enough on the sum. onePrice accounts for ties. compress needs coverage and a realized free winning baseline. It works on all class members, including arbitrary insertions. MaximalKey.checkKey gives the local test above. allVisible uses the zero-length identity and self entries. MaxAnswers.reuseIff bridges the winner predicates to exact equality of the three answer components.

JointAncestors.exactKey removes coverage and all graph hypotheses for the all-budget test. Require b reachable from every possible operand, and compare distances to c only if one class member both contains x and can reach c from every input. Necessity uses the preceding duplicate theorem inside that particular word. For sufficiency, one class witness gives all the inequalities required to sum the additional costs. localAlong reduces joint feasibility at a possible x to individual reach plus baseline feasibility if reach composes through visible names. The proof filters a witnessing word to sources reaching c, retaining their dominators, then rebuilds the ordered baseline. Quantifying over possible operands can still be expensive for arbitrary rows.

MaxBoundaries covers empty and singleton keys. Under coverage the empty key is safe. With a visible reflexive input the singleton is unsafe in the full word model since duplicating it enables a comparison. emptyAnswer for arity at least two handles absence. The cycleBreak example uses a detached pair with mutual reach and two inputs leading to a hidden root. Adding both members of the cycle preserves the maximal list but removes the winner. No individually admissible repetition does this. Reach is transitive. MaxAnswers.lostPair gives the separate failure of prescribed disappearance on a DAG.

Fresh Sol challenge supplied both boundary examples and identified the coverage condition. A separate fresh Sol type audit confirmed the quantifiers and visibility restrictions. An empty class can make the arbitrary-row criterion vacuous. Inference costs unknown.

## Equal graph answers, unequal native payloads

max_control.py checked 21,504 requests of lengths two through four on 64 forward-edge subsets on four IDs, including 354 disappearances from a winning maximal list. It found 20 unsafe classes with baseline winners. Bounded concentration and the all-visible test agreed. Both boundary examples passed separately.

ancestor_fixture.py built two old private arms of length two with a common root, a chain of five edits from the first tip a carrying markers 2,1,3,1,0 and a far port joining that chain to the other tip. Anchor is a child of a with marker 2. Query [anchor,far] conflicted. Adding a changed the raw winner from the root to a while keeping a conflict. Adding the first chain vertex instead changed the winner to a and composed cleanly. Three insertion positions and both pair orders were tested.

For a stronger test, add chain vertices at positions (1,4) or (2,3), indexed from one. Both requests have four distinct operands. The entire common ancestor set and every sum agree by an independent BFS of stored parents. Totals were 12 at a, 16 at its private parent, 15 at the root. The maximal pair still prefers the root at 6 in both requests. Yet the first composed cleanly to marker 2 and the second conflicted with marker 0. Both pair orders agreed. Thus even adding the entire raw cost table to the ordered maximal key cannot certify native marker or conflict reuse across requests.

The saved crates/vepo-direct/src/lib.rs around lines 3354–3404 filters contributions equal to the merge base and requires at least two eligible differing contributions for that text repair path. This is consistent with the differing results. Neither branch tracing nor equivalence of the CLI binary to the saved sources was established. No product changes. The result does not challenge substitution at a fixed request with separately matched payloads.

[Hemaspaandra, Hemaspaandra and Rothe](https://cdn.aaai.org/AAAI/2005/AAAI05-016.pdf) distinguish eliminating one winner and electing a given replacement in preference aggregation. Here additions can remove feasible candidates and must retain an ordered list of reachability maxima. The result builds on the previous coordinate bound. No priority claim.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. Clean CLI and MCP 2bb27f6. Guarded op 3215 from c4c6d05a1c93195749632ad235aef7da58bdd5fa632e1b4d154d02e24e5694da to 6d16041f92ff56d2754a57dc9ff7d22fcf3794588c9b4c5c5d05c5cb85aeeb70. Sync and 309 files verified by path, full revision, bytes and mode. Configured cargo fmt passed with host lock advisory. No Rust tests selected. Usage review found no recurring Vepo failure.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-maxkey/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/max_control.py
    python3.13 -B research/lean/ancestor_fixture.py
    CHECK_CHANGED_FILES="$(vepo ls 6d16041f92ff56d2754a57dc9ff7d22fcf3794588c9b4c5c5d05c5cb85aeeb70 research/lean)" vepo check

Next characterize equivalence of request prefixes under all suffixes and future graph additions.

Pinned Lean 4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36), Std. Clean audit checked 1,333 theorems in 252 modules. 96 axiom free, others within propext, Classical.choice and Quot.sound.
