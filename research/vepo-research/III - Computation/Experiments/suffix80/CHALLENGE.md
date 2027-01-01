2026-12-19T14:54:20Z

# Independent review of the truncating carry invariant

Inference cost unknown. Paper review only.

The no-overflow invariant holds lane by lane. For the proof, provisionally record the top pulse in an extra digit (d_L) initially equal to zero. Let (S_i=sum_{j=i}^{L}2^{j-i}d_j) at the end of an event. The signed-magnitude initialization gives (|S_i|<2^{L-i}) at every level, including (S_L=0).

Fix one event and assume the old bounds. Internal transfers preserve each suffix value. For (i>0), the only change to (S_i) is the pulse from level (i-1), whose magnitude is at most one. The new (S_0) equals the promised score because the extra digit accounts for any provisional top pulse. If a suffix (i>0) reaches its positive bound, it must have received a positive pulse. The lower digit was therefore normalized from 2 or 3, leaving a residue of 0 or 1. Then (S_{i-1}=2S_i+d_{i-1}) reaches its own positive bound. Applying the same argument downward contradicts the promise for (S_0). A suffix reaching its negative bound must have received a negative pulse from a normalization of −2 or −3, leaving 0 or −1. The same descent gives a negative-bound contradiction. Thus the extra digit remains zero and the actual kernel's top-pulse assertion holds.

The argument uses the schedule only to bound pulse size. For a level (i>0), its predecessor is scheduled at most once strictly between level (i)'s normalizations and once at the next normalization. Starting from a ternary residue, the resulting pre-normalization magnitude is at most three, and each pulse has magnitude at most one. The same bound at level zero follows from the ternary residue and the input bound of two. The wrapped clock preserves the relevant divisibility tests, including an event whose clock is zero.

An inconsistent state for a control has (L=2) and digits ((-1,2)) immediately before an even event. The total is 3, but the top suffix already equals 2. A zero change leaves the bottom residue at −1 and sends a positive top pulse. This illustrates why the inductive suffix hypothesis matters.

The explicit digit, suffix, and binary comparison formulas match their recorded Boolean operation counts. The counters omit control operations. In particular, the Binary loop evaluates a separate `p|n` for every probe, including skips and termination, and the Pulse loop has a short-circuited `p|n` test plus the final assertion. Clock and scheduling operations are excluded as well. A per-level visit bound follows because level (i>0) can be visited only at a multiple of (2^{i-1}). Summing over the finite width gives fewer than (3n) visits for (n>0).

The biased Binary comparator needs the experiment's stricter upper endpoint. At the permitted score (2^L-1), adding bias one sets the sign bit of the (L+1)-bit representation, yielding the wrong verdict. The data assertions exclude that endpoint. An endpoint test of Pulse against the direct expected mask or the unbiased comparator would exercise the full claim.
