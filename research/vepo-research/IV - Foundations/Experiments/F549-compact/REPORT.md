# Minimum storage and optimal worst-case acquisition coincide

Saved 230c7ffb86c5c84fce38bbcc8a453c503adb2b5a73036101223f1d99826e9853, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 38e591758998a0d24a381d2e6d026c579e888f6a60f01b8e8089a3d5ea5e61c6.

For chain lengths L_h with sum n, flag a changed A_i at or after a changed B_j on the same chain. Each of the 2n bits is stored exactly once in fixed pages of capacity b. There is a layout using ceil(2n/b) pages with optimal deterministic worst read count

    ceil((n + ∑ min(b,L_h))/b).

The lower bound is F548 via [topological Hall](https://arxiv.org/pdf/2511.04863) and multilinear degree. The construction below attains both objectives even with unequal lengths and indivisible remainders.

## Packing

For short chains L<b put every bit into an unconditional stream. On each long chain write L=qb+r with 0≤r<b. Reserve r slots in that same stream and r more in a conditional stream. Place the two streams consecutively starting on a fresh page. The offsets in the second stream are now known without deciding the contents. Each length-r segment touches at most two pages. Let s be the length in its first page and t=r−s, taking both zero when r=0.

Fill this segment with the s highest B sites then the t lowest A sites. Put their opposite partners (highest A and lowest B) in the chain's unconditional slots. The middle qb indices, after removing these two ends, fill 2q dedicated pages in order by side. This uses minimum storage with only one possible partially filled page.

## Inspection

Read all pages meeting the unconditional stream. Check short chains outright. If both purchased ends of a long chain have marks, flag immediately. On an A mark only, the highest one dominates. Inspect the B middle and the high B segment, at most q+1 additional pages since that segment fits one page. The B-only case reverses the sides. With neither end marked, both conditional segments are irrelevant and F548 solves the middle in q+1 pages. Ignore incidental observations except to avoid repeat acquisitions. The first reads cost ceil((∑short 2L+∑long r)/b). Adding ∑long(q+1) proves the formula.

## Why an offset matters

Sol's obstruction uses three chains of five at capacity three. Dedicating pages to the lowest three A and lowest three B per chain leaves four pages. Set A through position one and B strictly above it to one in each chain. Each zero is essential on this safe input. All six dedicated pages must be inspected. To save two pages the six high B bits must fill two pure pages, splitting one chain's pair. Move that chain's cut to five. All four high pages and five dedicated pages now contain essential zeros. Thus the naive layout needs nine. The construction shifts the second chain's middle to positions 2 through 4, attaining eight with the same ten stored pages.

Python3.13.12 -B offline.py reproduces first.txt. Presummed 803200 inclusive units. 866 shapes, all local extrema and separate counts summed conservatively. The script checks storage, partition, extremal decision logic and branch charges with known extrema. Next implement the actual callback schedule to validate that only acquired pages inform decisions. Inference unknown.
