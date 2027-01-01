# Which history patterns are interchangeable?

Consider mixed words, those with at least two distinct symbols. A **profile** records each symbol's fraction of positions, allowing a one-to-one renaming of the symbols. For example [1,1,9] and [3,4,4,4,3,4] have the same profile. Both give fractions 1/3 and 2/3.

Two singleton policies imply each other exactly when their profiles agree. This concerns [contextual agreement on all bounded unit histories](HISTORYCOVER.md). Individual queries can still differ in their labels, order and first-occurrence behavior.

## One-way implication at equal width

If two words have equally many distinct labels, the source implies the target exactly when they share a profile or the target has equal counts. Strict implication runs from unequal counts to equal counts.

A raw matching map must hit all target symbols. With equal width that forces an injection on the source symbols. A filtered match must retain all first occurrences. That produces equal counts. With fewer target labels, mappings can merge symbols and produce new unequal counts.

## Minimal lists

Given a [basis](HISTORYBASIS.md) of any policy P, every other basis pairs with it by profile. The matching partner is unique. The assignment of names within a profile can have several choices.

A word v occurs in some basis exactly when it is mixed, P implies v, and every pattern implied by P that implies v is in turn implied by v. In the library this maximality condition is called `Peak`. A basis need not consist of words literally selected by P. The result assumes a finite basis exists. The [finite test criterion](HISTORYFINITE.md) explains when that happens.

```lean
import IsoLaw
open Envelope.HistoryIso
#check strict
#check congruent
#check occurs
#check bijective
```

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryIso.law
python3.13 -B research/lean/historyisom_controls.py
```

The controls compare finite matches with normalized count profiles and test alternative lists. The Vepo fixture provides ranks and edges for modeled comparisons. These statements do not license reordering native queries.
