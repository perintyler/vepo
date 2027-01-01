# A sharp parent bound for the target policy

Suppose two histories agree on every source query under every common legal future. We ask whether that always forces agreement on the target policy, with at most k exposed old IDs.

**It suffices to test target futures with one parent per fresh vertex.** More precisely, for each positive n, restricting target futures to at most n parents per fresh row gives exactly the same universal implication as unrestricted target futures. This holds for arbitrary policies. The old rows satisfy the bounded unit hypotheses. Source agreement still quantifies over all legal extensions.

## How to read the result

The equivalence compares two universal statements over pairs of histories. A failed implication supplies a pair on which the source agrees and the target already fails under a single-parent continuation. A fixed pair can have a score-only difference that requires a new competitor to expose. The theorem does not remove that possibility.

Use [the ten replay fields](HISTORYREPLAY.md) in their printed order. The two old DAGs differ by one hidden edge deletion. At the requested old interface cap the solver picks a shortest uncovered image. The schedule still has exactly one fresh row for each distinct original symbol.

1. Put every omitted class on a path ending at the old ID assigned to the first selected symbol. Append the path from its old end toward the retained tip.
2. Append the selected tips in first-occurrence order. Each points to its assigned old ID, except that the first tip goes through the omitted vertices.
3. Read the raw query if the selected face is the original word. Otherwise take the first-occurrence maximal query. Omitted vertices are ancestors of the first tip, and the retained tips are incomparable.

Each tip pays the length of its path to the old history once per occurrence. These costs can vary by tip. The sum is constant across old candidates, preserving the winner and the ID tie-break. Disjoint fresh paths prevent a common fresh winner. Giving the tips a shared fresh parent could break this argument.

## Why zero fails

Take the source [0,1], the target [0,1,2] and cap two. Source agreement forces equal reachability on exposed IDs. A target naming needs at least one fresh ID. With parentless appends it is isolated, survives filtering and prevents any raw or filtered pick. If it alone survives, there is no pick at that arity. The ordered maximal lists agree by reachability. With one parent per fresh vertex, a merged assignment of the triple instead exposes a 2-to-1 comparison. The two policies then separate.

```lean
import LineSharp
open Envelope.HistoryLine
#check Restricted
#check universal
#check sharp
#check law
#eval single 2 [[0,1]] [[0,1,2]]
#eval single 2 [[0,0,0,1]] [[9,0,1,2,3]]
```

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryLine.sharp
python3.13 -B research/lean/historyline_controls.py
```

The native test obtains ranks from a disposable graph. The deletion pairs, extensions and counterfactual observations are modeled separately. Compared with the [shallow replay](HISTORYTIPS.md), the single-parent schedule can have greater depth and a larger score offset.
