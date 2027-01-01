# Exact tests with a cap on exposed IDs

Fix a bound k on the number of old exposed labels shared by two histories. Hidden IDs, legal future appends and query lengths have no common size limit. A policy is any set of equality patterns. Agreement means agreement after every allowed continuation under every injective naming of each pattern.

## The criterion

For each pattern in the target policy P take both its raw word and the subsets of its first occurrences in order. Assign the symbols in such a word to at most k labels, allowing mergers. Ignore images with fewer than two distinct labels.

Agreement under Q implies agreement under P exactly when **every remaining image has a match in Q**. A match comes from a raw word or a filtered first-occurrence word in Q, mapped to the same label proportions. Different images can have different witnesses.

The result holds on bounded unit rows, on the finite DAG model, and even when testing only a single hidden edge deletion that preserves identity reachability among exposed IDs. Each missed image gives a [printed pair](HISTORYDAG.md) with exactly its distinct labels exposed. The least width among the missed images is the minimum interface size at which this implication can fail. This minimum concerns the exposed interface alone.

## Cases that change a decision

* With zero or one exposed ID, every implication holds. On unit rows the only nonempty constant old input picks its own ID at score zero when a comparison is enabled.
* With two IDs, assignments of four distinct input positions produce splits 1 to 3 and 2 to 2. A source with counts 1 and 3 covers both, the latter via first occurrences. The target's three-position reduction also requires 1 to 2. That requirement fails. Testing raw assignments alone is unsound.
* A source pattern of counts 2,1,1 covers every assignment of four distinct positions up to three exposed IDs. Four IDs expose the gap.
* Agreement on all patterns using at most k labels suffices for unrestricted agreement at this interface cap. For k at least two, deciding if an unknown policy supplies this guarantee still has no finite tree of [universal Boolean tests](HISTORYFINITE.md). This concerns all possible bounded pairs. The released two-ID algorithm evaluates a fixed pair.

```lean
import IfaceLaw
open Envelope.HistoryInterface
#check law
#check minimum
#check classification
#check threshold
```

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryInterface.law
python3.13 -B research/lean/historyinterface_controls.py
```

The controls check the specific profiles separately by enumeration. The fixture acquires five Vepo IDs and their parent edges, then uses ranks as coordinates for modeled comparisons. The formal result does not assume those generated DAGs are native histories.
