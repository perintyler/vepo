# A weighted sum misses ten of nineteen real source tradeoffs

For the three Git triples in tracefit164 maximize exact target spelling-trace hits and minimize inserted plus deleted LF records against target, using whole-file mixtures satisfying the same lexical rule. All nineteen Pareto points below have verified source witnesses. Only nine are attainable by any positive weighted sum, including ties. Stars mark supported points.

    021   471/13209*   473/13343    482/13434*   484/13568*   485/13748   486/14061   738/34628*
    604   398/20605*   399/20775    403/20943    404/21113    405/21512   406/22463   621/25870*
    513   390/11225*   394/12317    411/12489*   412/13626    511/19693*

On 021 accepting 852 more edits than the line optimum buys 15 additional exact traces. A weighted sum cannot pick that compromise. Any further hit requires at least 34628 edits total. Maximizing trace count alone had witnesses costing 319,14,80 more edits than necessary on these triples. Absence counts as a lookup. No inference about executable quality, usefulness of particular names, or statistical generality from overlapping histories.

Add one nonnegative saving reward per group, requiring the cheaper arm, relative to taking each group's dearer arm. Compute independent-subset sums of the two-dimensional rewards on tracefit164's conflict graph. Any mask realizes an independent set with its exact vector. Every independent set is realized at weakly greater score by the union of required-on closures. Thus frontier equality holds. Branch by inclusion and deletion of a high-degree vertex, split connected components, cache remaining vertex masks, convolve frontiers and discard dominated vectors. As in [multiobjective network models](https://arxiv.org/pdf/1802.08637), improvements survive adding the same continuation. Arbitrary tie witnesses compose across components. Sol trade165 warned that this does not preserve counts.

For a strong supported comparator use [maximum closure](https://publications.polymtl.ca/6083/1/EP-R-75-60_Picard.pdf). All-on rewards give a positive dummy requiring each member. All-off rewards give a negative dummy activated by any member. Enumerate subsets of mixed requirements to enforce while ignoring other mixed rewards. The subproblem claiming all actually won mixed rewards of a true optimum includes that optimum. Rescoring the solution can only improve its value with ignored rewards, proving exactness after maximizing across subsets. Recursively price the chord between two supported winners using integer scaling to favor hits on ties. An independent intersection of allowed slopes at every Pareto point agrees with the flow hull.

|Triple|Reward vertices / edges|Cached masks|Retained labels|Convolution pairs|Flow calls / arc visits|
|---|---:|---:|---:|---:|---:|
|021|85 / 63|174|209|114|7 / 40030|
|604|48 / 32|101|131|71|3 / 4288|
|513|48 / 84|106|128|64|20 / 30518|

These counters measure different operations and exclude discovery. Both conflict search and mixed-reward enumeration can grow exponentially. Verified 18360 tiny masks and recompiled all three triples, checking witnesses by separate lexical rescan, actual-call-graph disagreement propagation and direct line alignment. Verification alone charged 33119984,33485709,25366401 nominal row blocks. Source masks in first.log. Private 05a96788803cfc321f71cb1e9a7abbc9392f0c365551afa84f50838f9fa0777a, CPython 3.13.12 from Slot bash "$E/replay.sh" passing obligations11 and search14 caches. Stages exercised separately, syntax checked. Evidence d9aee272ec7576cdfbc60db355aefc51fb678a33c2b1d66f1b448cd26aaa46cd. Next isolate absent-target credit and determine if the large jumps reflect common dependencies, accidental spelling overlap or meaningful shared functionality.
