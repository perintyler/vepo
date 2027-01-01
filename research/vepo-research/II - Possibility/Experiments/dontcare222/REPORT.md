# Storage lower bounds and compatible decisions

Same private bc7436e771d256d67015a51da45b879bfe2c590201d5925041f8279b4ca0e2fd, nine pinned triples of toll213 and the exact fixed supports and orders from losing221. Each internal decision node probes one rejection mask and has two outgoing edges. A terminal chooses a base. This excludes the work to supply the actual overlay. Use the projected strict losses as specification. A base is allowed wherever its loss is false.

|Case|Separate diagrams before default|First allowed|Early exits|Sibling reuse|Certified lower|Worst tests after reuse|Mean singleton tests|
|---|---:|---:|---:|---:|---:|---:|---:|
|604|23614|23614|23368|15900|4077|31|7.730|
|513|9760|3358|3331|2398|937|22|10.854|
|144|5|3|3|3|3|2|2|
|168|3|3|3|3|3|3|1.779|
|192|9|6|6|6|6|3|3|
|240|1|1|1|1|1|1|1|

Other three use zero. Both predictions held. At 604 first allowed averaged 22.697 tests on all singleton requests. On 128 seeded size-ten batches the new rule used seven each, against 21.781 mean. These are savings in masked intersections on these workloads. Price and answer construction, table traversal, storage and preparation are separate. At 604 sibling compatibility and verification cost 145929 memo insertions plus 23866 build keys. No elapsed claim.

## Upper proof

Recurse on the earliest surviving test of the tuple of loss diagrams. Merge identical nodes, suppress equal children. The first version returns a constant when every earlier candidate always loses and the next never loses. The second permits returning any candidate whenever its loss relation vanishes. The third tries either child in place of the parent if the entire decision on that child also serves the opposite branch. Test by synchronous traversal of child rule and opposite requirements. A terminal j is safe exactly when the j-th remaining loss relation is empty. A fresh traversal verified every final rule over all projected outcomes. This specializes [BDD minimization using don't cares](https://cecs.uci.edu/~papers/compendium94-03/papers/1997/dac97/pdffiles/11_3.pdf) to set-valued decisions.

## Lower proof

For each level enumerate distinct residual loss tuples after preceding bits. Omit residuals already admitting constant answers. A prefix must stop at this exact next variable if two suffixes differing only there admit disjoint answer sets. Among such prefixes pack a family with pairwise disjoint allowed sets on at least one common suffix per pair. No two packed prefixes can share a node. Since all force a test at that level the counts may be summed, avoiding the double counting across skips identified by Sol. It suffices to exhibit incompatibilities. Use 4096-bit parallel masks for partly random suffixes with some formed from actual root signatures. Intersect the union of loss masks for each candidate across both residuals. A surviving bit proves no common label. Missing witnesses only weaken the bound. At 604 this charged 4937040 candidate comparison slots. Lower bounds apply only to these probes, supports and order. Four small nontrivial cases attain their lower bounds.

96 tiny cases produced 10362 successful direct decisions and no bound violation. From Slot set E here and use bash "$E/replay.sh". Passed including evidence 927abeb76653e96ad665b4009cbaf4cb41e4015ab2c4bbbfba98ce697148f0b0. Next test whether arithmetic comparisons can replace thousands of ordered nodes using the same reduced feature set.
