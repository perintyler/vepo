# When can every parallel probe discover a new trace?

After verified R15 (92f12633cfeb48634958f35b924adb4c40a09f1d326c78e79c9dc5c48bec5edf) take Computation's unknown disjoint partition of n input bits into subcubes. A point query returns its exact cell, as an unordered set of fixed literals, and an arbitrary independent stable label. Require all cells with labels. Here k is known and r≥1 feedback waves are allowed. Optimize deterministic worst total calls. Planning work is separate.

* For 1≤k≤n+1 the exact threshold for never repeating a cell is r≥ceil(k/2), even on hidden chains.
* For chains the exact cost at **every** r is a shortest path using covering array numbers. The protocol does not need the order of the literals in a reply.
* The chain is not always hardest. At n=4, k=5, r=2 the optimum is six for chains, seven for arbitrary partitions. Even binary decision trees attain the obstruction.

Write A(t,N) for the minimum rows of a binary covering array of strength t on N columns, with A(0,N)=1. Every t-column projection contains every t-bit pattern. See [the NIST survey](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=51256#page=7). Fixing any j≤t columns and restricting to one pattern leaves strength t−j on the others. Hence A(t,N)≥2^j A(t−j,N−j). We assume access to optimal arrays, without claiming efficient construction.

## Hidden chains

Test a hidden ordered list of k−1 distinct coordinates against chosen bits. The first mismatch ends the trace. Matching all also ends one trace. The exact answer is

    min sum_i A(b_i−1, n−sum_{j<i} b_j),

over positive integer parts summing to k, with at most r parts. For one wave the same value holds over arbitrary partitions. Indeed any codimension d cell requires at least d other cells, as flipping each of its d literals from a fixed point gives d neighbors no two of which can share a cell. The covering array of strength k−1 thus suffices.

Lower bound. In a fresh chain problem with K cells in N dimensions, ignore probes outside its cube. Skip empty batches. If a batch covers strength K−1 it pays the final summand. Otherwise let t be its maximum strength. Choose a missing assignment to t+1 coordinates and make it the target prefix. All queries terminate within those t+1 tests. All these mismatches are seen. Earlier ones specify at most t literals each. Any row matching the first t must give the last mismatch. Leave an entirely fresh problem on K−t−1 cells in N−t−1 dimensions. This charges the summand for b=t+1 and recurses even if batch sizes adapt.

Upper bound. Spend each summand to discharge its prescribed quota b. A fresh chain batch of strength b−1 sees the first b−1 mismatches and at least one cell in the matching residual cube. If b=K all cells are covered. Otherwise the first b−1 cells are recognizable by codimension. They determine the matching prefix by complementing each successive new literal. Keep just one observed cell in the residual for planning, ignoring any surplus replies. A strength b−1 array need not hit the b-th mismatch itself.

Here are details of how that one observation saves a dimension even without ordered paths. In a nontrivial residual chain let the observed cell fix a set F of p coordinates. Exactly one, unknown, is the final test of that cell. For a deepest cell either sibling convention works. Flip each coordinate separately within F. The p−1 flips at earlier tests each reach a different previously unpaid cell, recognized by a smaller codimension. The remaining flip enters a fresh suffix chain on the N₀ coordinates outside F, with s≥1 cells. Its reply fixes at least all of F. These p alternatives give p−1 ordinary jobs and one unknown entrance. A residual of size one already observed needs nothing.

Maintain a list of u untried candidates including the entrance, with p−u earlier flips already paid. There are u−1+s outstanding jobs in effective dimension u−1+N₀. In addition there may be separately identified single-probe jobs. While there is an active chain count one dimension for each of those. Each discharged job reduces the accounting dimension by one. In particular observing one cell of a fresh residual reduces its effective dimension by one.

1. Spend the quota first on any separate jobs. This fits by A(t,N)≥2^j A(t−j,N−j) and 2^j≥j+1 when some quota remains, or A(b−1,N)≥b when it does not.
2. If b<u, try b different flips with arbitrary completions. Either the entrance is still among the remainder, or the other u−b candidates now become separate jobs and we have one observed cell of the fresh suffix. Both updates spend b jobs and b dimensions.
3. If b≥u, for each candidate use a fresh-chain batch for quota b−u+1 on its possible suffix. The correct candidate supplies that progress and all u−1 other flips are paid. The rows fit since

       u A(b−u,N₀) ≤ A(b−1,N₀+u−1).

This follows by conditioning on u−1 columns and 2^(u−1)≥u. At terminal payment accounting dimension need not stay nonnegative. Empty suffix work may leave unused dimension, which only helps as A is nondecreasing in its column count. Thus the whole shortest path is achievable.

If only separate jobs remain, simply do b of them. This includes the boundary case of a one-cell suffix in dimension zero whose entrance was just discovered. There may be one more job than dimensions, still enough for strength b−1. The invariant with one dimension per separate job is needed only while a nontrivial unknown suffix remains.

## General partitions

The lower bound A(b−1,N)≥2^(b−1)>b for b≥3 forces the threshold for chains. Conversely with at least two cells outstanding, consider their union R obtained by subtracting all known cells. If it is a cube, probe two antipodes. No proper subcube contains both. Otherwise some pair in R has a subcube hull leaving R. Indeed closure under mixing the coordinates of any two points implies a Cartesian product by iterating one coordinate at a time. Probe such a pair. Both probes are fresh and distinct in cell identity. For one remaining cell take any point. This proves the threshold. It uses knowledge of k to avoid two probes when the remaining cube might itself be one cell.

Four bits, five cells. The chain formula gives six by quotas 2,3. For a general partition, if the first batch has two distinct probes, permute and complement coordinates so replies can be 0*** and 111*. The remaining region is 100*,101*,110*. Either outer edge 101* or 110* may be split into singleton cells while combining the other two edges in a square. Four outer points are thus mandatory in the final wave. The completion into three separate edges also forces a center point. These completions are all realizable by decision trees, with no claim that their ordered histories agree.

A single probe can leave a fresh three-bit chain with four cells, requiring eight more calls. Three or four probes miss a two-bit assignment on four columns since four rows at strength two would have balanced columns and only three complement classes. The chain lower bound forces at least four further probes. Five or six miss a three-bit assignment and leave at least two further probes. Zero first probes require sixteen later. Conversely the four unit vectors and 1111 cover strength two. They see at least three cells. Otherwise any outside point gives one conflicting literal per seen cell, a missing pattern of size at most two. At most two remaining cells need one last wave by the pair rule. Sol trace_waves checked the residual construction and other batch cases, and supplied the five-row upper bound.

## Evidence

All subcube partitions with n≤4 and k=n+1, including 536 partitions and 192 chains at four bits. For each first batch size through six or all points if fewer, enumerate all batches modulo bit permutations and complements. Group partitions by observed replies. A final batch must hit every unseen cell in any compatible completion, so solve the finite hitting problem exactly. The optimal totals by first size 0,…,6 at four bits were 16,9,6,7,8,7,8 for chains and 16,11,7,8,8,7,8 in general. A second program replayed the pair rule on all four-bit partitions with one through six cells. Aggregate 103897 charges including reserve under 190000. These count representative cases, grouped replies and search states, excluding raw bit operations and symmetry scans.

Replay python3.13 -B verify.py and python3.13 -B multi.py in the evidence folder. Manifest 44009ad21aa2e2b0fc7452e65a4d355014457b869c5c194cc74022bf0df49dc3. Unchanged 7e91f4ee34c074d57f009e387b5376fa4c246ae62143e6036ca4047f4d6a1bd3, Git base d6036f206787580a4b0f6d8548b43e1579589ecf clean 2bb27f6 Python 3.13.12. No latency, native trace partition or model expense claim.

Next make the pair protocol work without enumerating the remaining set, and determine whether the general-to-chain gap is bounded.

