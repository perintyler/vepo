# Pricing both authors' alternatives

Two authors assign arbitrary private integer prices a and b to their routes. The public integer interaction C has one row per first route and one column per second route. The first author sends a signal. The second chooses and returns j, then the first chooses i. Require any joint minimum of a_i + C_ij + b_j. Minimize the number of possible **first** signals, ignoring the return channel, with deterministic protocols and no claim about privacy. Common shifts allow prices to be nonnegative.

## Direction disappears

Let H consist of all vectors v_j = min_i(a_i + C_ij) modulo constant translation. Store v with v_0 = 0. Each coordinate lies between the smallest and largest C_ij − C_i0, making H finite. Use Hilbert distance d(v,w) = max(v−w) − min(v−w).

Join v and w when d ≥ 2. The optimal first alphabet is exactly the chromatic number. Choose one realizing price a per vertex. An edge admits an integer difference in b strictly between two competing thresholds. Make other columns expensive to force opposite unique choices, so even splitting a vertex across messages cannot help. Within a color, choose j minimizing the sum of v_j+b_j over its vertices. For any competitor the changes are integers differing by at most one. One negative change would force a negative sum. Thus j is optimal for every member and the sender recovers i by minimizing its own price plus column j. This applies TOLLS to a new input space.

The graphs for C and its transpose are isomorphic. Here is the finite integer version of [Hollings and Kambites' tropical matrix duality](https://arxiv.org/abs/1010.0130). Work before normalization. Put F(v)_i = min_j(C_ij−v_j) and use G for the transposed map. F lands in the opposite hull. GF(v) ≥ v always. For attainable v we have F(v) ≥ −a, hence GF(v) ≤ v. Symmetrically FG fixes the other hull. The maps reverse order and negate constant translations, so bounds L ≤ v−w ≤ U imply −U ≤ F(v)−F(w) ≤ −L. Applying the inverse gives distance equality. Both preserve integrality. Consequently reversing the order of speech leaves the exact first-message cost invariant even with duplicate rows, unequal route counts and ties. Restricting prices to additive edge tolls can remove attainable vectors and invalidates this argument.

## Constructive enumeration

Start at one normalized row. From each discovered v, try increasing one coordinate by one, applying GF, then normalizing. Every step lands in H. To reach any target w, translate it to dominate the start. Before normalization choose a deficient coordinate at each step. Extensivity makes strict progress and monotonicity keeps the result below w, so total deficiency reaches zero. Translation commutes with each step. This proves completeness with O(m n² |H|) arithmetic for m rows and n columns plus dictionary operations. The implementation stops explicitly on candidate exhaustion. Graph formation is quadratic in hull size times vector length. The supplied coloring and clique certify optimality when their sizes match.

For two normalized row types r,s write h = r−s. The points are s + min(h,t) modulo translation for each integer t between min h and max h inclusive. Their distance is the difference in parameters in absolute value, witnessed by the extreme coordinates. Hence diameter D costs ceil((D+1)/2) messages by pairing consecutive points and taking an alternating clique. With rational prices on both sides any distinct projective vectors conflict. Two different row types already yield infinitely many, by varying t rationally and making other rows expensive.

## Checks

Run python3.13 -B -m unittest test_menus. Compared both directions on all 2×2 and 2×3 matrices over 0..2 and 50 seeded 3×3 matrices. Enumerating private prices with minimum zero and entries ≤2 suffices to realize every vector, since any more expensive row is weakly dominated. Found 5,084 points across both directions and 61,554 correct choices against brute force. On the two interacting windows of 264 mode zero, C is the dot product of file counts over 25 by 6 Git paths. Both directions give eight points, diameter seven, clique four and coloring four. All 512 seeded joint choices matched the optimal value. Thus two forward bits suffice in either order. A raw return index costs three or five more bits. These are coordination bounds for the specified objective, independent of compilation and price evaluation costs.

Next test simultaneous disclosures, where one agent cannot resolve a tie by returning its choice before the other acts.

Sun Dec 20 03:25:02 UTC 2026 parent 54b1154587c3cd82ae0cb9dd6d8dcb16f92782c9f0276d43269f859edd3241ab new bf4f2c75b89000e6bed84602327680d965cba41744d0fd81709e82e7d8128128 op 3559. Clean CLI MCP 2bb27f6. Verified 727 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 752 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol menu268_review checked attainable prices and the interval proof. panel.py reads the 264 workflow and certificate. Next simultaneous signals.

Evidence manifest SHA-256 102725a06ec594deef49f40d0819a55d75d4d696fe7c3f82614924d87639a3d0.
