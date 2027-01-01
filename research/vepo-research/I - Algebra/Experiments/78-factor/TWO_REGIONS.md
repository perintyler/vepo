# Optimize two independently chosen regions

Call `optimize_two(left, right, header=1, extra=0, token_cost=None)`, passing extra and token_cost by keyword. Each region is (name, zero_word, one_word), with distinct hashable names. For each assignment the desired word is the selected left word followed by the selected right word. The output uses linked.py stages and preserves all four words exactly. Fixed text around or between the two regions can be included in both arms of an adjacent input region.

The optimizer minimizes positive stored token charges plus a positive header per menu, plus a nonnegative extra charge per test. Costs are integers. It permits arbitrary repeated reads of both names. A grouped optimum always exists, with all left tests preceding all right tests. The algorithm searches the possible group boundaries with two sparse indexes, then reconstructs the winning sides. Repeated tokens can create many matching pairs. max_matches sets the limit per index. OverflowError is inconclusive.

A grouped plan can use more than one test of each name. The optimization assumes repeated tests of the same name always select the same branch. It preserves final words, excluding effects during evaluation and access order. For two independent choices separated by long unchanged spans, compare costs including any real binding and caching overhead before deploying.
