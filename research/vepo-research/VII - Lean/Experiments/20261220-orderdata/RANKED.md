# When visible ranks speed up identification

A list of four possibilities can require either two or three adaptive Boolean requests. The deciding factor here is the position of visible IDs among the possible hidden parents.

```lean
import RankedExample
open Envelope.RankedFork
#eval can [0,1] 2 [2,3,4,5]
#eval can [1,3,5] 2 [0,2,4,6]
#eval can [1,3,5] (3-2) [0,2,4,6]
#eval can [1,3,5] (4-2) [0,2,4,6]
```

The answers are false, true, false, true. The first list has all visible ranks before every possible parent. The second has one between each neighboring pair of possibilities. In the last two lines, two marked losses leave one and two useful questions respectively.

## Inputs and results

Use the namespace Envelope.RankedFork. Fix a common natural cut B above every visible rank. There must be at least two distinct visible ranks. Give can a list of those visible ranks, a natural depth budget and a duplicate-free list of world labels. Each label is at most B and outside the visible set. Label B represents the empty edge list. In any other world i every visible vertex has exactly one parent i, which has no parents. The example uses cuts 5 and 6 respectively. can assumes the input conditions and does not validate them.

| Goal | Theorem | Result |
|---|---|---|
| Check graph meaning | model | The exposed walk relation equals the row used throughout. |
| Classify one stable request | language | Exactly the constant bits, positive singleton tests, and upper cuts at visible ranks. |
| Identify N worlds by a list fixed in advance | fixedExact | With no losses, max(0,N−1) trials are necessary and sufficient. |
| Identify ranks in increasing order with a visible separator between every pair | adaptiveExact | A budget of k trials with up to e marked erasures works iff N ≤ 2^max(0,k−e). |
| Decide any valid finite layout | decideBudget | Use can ids (k−e) xs. Natural subtraction truncates at zero. |

The adaptive requirement is zero for zero or one possibility. With at least two interleaved possibilities it is ceil(log₂ N)+e. The Boolean procedure searches recursively through available splits, permits ineffective questions and can repeat work. Keep executable examples small. The proof supplies existence of a strategy with the right label at every required leaf. The Boolean output alone does not display the strategy.

## How a stable comparison works

Choose a visible target a and another visible vertex b. Give tip T one edge to a. A second tip has two private paths, two edges to b and four to a. Its two immediate parents lie on separate fresh branches. The visible target has total score 5. If a hidden parent exists it also scores 5. The visible target wins exactly when a ≤ i, including the baseline label B. Two distinct tips and disjoint branches exclude common fresh rivals, so the result tolerates any tie policy preserving old order. Lengthen the four-edge path by one to single out the baseline or ask for a specific hidden winner.

Every late question has one of the stated shapes even before imposing all stability constraints. Two such tests cannot realize all four binary pairs. Each added fixed test increases the number of classes by at most one. In an adaptive tree an earlier answer can instead select a different next comparison. The checked decision procedure tries both branches for each test in a finite list. Marked erasures can spend the first e attempts, while a fresh request at a later offset can repeat the same split whenever a loss actually occurs.

## Replay and limits

```sh
python3.13 -B research/lean/ranked_controls.py
python3.13 -B research/lean/library.py check Envelope.RankedFork.contrast
```

The first command builds a private source snapshot, audits its theorem dependencies and runs the controls. The second independently audits the same import closure. The native control reads one disposable Vepo graph, uses its full ID order and checks the scores of modeled extensions. A proof of ID allocation, native erasure handling or Rust behavior would require additional evidence. See [FORKBITS.md](FORKBITS.md) for the exact fixed cost with erasures when all visible ranks come first.
