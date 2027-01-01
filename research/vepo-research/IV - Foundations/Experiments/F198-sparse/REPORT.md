# Scattered summaries can cut update fanout by an arbitrarily large factor

Maintain exact sums of ordered positions. Each prefix is a disjoint union of at most q record supports. No position belongs to more than u records. A schedule must update all entries once in h rounds with concurrent updates touching disjoint records. Thus every record contains at most one position of each of h colors. Fix q≥2, 1≤s≤h, and n=(q−1)h+s. Allow arbitrary subsets. Then the minimum possible u satisfies

    ceil(s/q) ≤ u ≤ ceil(s/q) + 1 + k + ceil((q−1)h/k)

where k=min{h,floor(√((q−1)h))+1}. At saturation n=qh and fixed q the true leading cost is h/q. Contiguous records need exactly h there by F197, a factor tending to q. As q can be any fixed integer, the improvement factor is unbounded across parameter choices. There is a cost in locality, support storage and construction that this fanout measure does not count.

## A finite counterexample overturns the initial prediction

At q=2,u=5,h=6, intervals allow at most 11 entries. Use these records to support the first nine positions.

    {1}, {2}, {1,2,3}, {4}, {4,5}, {1,…,6}, {7}, {7,8}, {7,8,9}

Use the obvious complete block and remainder for each prefix. Put A={1,2,4,5,6} and B={3,7,8,9,10}. Add four records

    A, B, A∪{11}, B∪{12}.

Each consecutive pair in this list serves a successive new prefix. Old entries gain two incidences each, giving maximum five. Colors in order are 1,2,3,4,5,6,4,5,6,1,3,2. Every record has distinct colors, so six rounds suffice at n=12. This also refutes the interval bound for a size cap alone. Sol sparse_index independently recognized the forest of two-record queries. The added four-record component is a path.

## Why the factor is sharp

In each prefix, at most q positions of any color can occur. By position (q−1)h+1 at least one color already has q positions. Every prefix from there on must use exactly q records, all containing one of those positions. Each new prefix requires a fresh record containing its final position, which cannot have appeared before. Therefore the q positions together have at least s incidences and qu≥s. This proof requires an actual schedule. It does not apply to an isolated record size restriction.

For construction number positions from zero. Give position i color i modulo h. First handle m=(q−1)h positions by checkpoints every k entries. At a checkpoint store the completed prefix in its consecutive groups of length h with the last group possibly truncated. Until the next checkpoint, store a separate cumulative sum from the current checkpoint to each new endpoint. A query uses at most q−1 checkpoint records and one more. Every record has distinct colors since k≤h. An update touches at most k short cumulative records and at most ceil(m/k) checkpoint records.

For the final s prefixes maintain q disjoint groups of positions. Among the first m there are q−1 entries of each color c, numbered from zero. Distribute them one per group except group c modulo q. Now append position m+j to group j modulo q and store a fresh version of just that group. Store initial groups when first needed. Each group always contains distinct colors because color j is precisely the one arriving at step j. At any new prefix query one version of each nonempty group. Old versions are kept for earlier prefix queries. Each position belongs to at most one initial version and ceil(s/q) new versions. This proves the bound.

The [unrestricted local rectangle theorem](https://page.math.tu-berlin.de/~felsner/Paper/loc-bip.pdf) controls row and column incidence in triangular workloads. Here the extra constraint is simultaneous colorability of all supports. The construction uses nonlocal support substitutions to balance which old entries appear in freshly introduced records.

## Replay and failures

Run python3.13 -B fixed.py for the 12-position example, after the erroneous first check.py used a nested two-position sum in place of the singleton at position two and violated u. The failure is retained. Run layers.py for the verification sweep, which stops at its guard after ten cases, then small.py for six smaller controls. They check each partition, color set and update bound. At n=500,q=2,h=250 maximum degree was 157 versus interval minimum 250. At n=120,q=4,h=30 it was 27 versus 30. At n=112,q=8,h=14 it was 22, worse than the interval optimum. The leading comparison is asymptotic. Fewer than 500000 membership units in the first sweep, 42323 in the second, and 16 candidate color splits plus two failed first-case attempts. Inference unknown.

Saved e1986d23aeefcb33ed99e73e818b2d1733aaf2dc9d2a18aa191a9a48ac7e9826, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 5631cdf62a39c46a9d33f06972bd2bb01a3112097df37c636fead002b209137b.

Next implement the two layouts against saved syntax changes and test the real tradeoff with support volume. Can a design reach the update bound with fewer total incidences?
