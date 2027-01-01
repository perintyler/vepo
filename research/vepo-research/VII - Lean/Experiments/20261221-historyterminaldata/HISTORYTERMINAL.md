# Certifying edge additions with terminal probes

```lean
import TerminalLine
open Envelope Envelope.HistoryTerminal
#check HistoryTerminal.patch
#check HistoryTerminal.localLaw
#check HistoryTerminal.sufficient
#check HistoryTerminal.law
#check HistoryTerminal.lineLaw
#eval HistoryTerminal.endpoints id 6
```

For a known reference graph A, ask whether the raw winner on [x,B] is y. The distinct visible sites x,y must have y terminal, meaning no edge leaves it. Give fresh tip B a direct edge to y and a private chain to x of length k + 1 if y has smaller ID than x, or k + 2 otherwise. The answer is positive precisely when a route from x to y has length at most k. This includes the case of no route.

## When a list suffices

Use a common numeric bound and parent-closed exposure on boxed DAGs. Each candidate contains all reference edges. Every target must stay terminal. Call a possible new visible edge a→b covered if some listed query is false on A and there are reference paths x→a and b→y whose lengths plus one total at most k.

* Cover every possible new visible edge and agreement with A on the list is equivalent to unrestricted substitution. Each new edge alone would turn on a bit, and further additions preserve its route.
* If the family includes the graph obtained by adding each possible new visible edge by itself, coverage is also necessary. A route meeting the cutoff in a singleton extension either already existed or can use the inserted edge just once. This path argument works with cycles as well.

With empty A and only the combined addition x→a→y, the cutoff-two query detects the change but neither edge is covered. With A containing x→a, adding a→y is covered but simultaneously deleting x→a defeats the check.

## Plain line

For n ≥ 2 take A to be the named consecutive chain. Allow every forward shortcut, in any combination. Ask from the first vertex to the last at cutoff n−2. Any shortcut saves at least one step relative to n−1. Thus one bit suffices. For n = 2 there are no shortcuts. Chain length grows with n, unlike the short probes in HISTORYREFERENCE.md.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryTerminal.lineLaw
python3.13 -B research/lean/historyterminal_controls.py
```

The disposable fixture provides a ranked DAG. The path queries and added edges are modeled. No native API or implementation guarantee follows.
