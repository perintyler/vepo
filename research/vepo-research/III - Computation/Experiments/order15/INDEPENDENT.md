# Independent width-four checker

Compile and replay from this directory. Observed counts are pending replay.

```sh
c++ -std=c++17 -O2 -Wall -Wextra -pedantic verify.cpp -o "${TMPDIR:-/tmp}/order15-verify"
"${TMPDIR:-/tmp}/order15-verify"
```

Each boundary configuration is a multiset of five color columns, each a four-bit mask. The ten possible pairs of colors on each row generate all configurations with precisely two covers. Omission reduces any larger cover to this form while retaining safety. A matching permutes the next boundary's columns and demands equality with the old columns on each survivor. The union column at the transition must belong to the permitted family. An arbitrary global permutation of colors extends any representative of a reachable orbit, so the orbit transition can be applied repeatedly while preserving colors on surviving rows.

The words enumerate all merges in descending size order, with `o` for old only, `n` for new only and `s` for a survivor. Each side has four positions including padding. Every prefix yields a linear inequality in the old-boundary mixture coefficient. Integer cross multiplication tests whether the interval of coefficients is nonempty. Start with all mixture certificates and branch on the two members of any remaining uncovered complementary pair. Insert every subset dominated in every prefix after each choice. Every legal family contains at least one leaf, and every leaf is legal. A transition with four survivors is the identity since every subset is then mixture safe.

The search starts with every configuration. Each printed rule is a word followed by decimal masks, with bit zero denoting the first position. The image operation on configuration families is monotone, so a reachable subfamily can replace a larger reachable family for purposes of finding an empty image. If the queue exhausts, the final inclusion-minimal families form an inductive certificate since each of their images contains one of them. If an empty image is reached, predecessor labels give a history of the abstract rules from the full initial family. A history in this abstraction may fail to admit common fixed numerical sizes and capacities. For example, arbitrary merge words can place padding above positive rows.

The deterministic single-process limits are 4,000 retained rules, 46 million rule and configuration pair trials, 1.5 million family images and 5,000 members of the active family antichain. A pair trial may test several of at most 120 alignments. The checker generates alignments once per configuration pair and merge word.
