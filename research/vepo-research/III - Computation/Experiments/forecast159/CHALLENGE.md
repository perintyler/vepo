# Independent paper challenge

UTC 2026-12-19T19:10:18Z. Paper only. Inference cost unknown.

## Reduction

Fix the intact one-layer family, absent original, and the public count r of preempted rows. On a deterministic policy, keep only first probes of rows. Intervening repeats and direct visits have fixed responses given the statuses already exposed and the intact-directory assumption. In particular, they do not branch the transcript by the choice of remaining live rows. The sequence of distinct rows need not be fixed. From any transcript, each possible future bit string with the prescribed counts determines the row order along its own branch, and hence a live set. Conversely, each possible live set determines its transcript and bit string. This bijection holds even though choosing the next row or label may depend on the observed prefix.

A first probe that predicts a candidate live set containing the selected row designates a single future bit string beginning with 1. A matching first probe can save at most one position, and credit requires that its label was still unvisited. Repeats and ordinary direct visits cannot supply additional overlap with the mandatory first probes. Thus the binary game bounds the guaranteed savings from above. Exact equality requires that a first probe on any chosen row can target any of the labels for a candidate set containing that row. With that capability, fix the row order and realize each binary forecast with a fresh label of the guessed set. There are L labels for the set and along any prefix at most L first probes predicting that set with next bit 1 can have occurred, counting the present probe. Finish any outstanding witnesses after the row probes. The middle158 report by itself does not specify the targeting capability in enough detail to establish this converse. The lower bound needs only the upper bound on savings.

## Exact binary threshold

Let D(a,b) be the minimum total unmet hit obligations across all leaves of the subtree with a ones and b zeros remaining, when each leaf initially needs k hits and only guesses made within the subtree are counted. Each node contributes at most one hit, to a single leaf below its 1 child. Optimizing the two children independently is valid. An additional guess reduces total unmet obligations by one exactly when the 1 child has a leaf with positive remaining obligation. Consequently

    D(0,b) = k
    D(a,0) = max(k-a,0)
    D(a,b) = D(a,b-1) + max(D(a-1,b)-1,0)   for a,b >= 1.

The smallest a giving zero deficit is A_b. Inductively, each row of D has positive support exactly on 0 <= a < A_b. For a up to A_{b-1}, the recurrence unrolls to k-a plus the sum of D(i,b-1) for 1 <= i <= a. Beyond A_{b-1} the deficit decreases by one until zero. This gives

    A_0 = k
    A_b = k + sum_{i>=1} D(i,b-1).

There is a triangular tail D(a,b)=A_b-a for A_{b-1} <= a <= A_b. Moreover D(a,b) <= A_b-a for all 0 <= a <= A_b, since each step can reduce the deficit by at most one. These identities yield

    k + (A_b-A_{b-1})(A_b-A_{b-1}+1)/2 <= A_{b+1}
    A_{b+1} <= k + A_b(A_b-1)/2.

The lower bound uses b>=1 and A_{b-1}>=1, so every tail term is included in the sum. Initial thresholds by the recurrence are 2, 3, 5, 11, 47 for k=2 and 3, 6, 17 for k=3. For k=2, A_3=11 and A_2=5 give A_4>=23 directly from the tail. For k=3, start at A_2=17 and A_1=6. Once A_b>=16 and A_b>=2A_{b-1}, the lower bound implies A_{b+1}>=A_b^2/8>=2A_b. The upper bound implies A_{b+1}<=A_b^2 for these starts. Iterating the logarithmic inequalities gives A_b=2^{Theta(2^b)} for each of k=2 and k=3.

## Additive consequence

For all sufficiently large n choose a public r=log2 log2 n+O(1) with n-r < A_r for k=2. Every deterministic policy then has an input with at most one saved position. The one-layer obligations require n first row probes and n-r direct label witnesses, while middle158 gives certificate size n. The overhead on some intact input is at least n-r-1, hence n-log2 log2 n-O(1). This proof grants the policy the count r. The k=3 threshold has the same asymptotic order and therefore gives no improvement at the stated precision. No upper algorithm was audited.
