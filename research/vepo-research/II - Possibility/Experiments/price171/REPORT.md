# Byte price of knowing the arrival order

Given a fixed menu of initial donor masks, allow a chooser who knows the complete future order to select a mask once. Measure the largest extra raw bytes at any stopping rank relative to the independently cheapest coherent donors at that prefix. Then take the worst order. Minimize this quantity over all menus of each size. This assumes a chooser with foresight, as in advice170. With no advice a single mask must work throughout.

|Masks|604 batch / order / mistake bound|513 batch / order / mistake bound|
|---|---:|---:|
|1|136112 / 136112 / 202915|406168 / 406168 / 556933|
|2|44196 / 47550 / 91746|131499 / 131499 / 241598|
|3|24943 / 47550 / 91746|90833 / 131499 / 241598|
|4–5|19253 / 44196 / 44196|19266 / 90833 / 110099|
|6–7|0 / 44196 / 44196|0 / 90833 / 110099|
|8–15|0 / 19253 / 19253|0 / 19266 / 19266|
|16|0 / 0 / 0|0 / 0 / 0|

On 021 all three columns are 338938 at one and zero at two. The mistake upper bound adds every path's charge when its initially chosen donor fails first. Actual excess lasts only between first and second rejection at that path. On 513 a four-mask order menu therefore saves 19266 bytes relative to this pessimistic prediction. The batch column is an optimistic lower bound allowing a different mask for every stopping point.

For a positive subset-sum threshold, mark a policy failed whenever its current excess reaches threshold. Its past failure cannot be undone even though its excess can drop. For each pair of rejected-arm bitsets retain inclusion-maximal sets of policies that can fail along a common suffix starting at that pair, including the current state. Extend by any name adding bits, union the failures, and prune smaller sets. Sol order171 verified every state-changing generator is available on every history reaching the pair. Ignored repeated states add nothing and all unused names can be appended. This is a finite monotone-state specialization of [antichain verification](https://www.lsv.fr/~doyen/papers/antichains-universality-cav06.pdf). Bin each attainable maximal failed set with its threshold and one witness. One maximum transform over supersets yields worst loss for every menu. The menu can choose its least-bad policy after seeing the order precisely because all members must fail on that same order for the threshold to hold.

On 604 the exact order calculation used 810 threshold-state pairs, 1363 retained sets and 8974 extensions. The three transforms together took 1572864 updates. Exponential in the number of templates, itself exponential in incomparable paths. Verified direct worst-case witness losses for every nonempty menu by first-rejection intervals, and exact results over 5232 tiny permutations. At most 47 distinct witness orders after deduplication per real case. The first uninstrumented validation repeatedly expanded full permutations and was stopped for possible excess of its 40M name-probe allowance. Actual partial work unknown. See STOP.md. Successful checks use dedup171.py.

Private 05a96788803cfc321f71cb1e9a7abbc9392f0c365551afa84f50838f9fa0777a, same Git triples and optimistic transfer contract as fallback167. CPython 3.13.12 from Slot bash "$E/replay.sh" for price171. Stages exercised separately, wrapper syntax checked. Evidence 54f6487a72fa398656d9d61b3149cbcb0f17e2377bd8a1d2114d53110049b894. Next measure the missing information cost for realizing a source mixture without reading the target on the consumer.
