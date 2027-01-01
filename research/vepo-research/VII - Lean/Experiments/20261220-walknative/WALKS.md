# Certifying a history comparison from a parent list

The input graph is a finite list of directed pairs (child, parent). IDs are natural numbers ordered by lexical rank. The graph can have cycles, duplicate edges, isolated vertices and sparse IDs. A zero-edge walk exists at every source even if no edge names it. The trusted input is this graph, the ordered input word, and the ID correspondence. Distance claims are untrusted.

For each input, supply a sheet of pairs (candidate, shortest distance). An absent candidate claims unreachability. Check three conditions.

1. The input has distance zero.
2. For every edge whose tail has a distance, the head has a distance at most one larger.
3. Every named vertex except the input has an incoming edge from a strictly smaller distance.

The second condition bounds every walk from below by the reported value. It also forces the smaller predecessor in the third condition to be exactly one step closer. Following predecessors gives a walk realizing the bound. No separate topological order or trusted BFS is needed.

## Entry points in Envelope.AuditWalk

- `checkLaw` accepts exactly the sheets with the correct pairs. Identical duplicates are harmless. Different distances at one key fail.
- `profileLaw` lists every common candidate and its minimum total on a nonempty word. Only the first source's keys need to be considered. Arity below two has no winner.
- `submit` takes edges, a word and a list of source sheets. Repeated outer source entries must carry identical lists, including order. Unused sources are checked for this consistency only. Outer absence means rejected input. Success returns ordered maxima and two optional (ID, score) answers for the full and reduced word. Inner absence is a legitimate observation. `submitLaw` and `bad` characterize both cases.
- `decideHistory` takes a common exposed list, two graphs and two functions providing one sheet per source. It checks the exposed rows before using the existing diagnostic. An outer none rejects a book. An inner none certifies full substitution. A returned counterexample satisfies `Duel.Correct`. `stable` links the decision to strict probes independent of fresh priorities.

## Replaying the evidence

    python3.13 -B research/lean/library.py check Envelope.AuditWalk.Snapshot.result0
    python3.13 -B research/lean/walk_controls.py

The first command rebuilds the entire import closure, including ten kernel decisions on five actual extracts in WalkSnapshot.lean. SNAPSHOT.json maps each case and rank to its original disposable ID. Cases 0 and 1 test the same old pair below and at its score. Cases 2 and 3 use repeats and a singleton before doubling. Case 4 is the undoubled lexical tie. Corrupted copies omit a source's zero-length path.

The second command includes a fresh disposable repository. The script compares graph parent multisets with a separately specified construction, orders the hexadecimal IDs, proposes distances and answers, and sends concrete equalities to Lean for kernel reduction. Fresh IDs vary. The proof concerns the supplied pairs and ranks. Extraction, completeness of the snapshot, mapping of names, and the actual choice made inside Vepo remain external.
