# A certified budget bracket

Private bb959f2628803b4ea3576d14e16ea6e559599aa4ac9513f6b3da28fc5e85dbd4. bills771 cea650cfdb52503fe7ed90ae269a03fae2f01a56c136c77af24e77362eccffa0. Direct runs preserved, bash "$E/replay.sh". Double mode 426, experimental limit L = 65,536 labelled bytes. Optimize total Hamming disagreement H with that class, breaking ties toward lower bill B when possible.

Use [biobjective dichotomic search](https://coral.ise.lehigh.edu/~ted/files/papers/BICRIT2.pdf) with exact degree-constrained optimization on a common projected proof circuit. Starting from the two lexicographic endpoints of bills771, select positive integer weights a and b making aH+bB equal at both endpoints. Reduce by the gcd. The oracle returns the exact minimum M. Every output under the cap satisfies H ≥ ceil((M−bL)/a). If M is smaller than the endpoint score the new efficient point lies strictly between their bills by the support of each endpoint and positive slopes. Replace the endpoint on its side. At equality the chord certifies the lower convex envelope at L. This does not certify an attainable discrete optimum. Sol's (B,H) points (0,4),(1,3),(2,0) at L=1 give lower bound 2, discrete optimum 3 and supported incumbent 4. In 400 small grids with 848 classes there were 28 nontrivial budget brackets. Bounds held and all happened to attain their discrete optimum with a supported point.

Seven calls and 14,946,638 degree split trials after the endpoint and gradient computations. Supported bills 64,173 and 69,436. Best feasible sampled solution costs 434.266920693 mean label disagreements and changes 90 paths. Verified by direct pinned physical optimization. Lower bound 433.973021356, gap 0.293899337 in the same units, rounded. All weighted optima, address ranks, exact integer bounds and endpoints saved in scope.log. The support solve tied 12 ways. No claim of discrete optimality, measured acceleration or behavior. Next exhaust only the remaining scalar slack with exact budget-aware Pareto joins.

Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

```
pair 96 80 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 51 63
pair 80 64 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 63 80
pair 64 48 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 d6a66552d3a40af452bba197cec284890bd8ccb9 80 80
pair 48 32 d6a66552d3a40af452bba197cec284890bd8ccb9 1837df17cdfa2d216028bc45863d659facb10549 80 87
pair 32 24 1837df17cdfa2d216028bc45863d659facb10549 551a7f51a598cfb1e99f026dfd95590e8cd4e543 87 88
pair 24 16 551a7f51a598cfb1e99f026dfd95590e8cd4e543 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 88 94
pair 16 8 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 94 169
pair 8 0 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 d6036f206787580a4b0f6d8548b43e1579589ecf 169 195

```

Evidence 0f10acc339962e0cd9c68d49d609568dd0bb23c7685b75c8d831101b6da532d9.
