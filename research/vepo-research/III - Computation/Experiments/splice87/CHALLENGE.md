# Independent challenge to splice87

2026-12-19T15:16:53Z. Paper review with zero experiment executions. Model inference cost unknown.

## Verdict

An exact decision with a bounded number of additional unchanged-byte reads is possible if the trusted splice supplies exact alignment and the decision can inspect both splice spans. A bound independent of the lengths of all raw regions, including the supplied spans, is false without further trusted information. Counting the descriptor separately must leave span inspection visible.

## Counterexample to a bound that includes the span interiors

Let the admitted parent be `qx ` followed by `N` spaces and then `!`. Replace everything before `!` by an equally long string. The positive child replaces `qx` by `qy` and leaves every space in place. At any one position of the `N` spaces, a negative child instead has a period in addition to the rename. Both children are ASCII, have a terminated selected run, and have the same splice coordinates and lengths. The positive child has the parent key. In the negative child, the period survives projection and changes the key.

For any fixed endpoint halo, one interior space beyond that halo suffices as a witness. More generally, on the positive child an exact raw-byte algorithm must inspect every one of the `N` independently alterable positions, unless it has further trusted information determining their contents. If it skips one, the negative child at that position agrees with all its observations. The unchanged suffix could be any length. The argument holds for lengths in the admitted size range and gives a lower bound of `N` inspected span bytes even with the parent and its key known.

## Why the unchanged-byte bound survives

For a valid string, encode each selected run as its initial followed by a fresh sentinel, leaving other bytes verbatim. The ordered names86 tuple is recovered by splitting at sentinels. The encoding is injective on those tuples. Assign the initial and sentinel to the raw position of the initial, and assign empty output to each selected tail byte. All other positions emit themselves. Determine candidate status from complete word runs, treating EOF as a boundary that triggers rejection for a selected run. Track this rejection separately, along with invalid input bytes and unsupported size.

The per-position emission has radius 63 in raw bytes with present boundary information. For a run of at most 63 bytes, both terminating boundaries are at distances at most 63 from any member, counting BOF and EOF as boundary positions. If the window does not contain a terminating boundary on one side, it already contains at least 64 run bytes on that side including the center, so no selection is possible. Thus the window decides the complete short run, its initial, the `func` exclusion and whether the run ends at EOF. Mark EOF rejection at the initial if desired. A selected run that newly ends at EOF can change admission even when its eligibility by spelling and length is unchanged. For example, deleting the final space from `qx ` must fail.

Let the strings be `P D S` and `P I S` with the same `P` and `S`. Anchor the comparison on raw positions. All positions of `P` except its last 63 and all positions of `S` except its first 63 have identical windows in the aligned strings. Their emissions therefore form common encoded prefix and suffix strings. Cancel those emissions and compare the two remaining encoded strings exactly. Obtaining windows for positions inside the comparison interval may require up to another 63 unchanged bytes on each side. The elementary proof thus gives a conservative bound of 126 unchanged raw bytes per side, truncated at the file boundaries. It permits arbitrary lengths of the replaced spans and long word runs crossing either splice boundary. The trusted alignment need only be an actual splice description.

The admitted parent certifies legality outside the affected windows. The child still needs an exact supported-size check, inspection for illegal bytes inside the insertion, and evaluation of any EOF rejection within affected windows. If all of those pass and the encodings are equal, the sentinel count agrees with the admitted parent, which guarantees a candidate. Any tighter bound requires a separate argument. This is a same-parent key decision and leaves acquisition of a trusted descriptor and materialization of a new full key as separate work.
