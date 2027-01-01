# Verification after the correction stops being terminal

Saved 4213655a78c704761a3a3e515ec03479850664165a062eb55b36bf2ae8b0e48d, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 07f4b66c7890588c44e0d3eef00d4df2f02e7a7c53e2271daba6bb48c23a8964. Extend the F446 history with the four three-file additions F455, F456, F462 and F474. The F445 replacement of two F444 files is now interior. Sixty-six immutable Vepo reads at full IDs check all 42 current paths, four parent and four successor states on the added triples. The last three reads at the latest successor overlap the current-path set. Combine with F446, F435 and F421 evidence. This is a within-program replay with already known revisions, not a prospective sample.

## Counts and prediction

Run the F474 layout at each current size and recover the complete change vector in every contiguous window. Changes to already changed files leave the bit at one. Simultaneous writes stay disjoint within every event. Extra reads after exact counts were

|Full additions|No correction|Synthetic final pair|Actual correction|Best of three relabelings at the actual event|
|---|---:|---:|---:|---:|
|10|343|384|384|384|
|11|431|477|520|520|
|12|460|504|551|551|
|13|579|630|679|675|
|14|692|748|804|790|

The last column permutes which two of the tenth event's three positions receive the corrected paths. Every placement and every choice of two sites of the source event also decoded exactly, 1185 scenarios across these five sizes. At fourteen the sums range from 745 to 968. The terminal-case optima have a narrower hypothesis than the general decoder. The table measures the cost of the selected layouts, without a claim of optimality for a different history.

## Why a single correction matters

Number full events 1 through n. Write D(a,b) for the files from events a+1 through b. If the pair P from event i is changed again just after k≥i, split cut k in two. Sol history475 derived the following formula independently. Write f for the layout cost and f(empty)=0. The split alone adds every f(D(a,k)) with a<k and every f(D(k,b)) with b>k once. In addition sum

    f(D(a,b) ∪ P) − f(D(a,b))

over i≤a≤k≤b≤n. These and only these crossing windows gain the two changed files. The rectangle includes the correction-only window. In the measured cases differences range from −3 to +4 because completing a group can reduce demand. Independent cost evaluation by mixed groups per clique agreed with all replays. A single delayed revisit can touch a quadratic number of verification windows.

Python3.13.12 -B -P offline.py with saved research/foundations on PYTHONPATH reproduces first.txt. 345538 charged operations including replay. Inference unknown. Next quantify the leading cost effect of sparse revisits and whether physically grouping nearby writes remains optimal.
