# Predicting the original view with named peers

The Director's [peer experiment](../../../Joint%20Experiments/20261219-r18-peer-view-buffer/REPORT.md) at ad13f0d8d983c40d80612f1b708c9aa2a88bd46ad3ce31e1c9425ec911fc1ad0 and 9bf4d7d5dc075fbcf8b8cf8dcdc071f998451f41cf8e2b4575a50f5f4e5e2310 rules out predicting the original's future from its own projected lookup history, pinned content, and availability inputs alone under common initialization. All three peer lanes have that same projection. Even a live peer count misses repository sharing. This conclusion concerns the native checked-view fixture only. The stronger results below are for an explicit hypothesis.

## Conditional state count

Start with D free large allocations. Opening a named inactive peer on the shared pool keeps one if possible until that peer closes. Other repositories act independently. Until admission F returns 0 and consumes one free unit if possible. S returns 2 and admits exactly at zero, leaving free count alone otherwise. Once admitted F and S always give 1. Only the original's read outcomes are predicted. The active set A of p peer identities is public and the name universe has size m. Names can reopen. Each transition to another active set is supplied.

For this fixed A the exact number of predictive classes is

    1 + sum_{r=0}^{min(p,D)} binom(p,r) (1 + b_r)
    b_p = D−p when p≤D
    b_r = min(D−r,m−p) for r<p.

One class is admitted. Otherwise store the set H of r holders and q free, 0≤q≤b_r. The trivial bound comes from conservation. If some final active peer is empty, take the latest final opening of such a peer. At that instant every final empty peer is already empty and active. All surviving units are held, hence at most m−(p−r) survive. This gives the second bound. Conversely open the r holders. If r=p, consume D−r−q by failures. Otherwise open q temporary names outside A, consume D−r−q by failures, open all the empty peers and drop the temporaries. Admission is also reachable. In particular an unlimited supply of past names changes the formula even for fixed A.

F distinguishes admission. Two different q values separate using min(q,q') failures followed by SF. At equal q with different H, first close a peer in the symmetric difference then use q failures and SF. This is a residual behavior argument as in [Bojańczyk, Klin and Lasota on automata with names](https://lmcs.episciences.org/1157/pdf), specialized to legal openings and releases with public names. Sol lifetime240 independently derived the m=p boundary, including why positive free counts then force every active peer to be a holder.

At m=p and fixed D>0 the answer grows as p^D/D! with p. Even given r=D and q=0, exact deterministic prediction needs ceil(log2 binom(p,D)) hidden bits in a fixed-width interface. A central implementation can retain D names plus a bounded counter. Alternatively each peer can return one holder bit on close and the center tracks q and admission. Total state and central state have different prices.

## Minimal collision with equal aggregate occupancy

For D≥1 and at least two names use D−1 failures then open a,b versus b,a. Closing a then SS gives 2,2 versus 2,1. Up to the close the two histories even have identical original labels and identical final counts. Any two states with the same active names, q and r but differing H need an empty peer to have opened, requiring at least D prior unit removals from free supply plus one opening. A distinguishing suffix requires a close, a healthy admission and another read to observe its effect. Thus D+4 actions on the longer path is sharp for this collision. For D=2 an alternative without failures opens three peers then closes the oldest versus the youngest.

## Checks and limitations

Python 3.13 -B states.py explores every reachable state by breadth first search, independently minimizes the output machine retaining public active set, checks the formula and separating suffixes for m=0..5 and D=0..6 plus (6,2), 51638 states and pairs. It checks the archived restored counts for all three lanes in both logs, and the second hold and fresh controls in the repeat. Both supplied manifests verified. The prediction for a fresh uncached healthy read is always 2. Inference unknown. Saved 156cbb1736610cbad3306e7380734bf4d351713043ea17774c166f245c7555d0, Git base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest b219859f207aae63ed320b496b3666b8ed897fa77576a2e77a2d64182061f32d.

The collision is prospective for this model alone. The commit may occupy the last large allocation while a peer opens its root. This can invalidate the rule that every positive q yields a new holder. Next separate these mechanisms through an explicit order-sensitive model. No native actions or claims about actual pool cardinality.

