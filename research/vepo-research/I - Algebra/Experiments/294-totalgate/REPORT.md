# Total Boolean contexts suffice, with polynomially many input bits

Fix r synchronous rounds on finite local decision tasks with a designated accepting row. Observe worst and designated query budgets for conjunction with any future independent tasks. Use POOLED profiles. Two components agree in **every total Boolean context** exactly when their Pareto-reduced profiles agree. Even if the original components have promise domains, the distinguishing context requires no promise. Its number of bits is polynomial in r and the largest coordinate of an unmatched point. This does not assert polynomial time to compute profiles or polynomial size in the bit length of those costs.

Use distinguish_total(left,right) on equal-round profile sets, or context(point) on a single rectangle, with final designated coordinate repeated as in POOLED. The context consists of independent Selector tasks, each evaluated by accepts(read) with its own bit namespace. All keys are designated one and every other bit zero. No restrictions on bit patterns. The evaluator computes a fallback by directly addressing the data. The pricing argument below also permits speculative key queries.

## Construction

Write v_t for desired bounds through t<r, e for the designated bound and V for the largest coordinate. As in EXPOSE, r=1 needs no gates. For each t<r define a selector with K keys, n=K+e+1 pad bits and an address computation of s=r−t layers.

Layer one starts at index zero. Each nonfinal layer reads a b-bit address giving the next layer's index. The final layer reads one bit. Each subsequent layer has just 2^b entries, shared by all paths reaching the same address. Every logical bit is the parity of e+1 independent physical bits. Let z be the final logical bit. The selector uses

    D = n + (e+1)((s−1)b+1)

data probes in s rounds to compute the pad Hamming weight plus z. Reduce modulo the least even M≥K. For odd K identify residues 0 and 2 and renumber, leaving K labels. Return the selected key. The same-key residues have the same parity, and adjacent residues give different keys.

Set K₁=2V+3 and K_(t+1)=D_t+1+v_t−v_(t+1). Every K_t−1 exceeds V by telescoping. Choose the first positive b with 2^b exceeding

    H = v₁ + K₁ − 1 + sum (D_i + 1).

The designated budget is J=e+sum K_i. The recurrence gives for each t<r

    H − v_t = sum_{i≤t} K_i + D_t + sum_{i>t} (D_i+1).

H is linear in b with polynomially bounded coefficients in r,V. The first feasible b is O(log(2+r+V)) since exponential growth exceeds any fixed polynomial. Thus even explicitly allocating every address table uses polynomially many bits. For the upper bound probe each whole key set in its assigned batch on the designated path. A later untouched task can still address its key then read it in s+1 rounds. The current one can resolve disagreement of the keys by spending D more in s rounds. Earlier ones are settled. The formula and POOLED prove feasibility for any component having a point below the rectangle.

## Three forced properties

**Certificates.** If a gate used at most K+e probes and q<K keys on the designated input, at least q+1 pads remain free. Keeping the pointer fixed, the achievable weights reach at least min(M,q+2) residues. At most one identification leaves more than q possible labels. An unread reachable key could be false. Thus every gate requires at least K, and omitting any key costs more than K+e. Under J all keys are read and at most e auxiliary probes occur.

**Residual degree.** After at most e restrictions of data bits, each key-selection indicator has real multilinear degree at least D minus the number restricted. To see this, first treat z as an independent bit. In the alternating sum for the coefficient of z times all free pads, every contributing assignment has the same parity because all residues for the key have the same parity. There is a contribution since at least K+1 pads remain free. Next substitute the pointer polynomial. For a chosen path the product of all remaining shares on that path has nonzero coefficient. In the expansion by possible address paths, only that path involves precisely those entries in each layer. Even where paths rejoin, different paths differ in at least one visited entry, each with a free share. An address indicator contains its full product term and leaf parity does too. Thus the monomial survives. Combining with the pad coefficient proves the bound.

If a key is unread, the polynomial of the output contains the product of that key and its indicator. This adds one to the degree lower bound. If the last keys are read in the current batch, flip one newly read key to zero and keep all others one. The output becomes one minus its indicator. The paid data probes compensate for the degree loss. Decision-tree degree lower bounds apply after serializing probes, as in [Nisan and Szegedy](https://web.vu.lt/mif/s.jukna/boolean/Nisan-Szegedy.pdf). The proof needs current residual bounds only along designated prefixes, with the adverse answers above.

**Deadlines.** Suppose a last key finishes in u>t. Flip it in that batch. Through the batch all data probes can match their designated answers. Remaining pads can force the output to depend on z, since enough consecutive weights are available and adjacent labels differ. Each logical bit still has a free share. With fewer than s remaining batches and fewer than 2^b probes, follow the pointer by directing each current entry to a next-layer entry untouched by any post-flip probes so far. This is possible after seeing each batch, with a globally consistent completion. When rounds run out, the last value can still vary. Other tasks can remain accepting. This uses the round restriction, related to [pointer-based adaptivity separations](https://arxiv.org/abs/1702.05678).

## Lower bound and validation

Consider round t up to and including the first early completion, if any. Earlier gates' keys are all paid by the deadline argument. All remaining gates entered the round with an unread key. A gate finishing now contributes at least K+D to the current profile coordinate by the flip and degree argument. One still unfinished contributes at least D+1. These local commitments add by POOLED, since local answers preserving possible acceptance can maximize residual work. Each prematurely completed gate would therefore cost at least K−1 extra, more than v_t. There can be none. Applying the identity at every round extracts the original component's profile within the rectangle and J ensures its designated bound. Hence every unmatched Pareto point is observable.

Run python3.13 -B -m unittest test_totalgate. Sol total294 checked the first timing argument and Sol layer294 independently reviewed the strengthened selector. Six small total gates yielded 15,968 one-hot output checks, 150 restricted degree checks, and 1,499 designated data subsets in the certificate test. A further 2,000 symbolic boxes covered 19,000 gates up to 20 rounds. The generic context for (3,4,2,2) uses 512 bits and budgets (97,51). The particular CONTEXTUAL selector pair admits a much smaller two-bit OR witness. This universal construction gives an upper bound, with no minimality claim.

Sun Dec 20 05:12:06 UTC 2026 parent d5a885a7fdde764e8417db4eb360743f7d1fcd0dc8acbd37df86259005ca99e1 new a803c6b54f1b39d2b694c595aac00096d5d02d24a59336be6ae47dbbdeaa6a28 op 3598. Clean CLI MCP 2bb27f6. Verified 805 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 805 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol total294 and layer294 independently challenged the total selector and strengthened lemmas. Next apply profiles to actual vacancy.

Evidence manifest SHA-256 09bc893a11a3c5fa594ecad26ec20eb69b6fdb5e2c4d772e12f001cdb757eadb.
