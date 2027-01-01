# Recover all uncertain positions from one pilot

Saved 8bbc93fab7eaa02cf0d179f8fcd7d0aca000b783acadca18c5f327320358ae69, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 0978d8101d78e0e68f8dd64e23f039dd189210cabebc1db93dd87d6eb6e8335a.

Use the pilot star as the putative vector history y, with zero at the pilot. On coherent XOR input the unknown global complement per coordinate has no effect. F623 needs the set J of positions whose deletion status varies over all feasible supports of size at most f. Compute J in O(n(f+1)^2) mask operations and O(n) words plus input, with f<n. The method uses [longest subsequence dynamic programming](https://arxiv.org/pdf/2003.12847) with a different first-survivor conditioning and per-position uncertainty query.

Try each first survivor a≤f. Disallow the final position if a=0 and the two original extremes agree in any coordinate. Retained positions starting at a have vectors y_i XOR y_a nested by inclusion in increasing order. This is necessary and sufficient by F614. Join possible neighbors by directed edges, ignoring gaps greater than f+1 as no feasible path can contain such a gap. Use dynamic programming for longest prefix from a ending at each position (P, zero if unreachable) and longest continuation from each position (Q), both counting that position.

A position can survive with this start exactly when P>0 and P+Q−1≥n−f. Union these possibilities across starts. Ignore infeasible starts. If any path is longer than n−f, no position is mandatory globally, since one can delete any one survivor of that path, even the first. Otherwise all qualifying paths have length n−f. For fixed a every possible survivor has rank P on every qualifying path that uses it, as a shorter prefix contradicts maximality. A position is therefore mandatory for this start exactly if it is the sole possible survivor at its rank. Intersect the mandatory sets over feasible starts. J is the union of possibilities minus this intersection. The minimum fault count is n minus the greatest path length, if feasible.

Do not pool ranks before intersection. With 0000 and f=1 the two extreme deletions are the only possibilities. Both middle positions are mandatory yet they shift ranks. Sol independently marked deletable intervals by feasible edges instead of testing rank multiplicity.

## Safety boundary

Take n=6, f=1, with clean history 000011 and flip only comparison (0,1). The pilot at zero reads 010011, which as a coherent history forces deletion of position 1. Thus J appears empty. Add stars 2 and 3. On the actual observations the original transition works both with support {0} and with {1}. Flipping the missing (1,4) keeps the latter while excluding the former. The pilot forecast alone cannot certify.

Python3.13.12 -B -P offline.py. 226208 inclusive units. All one-bit histories modulo complement at n=6,7 through f=2 and two-bit histories at n=5 through f=1 matched direct deletion enumeration. Inference unknown. Next implement an immutable-ID pilot with explicit prediction and independent verification.
