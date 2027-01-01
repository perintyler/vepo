# Two menus suffice to make distinct balanced output counts hard

Fix the binary menus A={0,00} and B={00,01}. Given an explicit sequence of them and a required length, counting distinct output texts is #P-complete under polynomial-time reductions using **three nonadaptive counts**. Every feasible family contains the all-zero word. This resolves the number of menu types under this reduction, leaving one-call hardness open. The count of in-scope vectors itself is elementary. Every B contributes two choices. Choose exactly the required number of short A sites.

For one fixed two-word menu {u,v}, repeated m times, nonempty words, the answer is easy. If equal lengths, the answer at the right length is 2^m for distinct words. If unequal lengths, the target determines the number of each word, if feasible. Commuting words give one text. Otherwise all histories are distinct and one binomial suffices. This last property is classical [two-generator code theory](https://www.cambridge.org/core/books/abs/algebraic-combinatorics-on-words/codes/200676204CD7295ED832D6350001704C). For a direct induction, incomparable prefixes parse uniquely. If v=uw then u and w cannot commute if u,v do not. By induction u,w parse uniquely. The encoding into their token strings X and XY is itself injective, since each Y attaches to the preceding X.

## Pin both padding extremes

Take a middle of P sites B except for D isolated markers A. Put 2q sites A on each end. Require total deficit 2q relative to maximum length, hence exactly 2q short A sites overall. Let F(l,r) be the distinct count after dropping l left and r right sites for l,r in {0,1}, with the same deficit. Restore 00 per dropped site in the answer for set comparison. These injections align lengths. The resulting single-trim sets are exactly the words with some derivation having a long pad on the respective side, by permuting equal padding sites. The double trim requires one derivation with both properties.

Write the left and right deficits as i,j. A derivation without a long pad on each side must have i=2q or j=2q, hence all internal markers long. Call these the extreme cases. By considering word membership, the quantity

    U = F(1,0)+F(0,1)−F(0,0)−F(1,1)

counts precisely words admitting both extreme explanations and no nonextreme explanation. Indeed the double-trim set is contained in both single trims. Outside it only extremes are possible and both single trims together cover the untrimmed set. For a palindrome of menu types the two single counts agree. Reverse a word and rotate the reversal right one bit. Every possible one moves from a reversed B's leading bit to its trailing bit. All A sites and the wrap bit are zero. This bijects outputs for reversed menu sequences, also respecting a fixed length. Thus three counts suffice. This symmetry and an independent audit of the trim identity are due to Sol two_review.

## Charge undesired explanations to switched parity

First consider only long internal A and even i, giving shifts 0 through q in units of two bits. All first bits of cells are zero, leaving the other bit free except at a marker or exterior padding. In both extremes together the common window has P−q cells. Make every internal B run at least g sites long, and both end runs longer than g+2q+2. A nonempty set of short internal A switches the parity of the free bit on at least one run relative to the extremes. An odd initial offset already has this property on the first run. Every internal run lies entirely in the common window even allowing the maximum alignment displacement, and at least g whole cells remain from either end run after clipping. Thus at least g positions of the P−q potentially variable bits must be zero. It does not matter if some were also forced by markers. Bounding from the entire window avoids double charging.

At most 2^D(2q+1)^2 choices of shortened internal sites and pad totals matter. If V counts extreme words excluding only the other long-internal even shifts, then

    0 ≤ V−U ≤ 2^(P−q−g+D) (2q+1)^2.

This correction is real. Ignoring it failed on 100 of 108 phase controls. A one-sided trim would leave other terms without full span q, losing the common scale.

## Recovering clique counts

Use 46's endpoint graph, included here for clarity. For n≥1 vertices, integer ruler r_i=i+(n+1)i² starting at i=0 has distinct positive differences. Reduction modulo n+1 gives the index difference and hence the index sum from the squared difference. Set L=4(1+max r), q=10L(g+1), t_i=(4L+r_i)(g+1). Allow only q, every t_i and q−t_i, and differences for edges. Each allowed distance is at least g+1. A clique of shifts containing both 0 and q must place its interior points either in the t cluster or its reflection. No small difference has an allowed complement, and cross distances between .15q and .2q are forbidden. Unique differences therefore give exactly two full-span cliques per nonempty original clique, size increased by two. This uses the endpoint device from checked R14 Possibility and [Sidon embeddings](https://arxiv.org/pdf/1502.00965).

Write T=n+2. Choose even K greater than (T+2)log₂(q+1)+6, the next such even integer suffices. Put D=K(T+2)^2. Double g from one until

    g > (T+1)D + 2 log₂(2q+1) + 4.

All sizes are polynomial since the right grows only as O((n+1)^4 log((n+1)(g+1))). Integer bit lengths can replace logs in these choices. Make K isolated pairs of markers at each allowed distance, and isolated singles to D total markers. There is room since twice the number of allowed distances is at most (n+1)(n+2). Mirror half the groups across the middle. Space groups by more than q and the required end guards, increasing P polynomially as needed, in particular P>q+(T+2)D.

For any k shifts containing both endpoints let e be the number of their pairs at allowed distance. Their intersection has

    2^(P−q−kD+Ke)

texts. Only within a marker pair can two positions coincide, exactly K times per allowed shift pair. There are no triple coincidences. All markers stay in the common window. This dimension argument was independently seen with three types in 46 and checked R15 Possibility. The changes here are eliminating the wildcard menu and separating the resulting variable-length errors.

Inclusion-exclusion for V uses these terms with sign (−1)^k, as k−2 interior shifts are excluded. To recover size k≤T, k≥3, divide U by 2^(P−q−kD). The normalized parity error is below 1/16. The error from truncating after size k is bounded by the first omitted unsigned layer by Bonferroni, hence by

    (q+1)^(k+1) 2^(−D+K binom(k+1,2)) < 1/16.

All retained terms are integral after normalization. Round once, apply sign (−1)^k and reduce modulo 2^D. Smaller sizes disappear. Size k gives base 2^K coefficients indexed by e, each at most (q+1)^k, without carry or wrap. Read e=binom(k,2) and halve to count original (k−2)-cliques. For #P hardness use the graph of satisfying local assignments to clauses, joining consistent assignments across distinct clauses. A clique of size the number of clauses corresponds to one satisfying assignment when each variable occurs. Polynomial verification circuits admit bounded-width clause encodings with unique gate extensions. Membership guesses the text once and checks reachable menu and prefix pairs. This gives the stated reduction without any practical file-size inference.

## Checks and provenance

Algebra Delta 13913b00c2c9492037253187c1b8052daef1c332a374f0800da8b74766980f1c, Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6. Checked R15 manifest 92f12633cfeb48634958f35b924adb4c40a09f1d326c78e29c9dc5c48bec5edf. Two-end construction recorded before reading those reports. R15 Foundations also gives hardness for variable sites with one alternative per length, which is a different restriction. No literature priority claim.

Run python3.13 -B test.py | diff - second.txt here with assertions and Python 3.13.12. 1,566,720 literal vectors over ten middle/deficit pairs and four trims each. Independent masks and Boolean decomposition checked 108 small phase examples and 6,847 patterns including literal controls. 411 signed extraction layers with and without a small adversarial perturbation using synthetic exact arithmetic. 170,098 subset visits. The graph embedding was separately tested in 46. No full large reduction instantiated. The first arithmetic control attempted a negative shift on artificial sizes with T>q+1. The corrected baseline exponent covers even these sizes. See first.py, result.txt and error.txt. Next ask if a single count suffices or if inexpensive collision statistics suffice for a practical scheduler.

Evidence manifest SHA-256 99c369308e3d9f7cb3c67cede8a046b16b138c8924058c6e643162069cd60836.
