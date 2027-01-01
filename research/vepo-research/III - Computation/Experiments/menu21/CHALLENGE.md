# Independent challenge: balanced menu coverage

**Result.** There is a deterministic algorithm using `O(N^(5/3) polylog N)` bit operations with an ordinary random-access representation. It returns the empty-family status, coverage, or a complete counterexample. This is a paper derivation. Novelty and empirical costs are unknown. No implementation, benchmark, or experiment was run.

## Reachability with timestamps

Let site `i` have minimum word length `a_i`, and let `p_i = sum_{k<i} a_k`. Replace each length `|w|` at site `i` by the increment `d(w)=|w|-a_i`. Define `R=L-sum_i a_i`. Reject an empty family immediately when `R<0` or `R` exceeds the sum of the maximum increments. Otherwise retain sums in `[0,R]`. Each site has a zero increment, so adding sites can only increase the set of reachable normalized sums. Reachable sums can have arbitrary holes.

For each normalized sum `x`, record the first prefix length `P[x]` at which it becomes reachable. Compute `S[x]` the same way in reverse, measured in number of sites from the end. Initialize timestamp zero at sum zero and infinity elsewhere. Process a site with the following frozen-input update. Deduplicate positive increments within the site for the reachability computation and retain a representative word for every increment, including zero.

Choose a cutoff `D`. For each small increment `d in [1,D]`, maintain a list of the sources `x` such that `x` is reached and `x+d <= R` is unreached. Use indexed doubly linked lists for constant-time edge updates. For every small increment of this site, scan its list and enqueue its destination if that destination has not been enqueued. For every large increment of this site, scan the reached bitmap for candidate sources and enqueue in the same manner. Record a source and the representative word with each first enqueue. Commit the queue after processing the entire site. When a sum `y` becomes reached, remove any incoming edge from `y-d` and insert the outgoing edge to `y+d` if its destination remains unreached. The list invariant holds after each commit insertion, including when both endpoints are in the queue.

Every small-list entry scanned at a site lands on a destination newly reached at that site. For each destination, at most one source can land there for each scanned increment. Therefore small-list scans and maintenance cost `O(D(R+1))` per direction. The number of large increments across all menus is at most `N/D`, since each corresponding representative word has length greater than `D`. Their scans cost `O((R+1)N/D)`. Initialization, input processing, and deduplication fit within these bounds with `O(N)` additional work, for example using timestamp arrays for deduplication. The timestamp arrays distinguish the empty family by testing reachability of `R` after the final site.

## Testing mismatches at feasible offsets

A particular word of increment `d<=R` at site `i` can start at absolute offset `p_i+x` exactly when
```
0 <= x <= R-d,   P[x] <= i-1,   S[R-d-x] <= m-i
```
where `m` is the number of sites. The two conditions independently supply the left and right choices. For each fixed `d` and `x`, the feasible sites are exactly the integer interval `[P[x]+1, m-S[R-d-x]]` intersected with `[1,m]`. An infinite timestamp or reversed endpoints yield an empty interval. Bucket interval endpoints by site. This takes `O(m+R+1)` time and space for each increment processed.

For `0<=d<=D`, sweep those events in site order, maintaining the active set of feasible `x`. Apply all events at a site before its queries. Test each byte `c` at local offset `j` in every explicit word of increment `d` with the query
```
sum over active x of disallowed_c[p_i+j+x].
```
Here indexing is zero-based and each disallowed array gives the target mask's binary indicator for that letter. Out-of-range entries can be zero-padded since feasible starts force every byte of the word into the target. At the start of each block of at most `B` toggles, build all shift counts for a snapshot of the active set by convolving its reversed bitmap with each letter's disallowed array. The alphabet is fixed. Answer queries by correcting the snapshot count with the signed contributions of at most `B` subsequent toggles. Repeated toggles cancel algebraically. A site with many events can span multiple blocks. A positive count proves a feasible mismatch. One linear scan of the active bitmap recovers its offset.

For `d>D`, test each explicit word separately. Reverse its occurrence bitmap for each letter, convolve with that letter's disallowed array, and sum the letter correlations to obtain the mismatch count at every start. Scan `x` for a positive mismatch count at `p_i+x` satisfying the two timestamp conditions. There are at most `N/D` such words. Empty words issue zero queries, and repeated alternatives may be scanned separately. The small-increment computation processes every byte of every small-increment alternative, even if distinct words have the same length. A failure can occur at any byte, so no choice of a canonical first mismatch is needed.

All convolutions above have binary input sequences of length `O(N)`. Exact convolution in `O(N polylog N)` bit operations follows by packing the binary coefficients as digits in a power-of-two base greater than the maximum coefficient and using deterministic quasi-linear integer multiplication. Extract each digit without carry. The signed corrections are added separately and require only logarithmic-size integers.

## Witness and bound

At a positive query, recover the prefix sum `x` and suffix sum `R-d-x`. Follow the stored predecessor from each of these sums to zero using the prefix and suffix tables respectively. The predecessor timestamp is strictly earlier in the relevant traversal because all updates used a frozen bitmap. Every positive-increment site in those chains is within the required prefix or suffix. Choose a zero-increment representative at intervening sites and use the offending word at site `i`. The two sums and that word give length `L`, and the recovered mismatch survives the choices at all other sites. This reconstruction costs `O(N)` and returns one alternative per site. If no query succeeds, all balanced choices are covered.

There are at most `O(D(R+1))` small-increment toggles and at most `N` byte queries. Counting each initial snapshot, total time is bounded, up to polylogarithmic factors, by
```
O((D+1)N + N^2/D + (D+1)N^2/B + NB).
```
The memory footprint is `O((D+1)N)` machine words, including the indexed lists. With `D=ceil(N^(1/3))` and `B=ceil(N^(2/3))` all time terms are `O(N^(5/3) polylog N)`. Integer indices, bitmap entries, counts, and timestamps fit in logarithmic-size words. Choices are independent and uncompressed throughout.

A low-benefit control is a long row of singleton menus where the concatenated lengths sum to `L`. A direct DP storing only the single reachable offset checks the corresponding masks in linear time. This algorithm can dispatch singleton rows to the same direct scan. The complexity bound gives no performance crossover for ordinary inputs.
