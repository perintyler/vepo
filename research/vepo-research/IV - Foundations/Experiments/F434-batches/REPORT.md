# A uniform law for the value of a feedback round

Saved ed18fa0a1505264445eac3783d4698d18a47120b63fdae2e2b832645bc480744, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 197e46bdf4f3e64f6529139337462b6d612e57ca090a596696d29511f2743869. Use F433's local source, exact identification of j=1 through b with probabilities proportional to 2^−j. A batch of q arbitrary membership probes selects among at most 2^q children. Let R≥1 be the maximum number of batches. Define functions on nonnegative integers, writing powers of functions for iteration.

    g_0(s) = s+1
    g_h(s) = g_(h−1)^(2^(s+1)−1)(s+1)
    K = min { k ≥ 1 with g_(R−1)^k(0) ≥ b }.

The optimal expected query cost C satisfies log2 K−O(1) ≤ C ≤ ceil(log2 K)+8, with absolute constants independent of R. A fixed number of rounds never gives bounded expectation as b tends to infinity. Each extra round changes the inverse growth function. This is a local decoding law under a geometric prior. It does not constrain a global decoder using other sites' messages.

## Constructive bound

Use a root of width ceil(log2 K) bits pointing to K consecutive subtrees of height R−1. At height zero emit one position. Otherwise, with s positions already emitted, spend s+1 bits at this node. Its first child emits a single position and the remaining 2^(s+1)−1 children run the rule at height one smaller. Stop at b, pruning unused children. This realizes g_h and the remaining height bound. Every nonroot internal node has a distinct starting count s since its first child is a leaf. Its probability is at most 2·2^−s. Thus all later batches together cost at most the sum of 2(s+1)2^−s over s≥0, equal to 8.

## Converse for arbitrary interleaving

For b≥2 take a deterministic tree of expected cost C≥1 and root width q≤C. Trim empty subtrees and pad short branches with zero-width unary nodes. As in F433, partner identities within a position may be assigned to the cheapest compatible terminal path, so one leaf per position suffices. After processing the root, visit the b leaves in probability order, expanding every previously unopened ancestor upon first encounter. Immediately before position s+1 any newly opened node has probability ≥2^−(s+1), so its width is ≤C·2^(s+1). The order of visits is an accounting device, independent of the actual query schedule.

Set a=ceil(log2 C)+1. Start a counter at a, incremented once per emitted leaf. The number of children of an expanded pending node at counter x is ≤B(x)=2^(2^x). For arbitrary monotone positive integer B define f_0(x)=x+1 and f_h(x)=f_(h−1)^B(x)(x), meaning B(x) iterations at x. Apply f_h for pending nodes in ascending order of remaining height to obtain a potential. Removing a leaf and incrementing x preserves it. Replacing a height h by ≤B(x) children of height h−1 cannot increase it. Place the new children after all original lower-height nodes, where the counter in this composition is y≥x and the original f_h permits B(y) iterations. All maps are increasing. Greedy processing of the least height with full branching realizes the bound. Sol batches434 gave an independent exchange argument.

Thus b+a≤f_(R−1)^(2^q)(a). Uniformly in height, f_h(x)≤g_h^2(x). This holds at zero height. For h≥1 the induction hypothesis bounds f_h by 2 B(x) applications of g_(h−1). Putting z=g_h(x)≥x+2^(x+1), already the second g_h call applies g_(h−1) at least 2^(z+1)−1≥2 B(x) times starting above x. Since g_h increases the counter by at least one, K≤a+2·2^q=O(2^C). This completes the converse. The iteration resembles [controlled length functions in termination analysis](https://lsv.ens-paris-saclay.fr/Publis/PAPERS/PDF/schmitz-rp14.pdf). Here probability bounds the available branching and the clock advances only on emitted leaves.

## Evidence

Python3.13.12 -B bounded.py reproduces second.txt. Original forest search stopped at its 750000 guard and was kept without replay. Smaller run plus replay 67446, total 817446. Compared greedy to every scheduling choice on 81 initial states at heights up to two, B(s)=min(3,s+1). Exact small decision costs from unrestricted subset partitions through b=8, R=4 are below the construction. At b=8,R=3 the optimum is about 2.114 versus 3.161 constructed. Added rounds may worsen this particular construction, though the optimum cannot increase. Inference unknown. Next ask which properties survive when the label choice is shared or reports can be pooled centrally.
