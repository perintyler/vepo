# Two independent secrets and a nested third class

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same hidden scanner oracle and mandatory proof protocol as closure212. This is a concrete counterexample to a possible explanation of the .26493 versus .25 gap. A third template can require searching a pool apparently completed by a paid owner, without forcing a larger leading coefficient than .25 on this family. As in [adaptive learning](https://arxiv.org/pdf/1003.3967) each query can resolve many targets. Here we compute the exact direct-sum cost for independent hidden positions and give a simultaneous rule under a nested departure.

## Product construction

Use pools X,Y of n≥3 and m≥2 identifiers, N=n+m, two additional dummy identifiers x₀,y₀ and fixed-width binary cell strings. Each scanner invocation reads precisely one cell in state F or Z and returns one bit. The public corpus is the same in all worlds of these sizes. Every row has fixed slots for its ID, both dummies, the following three lists and two further C lists.

* X complement of length n−1 on X rows, padded with x₀ on Y.
* Y complement of length m−1 on Y rows, padded with y₀ on X.
* All X on Y rows, n copies of x₀ on X.
* All Y, then X complement as in the first list.

Every row reads F on its ID. Bit one selects B, which reads F on x₀ and the first list. Bit zero reads Z on the ID. Z zero selects A, which reads F on y₀, Z on x₀, F on the second list and Z on the third. Z one selects C, which reads F on all Y and Z on its X complement. All coordinates within each template are fixed even when the contents of the cells differ.

Choose f in X and b in Y independently. F is zero on X and x₀, one on Y and y₀, except flipped on f,b. Z is always zero. All ordinary X rows have A, ordinary Y have B, and only f,b flip. A fixed row's full trace and raw disclosures depend only on its own flip status. The complementary lists exclude the exception, so no other position leaks. The two flipped rows cover every actual leaf and both classes, including all dummy calls. Each flip's initial key is available only by buying that row. Thus OPT=2. Sol asked for the product and explicit last-candidate requirement. Even given all other-pool answers, uniform independent secrets require (n+1)/2 and (m+1)/2 expected probes respectively, since a last inferred candidate still requires its actual proof. This lower bound on a distribution implies a worst-case expected ratio at least (N+2)/4, attained here by random orders.

## Nested variant and unavoidable leakage

If both actual owner traces remained unchanged the same proof would replay for every target. No third template can then exist. Instead remove b entirely. Retain f and set Z to one only at a secret c in X other than f. The X flip still discloses every X fork and has the same B trace. Yet a C hides behind that first fork, at a key formerly supplied by b. No ordinary row reveals the changed world. C supplies the missing Y fork leaves and the Z keys on X without revealing f. Both f and c are necessary, and together with any ordinary X row cover all keys and three classes. Thus OPT=3. Here an observer searching for the second flip can waste the entire Y pool.

Use a uniform permutation in both worlds. Suspend a pool upon its first flip. Stop once both flips are acquired. If C is seen or Y is exhausted without a flip, ignore remaining Y and finish X in its own relative order until f,c and one ordinary X row have been acquired. With a nested third, X costs at most 2(n+1)/3+1 by the later of f,c. A Y row is paid exactly if f precedes c or that Y row precedes c. This has probability 2/3. Total at most 2N/3+5/3, well below 3N/4 asymptotically. The policy is for this family. Arbitrary inputs may require recovery after failed proof.

## Checks

Python 3.13.12 test.py all. 16632 secret configurations across pool sizes n=3..13 and m=2..13. 4915812 explicit scanner events and 2203740 relative priority triples. Fixed template constancy, local disclosure, exact cover and each mandatory row checked. The product family gives a slightly stronger finite lower bound than the single ID construction. Next exploit the rule that a hidden extra class must invalidate every surviving two-owner certificate.
Evidence manifest SHA-256 4cc7f457203862f313229b491af503b4bf1c5e072ce120997433ab7d12146618.
