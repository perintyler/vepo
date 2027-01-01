# Which infinite policies admit finite tests?

Fix a target policy P, any set of words over natural labels. For every possible unknown policy Q, decide whether contextual agreement for Q guarantees agreement for P on **every bounded unit history pair**. The [DAG reduction](HISTORYDAG.md) identifies the same implication for finite DAGs. There is no common size limit across pairs.

## An exact criterion

Ignore words with fewer than two distinct symbols. The rest must all have representatives of uniformly bounded length with the same symbol proportions. Representatives are nonempty and can lie outside P. This condition is both necessary and sufficient.

* Repeating the pair 0,1 any number of times from two onward has representative [0,1]. One printed comparison works.
* Taking a single 1 followed by any positive number of zeros fails. For counts 1 and n the smallest possible length is n+1. Even with two symbols, no finite plan works.

The second example concerns tests of a policy across all graphs. A particular fixed graph pair can still have a finite decision procedure.

## Why it works

1. Run any correct adaptive tree on Q = P. A question returns one bit, saying whether every member satisfies the question's predicate. For each negative reply retain one failing word. The retained subpolicy has exactly the same replies on that path. It must imply P.
2. Each mixed target must therefore be [matched](HISTORYATOMIC.md) by one retained word. Filtering and relabeling cannot increase length. Thus a finite path bounds all representative lengths.
3. Conversely encode each short representative by the first position of each symbol. Decoding restores the representative. A bound B gives a finite table over B symbols of length at most B. Keep the patterns implied by P. Their joint requirement is equivalent to P.
4. Run the [finite plan](HISTORYBASIS.md) on this table. The sample argument then yields a finite generating list drawn from P itself. It can be reduced to a basis.

The minimum length of a certificate on P alone equals the minimum worst-case number of printed tests over every Q. A certificate is a list of queries for which matching P's replies forces the decision to be true. A plan can issue all its questions in advance. The proof allows classical selection to filter the table and to evaluate universal queries. It gives no runtime bound for those tasks.

## Replay

```lean
import FinitePair
open Envelope.HistoryFinite
#check law
#check missed
#check contrast
#eval encode [71,403,71,9,9]
#eval (table 3 3).length
```

The evaluations give [0,1,0,3,3] and 40. The fixture uses acquired ranks in generated examples. Its finite truncations illustrate the proof and do not certify Vepo behavior on infinite families.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryFinite.contrast
python3.13 -B research/lean/historyfinite_controls.py
```
