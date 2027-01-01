# Trusted counts reveal a copied row but leave a choice of orders

Saved 4a266aec0fa7c56cdc20fdff2ed739153f62ca624b816702e48a7c70f8e648c4, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 8fdfaa175ef7438b24a1d16526ef51118a39943305fe605bd4fb6850c3511182.

Fix a universe of n distinct features. Each step adds exactly one. Know both endpoints. Interior reports Y_i may each be any subset, with at most f erroneous rows. This schedule is a substantive additional assumption, imposed here on the 37 introductions after the initial sample in F649. It is not a guard supplied by the storage system.

For every rank-valid row j and endpoints, sum over earlier valid rows i contained in Y_j. Set P_0=1 and add P_i (j−i)! to P_j for each such i, then multiply P_j by z if j is interior. A fixed permutation matching m interior reports contributes (1+z)^m to P_n. Every choice of matched ranks forms a path and its gaps permit independent arbitrary internal orders of the specified additions. Conversely those orders recover exactly the permutations realizing the chosen reports. Thus coefficients of P_n(t−1) give counts by exact matches. Complexity O(n³) integer operations plus subset checks, with O(n log n) bits per coefficient even allowing absolute intermediate sums bounded by n! times an exponential. Counts give uncertainty under a uniform feasible-set prior only.

For a consistent report relabel the features in reported order. Matches are then exactly the cuts in [Stanley's connectivity set](https://cs.uwaterloo.ca/journals/JIS/VOL8/Stanley/stanley80.pdf). This recovers the factorial gap enumeration. The application here allows incompatible observations and malformed ranks by deleting transitions and vertices. Sol independently derived binomial inversion and a sharp small distinction. For n=3 and f=1 reports {a},{a,b} admit three histories while {a},{b,c} admit four with identical sizes.

Python3.13.12 -B offline.py, deterministic 899938 inclusive units. All histograms agreed with explicit permutations on 1+4+64 unrestricted and 96 rank-correct streams. With 37 additions the clean staircase admits 1,36,700 orders at distances 0,1,2 respectively. A copied successor at rank 17 gives 0,2,74. For any single adjacent copy and f=1 its size localizes the error, leaving both orders of the two additions interchangeable. This still needs one trusted bit. Conversely an adjacent transposition of true additions preserves every rank.

Next find optimal independent row reads for exact recovery. Would uncertainty volume predict their cost?
