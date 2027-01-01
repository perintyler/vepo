# What isolated appends reveal

Set the parent cap on every new vertex to zero. Each new ID is an isolated root. The query can still mix old and new IDs. A word is mixed if it contains at least two distinct symbols.

## A fixed pair of bounded histories

For a mixed word, agreement on all such futures holds exactly when both conditions hold.

* The two histories have the same reachability between **distinct** exposed IDs.
* Every injective naming of the word using only old exposed IDs yields the same ordered maximal list and the same raw and maximal winner IDs, including absence.

Use two symbols to name any distinct exposed IDs x and y. Give every other symbol its own isolated fresh name. The first occurrence of y survives in the maximal list exactly when x cannot reach y. The test works in either direction, even if the rows allow cycles. It cannot detect a change of self-reachability this way.

If any fresh vertex participates in a mixed word, it survives filtering. No other vertex can reach it, and it reaches only itself. Neither comparison returns a winner. The ordered list still carries information. An unmixed word needs the old repeated-site winner test alone. A repeated fresh ID can win the raw comparison.

## When the word is too wide

A word with more distinct symbols than the cap k on old exposures has no all-old naming. For a mixed word that leaves precisely the off-diagonal reach test. The diagonal counterexample in Lean uses a single exposed ID and arbitrary bounded rows, one lacking a self-entry. Unit rows always contain this entry.

For bounded unit rows, suppose every mixed target word is wider than k. With parentless target appends, **any source parent cap** gives this criterion for universal implication.

* If k is below two or there is no mixed target, implication holds.
* Otherwise the source must contain at least one mixed word, and any such word suffices.

A narrower mixed source may reveal additional winner differences on all-old namings. The criterion above is directional.

```lean
import ZeroWide
open Envelope.HistoryZero
#check key
#check alone
#check diagonal
#check wide
#check needed
#check law
```

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryZero.law
python3.13 -B research/lean/historyzero_controls.py
```

The rank test changes reachability by deleting an edge in a model of a disposable graph. Eighteen of sixty padded triples changed maximal list. Both comparisons were absent on every triple. The deletion and isolated vertices are counterfactual.
