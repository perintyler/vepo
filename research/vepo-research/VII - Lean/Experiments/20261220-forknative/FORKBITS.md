# What does one old-target question buy?

Consider a list of possible histories with visible IDs 0 and 1. In the baseline they have no parents. Each of the other n possibilities gives both vertices one common parent c, where c ranges from 2 through n+1. We want to identify the possibility. The selected panel in [PANELS.md](PANELS.md) already uses exactly n threshold tests on this family.

A trial either returns the correct Boolean answer or announces an erasure. At most e trials disappear in this way, including retries. The marker tells us which trial was lost. Assume n is positive. Set L = floor((e+1)/2) and H = e+1−L.

| Interface | Minimum worst-case trials | Lean theorem in Envelope.ForkTests |
|---|---:|---|
| Adaptive stable request | n+e | exact |
| Fixed stable requests | L+nH | fixedExact |
| Fixed visible word, winner label and score threshold tests | n(e+1) | thresholdExact |

With only the baseline, no question is needed. A different interface that returns the actual winner ID or absence on the original [0,1] needs one successful call for all n. See fullName. Its input includes the original graph book.

## Worked case

```lean
import ForkPopulation
open Envelope Envelope.ForkTests
#eval arranged 3 2
#eval toll 3 2
#eval (labels 3).map (fun i => (arranged 3 2).map (singles i))
example : toll 3 2 = 7 := by decide
example : 3+2 < toll 3 2 ∧ toll 3 2 < 3*(2+1) := by decide
```

The four histories have labels 0, 2, 3, 4. For two erasures, use seven fixed questions with exception labels [0,2,2,3,3,4,4]. At label c the answer is true precisely in world c. Every pair differs in at least three positions, so the surviving positions identify a unique row. The fixed theorems prove separation. The adaptive tree can return the label in five trials by asking about each variant and retrying losses. Visible threshold tests alone require nine fixed trials.

## Why the fixed bound changes

* A late request extending the history can ask if a given old ID wins. A stable request also meets the fresh-tip, safety and policy neutrality conditions in [BALLOT.md](BALLOT.md). Renaming the hidden parent between variants preserves the distances and its order relative to either visible ID. Thus a visible target has one answer across all variants. A hidden target can win only in its own variant. Each question has at most one exceptional world.
* A fixed list must separate any two worlds in more than e positions. Only the questions exceptional at those worlds can do it. The cheapest allocation uses L questions for one and H for each other world. A threshold on the visible word can only distinguish a variant from baseline by asking for its specific hidden parent.
* To single out baseline, choose a late T. Tip T points to 0. Tip T+6 points to T+1 and T+5. The former points to 1. The latter follows T+4, T+3, T+2, 0. Baseline wins at 0 with score 6. In a variant the hidden parent scores 5. The two tips share no fresh ancestor. The test works under every permitted tie policy. A separate block of fresh IDs can be allocated for each question in the fixed list.

The order hypothesis matters. With visible ranks 3 and 4, shortening the longer path by one makes a tie at 5. Asking about 3 then splits hidden ranks 1 and 2 from 5 and 6. The singleton proof cannot be applied to such a ranking.

## General finite lists

For d selected panel entries, population supplies a fresh adaptive tree returning the whole key in at most d+e trials. It also gives a fixed list of d(e+1) fresh requests separating every inequivalent pair. These are upper bounds. Blocks are disjoint along a branch or fixed schedule. The fork-specific adaptive tree in exact can retry the same request. No independence, native ID allocation, perpetual failure recovery, unmarked errors, byte savings or timing guarantees are assumed. Existence proofs use classical choice. The controls run executable parts and independently check small instances.

```sh
python3.13 -B research/lean/library.py check Envelope.ForkTests.population
python3.13 -B research/lean/forkbit_controls.py
```

The disposable Vepo control reads parents and computes answers separately. Empty or relabeled projections and the fresh extension are model cases. The test does not establish that the native system supplies this interface or realizes arbitrary parent graphs.
