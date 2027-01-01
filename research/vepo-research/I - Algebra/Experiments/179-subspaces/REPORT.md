# Less information by changing the merge operation

Use the independent file chains, free choice of check-before-first-write requirements and exact static continuation of SYNCPRICE. A b-bit report can merge progress by an arbitrary associative, commutative, idempotent operation on its image. How much is lost if the operation must be bitwise OR?

**First law.** Bitwise OR with b bits is feasible exactly when at most b blocks can be formed with all within-block checks required for every write there. This holds even for overlapping flags. For each i compare the tag of its principal write ideal with the tag of the largest ideal omitting its check. The former has a bit absent in the latter, since otherwise joining them would identify a changed file with an untested one. Choose one such bit. Every write with that bit must wait for this check by monotonicity. Grouping by the chosen bit proves necessity. Conversely flag each block with at least one completed write and bypass its checks.

## A separation for symmetric prices

Let files be the odd-weight binary vectors in even dimension d. Charge one per wait on an orthogonal vector and zero otherwise, using dot product modulo two. Require exactly the nonorthogonal checks, including each file's own. Report the linear span of the files whose first writes completed. Merge by subspace sum. A check vector is nonorthogonal to the span exactly when it is nonorthogonal to some generator. This recovers precisely the union of the required checks. Bypass their initial guards and retain all others. Later reverts cause no difficulty. The number of report bits is at most d² by padding a canonical basis to d rows.

Any zero-price OR block must have pairwise dot product one. For a fixed member x, all differences to x span a totally isotropic space inside the orthogonal complement of x and the all-ones vector J. Their plane is nondegenerate since x·J=1 and J·J=0. Its complement has dimension d−2 and is nondegenerate. An isotropic space lies inside its own orthogonal complement there, hence has dimension at most (d−2)/2. Each block contains at most 2^((d−2)/2) files. Thus all 2^(d−1) files require at least 2^(d/2) OR bits. The bit ratio is unbounded, even though all costs are symmetric. No optimality of the span code among general merges is assumed.

## An explicit 432-file instance

Use d=10, e the lowest bit and H the 256 even vectors with lowest bit zero. It is the nondegenerate complement of e and J. Every odd vector has unique form e+w+aJ with w in H. First take the 256 with

    a = q(w) = weight(w)/2 + w·6  (mod 2),

where 6 has the second and third bits set. Fill the remaining 176 slots from the opposite lifts in increasing w order. On the first section the dot product of labels for w,z is 1+q(w+z). This uses q(w+z)=q(w)+q(z)+w·z by counting the overlap.

In a block the differences of section points from one fixed section point, taken in H, therefore span a space on which q vanishes. Each difference has q zero, as does each pairwise sum, giving pairwise orthogonality and hence vanishing on their span. Its dimension is at most four. A four-dimensional such space L would equal its own orthogonal complement inside H. On each other coset q would then be a nonconstant affine functional, contributing eight zeros. This would give 16+15·8=136 zeros. Instead q has 120, since translating the half-weight form by 6 complements its values and the original has 1+126+9 zeros. So a block covers at most eight section points and at least 32 blocks are necessary.

For attainment take U spanned by disjoint bit pairs 6,24,96,384. For each coset representative w of U in H and each a, take the 16 vectors

    e + w + u + (a + w·u)J,    u in U.

Pairwise products are one since U is totally isotropic. These 32 blocks partition the full universe and restrict to the instance. Thus OR needs exactly 32 bits.

## Executable codec

subspaces.py ranks even the unused subspaces to simplify encoding. Split dimension-k subspaces in ambient dimension d by whether the top bit occurs. If absent recurse in d−1. Otherwise the kernel of this coordinate has dimension k−1. Above the kernel choose one top-bit row reduced at its pivot columns, leaving d−k free bits. These cases count and rank recursively, concatenating ranges by dimension. Unranking reverses the choices. This uses the established approach of [Silberstein and Etzion on enumerative subspace coding](https://arxiv.org/abs/0911.3256). Our application concerns recovery obligations and constrained merge operations.

Run python3.13 -B -m unittest test_subspaces. Direct set closure checked all subspaces through d=5 and every pairwise merge through d=4. Tested every write subset through d=4, 1,000 seeded subsets at d=5, and 500 rank round trips at d=10. Verified the section product identity on every pair and the full 32-block certificate. There are 229,755,605 subspaces at d=10, fitting 28 bits.

Apply in first-appearance order with byte-path ties to the 432 file chains from d6036f206787580a4b0f6d8548b43e1579589ecf. Nine seeded split-report cases including empty and complete first writes recovered exactly the required checks and the original whole function by composition. The vector labels and prices are synthetic. The construction uses 92,960 required pairs, including free ones. A block solution may require far fewer pairs. The four-bit saving prices a particular constraint. Ranking, decoding and merging cost computation, and no reduction in overall execution time is claimed.

Sat Dec 19 22:13:40 UTC 2026 parent ebdab9518de360e5540c64cb216001f70e99a9534b4fdf0b808c809784d420b5 new fd19aa150bbe33178e9053cc0f90130238096a709b17ee71670decd70c22a684 op 3411. Clean CLI MCP 2bb27f6. Verified 460 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 478 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol subspaces_review independently confirmed decoding and dimension bound. Parent gave exact 432-file proof. Next determine worst-case bit separations and implications for sparse independent authors.

Evidence manifest SHA-256 f4d3774dc00a4560849c0f3bfd296e746b422abaa9e7060d5c66975531abc5ae.
