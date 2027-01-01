# No fresh target is needed for completely unread rows

Round 10 Algebra SHA-256 26bae56bb67e2f9267f0a7fad03c8f8736e1f806d28127b158233e9cc6b7caba, manifest 92dc3ef1facc56d2c6a0a318cf8fdf80b9e5780e64acffadcc8d62e9bbe802ea. A universal ancestry certificate can test **only named targets** when every pending row contributes zero known outgoing edges. With partially known outgoing edges, one fresh test is sufficient and sometimes necessary. This improves the decision criterion, without a timing or asymptotic claim.

## What is checked

The graph is finite, acyclic and directed from each vertex to its parents. Each edge costs one. PartialGraph.Partial specifies known edges K, a finite named set I including all observed endpoints and pending rows U inside I. Completion keeps all known edges and allows extra edges only from U or new vertices, subject to acyclicity and finite edge support. Isolated extra IDs have no effect. No degree or height promise restricts completions. Terminal says every pending row has no known outgoing edge. Whole-row revelation satisfies this. It does not say these rows must be terminal in a completion.

Inputs can be any word of named vertices including repetitions. Envelope.Sum adds path lengths once per occurrence. Best orders feasible candidates by score and then lower ID, Picks suppresses arity below two. Observer.Same compares ordered maximal inputs, the raw winner and the maximal-input winner, including absence. It does not expose distances. Repetitions allow positive integer weights. The theorem verifies the information content of a set of rows. It does not check whether a reader could have discovered them in that order.

## The candidate-specific completion

For each x keep K and add p→x for every pending p that x cannot reach in K, counting x itself as reachable. The star is legal. After an added edge no further such edge can be used, since every later vertex is already reachable from x. If any completion has a route from a named input to x, the star can shortcut the route at its first new edge. The pending tail cannot be reachable from x in K without creating a cycle in that completion.

The useful inequality compares all rival routes. Take a route of length n to x in some completion and a shortest star route to x of length b≤n from the same source. For every star route of length m to rival d there exists a route to d of length l in the given completion with l+b≤m+n. A known route works directly. Otherwise follow the old n-route to x and then the known suffix to d. The star prefix through x had length at least b. Summing these inequalities shows that every winner in every completion also wins in its own star with score no higher. Lexical tie comparisons are preserved. StarWinner.possiblePick is an equivalence since the star is itself legal. Conversely the winners of different queries need not be jointly attainable. SeparateWinners.conflict exhibits two words with opposite reach requirements.

Certainty.certificate separately proves that any lost maximal tip is detected by targeting that tip. If the maxima remain fixed, the winner argument applies to both input words. Any existing known answer remains feasible. If absent, the first feasible candidate would give some new winner. FreshSink.leastFresh shows that the earliest unused rank represents all possible unnamed winners. This statement uses natural-number ranks. To model arbitrary fresh insertions, reserve a rank before the named ranks for the single-fresh test. A concrete finite completion can be ranked preserving its order. The rank embedding is an interpretation, not a separately formalized representation theorem.

## Eliminating the fresh test

A fresh winning target has to be reached from every source by a final edge out of some pending row. If all chosen final tails are the default winner, it is already strictly closer in the known graph. Otherwise pick one such tail p different from the incumbent. When the incumbent is absent take an arbitrary placeholder. Aim all routes at p instead. Every other tail can go directly to p because p is terminal in K. At least one route now saves the last hop. The star aimed at p cannot improve any rival via p, again by terminality. Hence p strictly beats all known rivals. NamedOnly.namedWitness proves this stronger conclusion. No tie placement for a new ID can evade it.

NamedOnly.namedOnly gives both directions for the entire observer. Incumbent.comparisons reduces each winner comparison to the incumbent and the current target alone. Its splice relation lists exactly the old paths and paths made of a known prefix, a permitted edge to the target and a known suffix. This avoids assuming a shortest-path oracle.

## Boundary and controls

PartialBoundary.counterexample has tips 14 and 13. Vertex 14 points to 12 and 1, 13 points to 6, and vertices from 12 down to 2 point to their predecessors, with an extra edge 11→2. Partially read rows 6 and 2 allow additional edges. Both tips remain maximal and 1 wins every named test. Adding edges from 6 and 2 to 0 makes 0 win with sum 6 against 7. WalkCheck links the executable finite tables to the relational graph. An initial hand example made the known way to the first partially read row too short. The corrected test lengthens that route. The Python numbering is a relabeling, with the same strict comparison.

pending_check.py takes replayable parent sequences and None for a completely unread row. It computes distances and returns a named witness target or None for certainty. star_control.py checked all 543 directed acyclic graphs on three named vertices and one potential fresh vertex, all compatible read masks and eight words per case. Of 21,400 comparisons, 9,708 changed. Every changed completion had a named witness. The returned witness or absence agreed with explicit named stars in all cases. The Python implementation is tested separately. The Lean proof does not certify its parsing, loop bounds or memory behavior. No native mutable provider is assumed. Prior disposable CLI checks address ancestry observables, not this hypothetical completion oracle.

Fresh Sol independently derived the relative inequality and suggested the incompatible joint-winner control. A separate Sol audited both the initial and terminal-row statements, noting the distinction between fixed ranks and arbitrary fresh insertions. Inference costs unknown. [Jin, Liu, Ding and Wang](https://bolinding.github.io/papers/vldb11reachability.pdf) study probabilities of bounded distances in uncertain graphs. Here the quantifier is universal over legal extensions, and joint shortest-score comparisons with ID ties determine the observable.

## Replay

Owner ~/repos/vepo, Slot 29, base d6036f206787580a4b0f6d8548b43e1579589ecf. Clean CLI/MCP 2bb27f6. Guarded op 3149 on vfr-1219-lean from 7f89b70aa8740dd1b3c686fbafd463ec510eb8ee8244c7a23a7b03f5d4cef345 to 542049874537f695c569d8fbc47e01727c771db38baf879e16f1d4dce55fd620. All 130 paths checked by mode, bytes and full revision. Scoped check selected cargo fmt only with inherited host lock warning and no Rust tests.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 10
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-star/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/star_control.py
    CHECK_CHANGED_FILES="$(vepo ls 542049874537f695c569d8fbc47e01727c771db38baf879e16f1d4dce55fd620 research/lean)" vepo check

Lean 4.37.1 fresh replay of 97 modules and 584 named theorems. 67 axiom-free. Overlapping counts propext 517, Quot.sound 479 and Classical.choice 455. Core results use these three standard axioms. Next examine the Round 14 projection congruence and the effect of repeated and shared choices. Public Round 14 verified.
