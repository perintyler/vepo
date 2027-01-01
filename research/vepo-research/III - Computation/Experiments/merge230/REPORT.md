# Optimal replacement framing can destroy scanner savings

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb, exact patch229 receiver and its restrictions. [VCDIFF](https://www.rfc-editor.org/rfc/rfc3284.html) supports a much broader delta language. This exercise optimizes only fixed-position equal-length overwrites in the local protocol. A full frame has a decimal length, space, mode digit, LF and the raw string. A patch has the same header, then a decimal count and LF followed by disjoint descending intervals with decimal start and end separated by a space, LF, and new bytes. Zero patches allowed. No insertion, deletion, repetition command or reuse from other positions.

## Linear optimum

Trim each interval to its first and last mismatch, dropping empty records. Shifting the left endpoint right by one saves a byte and can add at most one digit. Moving the right endpoint left never costs more. Merge adjacent intervals. Thus some optimum is a grouping of maximal unequal runs. For adjacent runs ending at b and starting at i, with d the decimal digit count, merging saves

    d(b)+d(i)+2−(i−b)

bytes in interval records. These savings add independently including for consecutive merges, because each removes its own internal endpoint fields. Take every nonnegative saving. The count never gets longer. Sol observed that every remaining merge costs at least one byte and can save at most one count digit, so sorting is unnecessary. Compare with one full frame. For fixed order the next source is independent of how this frame was encoded, so summing these pointwise minima is exact for uncompressed byte length. This linear-time pass includes equality checks on the producer, and assumes word-sized coordinates and constant-time digit counts or pretabulation. It does not optimize persistent compression or the reader's state.

## Native replay

Python 3.13.12. Run finite.py all then test.py patch229-1/probe alongside leaf215 and split206. 1099651 arbitrary-interval dynamic programming transitions on every binary mismatch mask through length eleven and 36 larger samples. 6852 native parses and 1803873 generated visits over six policies with and without full cache shadow. All first issues and exposed preorder fields matched fresh inputs here. No universal guarantee of old-tree equivalence follows.

| chain | raw full | unequal runs | best raw | visits runs | visits best | online zlib full / runs / best |
|---|---:|---:|---:|---:|---:|---:|
| 90 declarations, 8-byte gaps |29984|26326|26295|614|12189|671 / 4174 / 623|
| 90 declarations, 7-byte gaps |27104|26236|23446|616|12097|615 / 4139 / 559|
| Vepo order |8320|2216|2216|1518|1518|827 / 876 / 876|
| random names |11264|12719|10567|9857|9857|8232 / 9884 / 8030|
| malformed |13860|18090|13860|36301|36305|12877 / 15351 / 12877|
| 992 retained letters |32704|1521|1521|1474|1474|1312 / 956 / 956|

Online zlib level nine flushes after each frame. The first two panels repeatedly change one identifier in each declaration. With eight-byte gaps and three-digit offsets the record savings are exactly zero. Joining every gap saves just one count digit per revision. This changes 2790 narrow edits into 31 broad edits covering 24862 bytes, and multiplies scanner visits by almost twenty. Conversely, narrower edits may increase work in native tree adjustment. Native scanner visits alone cannot determine total cost. The malformed control resets on every frame. Reset means a new tree and cleared span index. The independent short call cache can remain warm.

Next separate transport grouping from the actual edit intervals and measure tree update work directly, including failed optimizations.
Evidence manifest SHA-256 028912e727f1e81bf3a2a8d1f62cc71d22008c931c6c5b4614eab24d34db5efc.
