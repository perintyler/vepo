# A linear complete calculus for binary edit products

**Theorem.** For independently concatenated menus of one or two explicit words, counting every path, equality under all future independent concatenations and multiset sums observing final word counts is decidable by a complete local rewriting system. Compute a canonical form in linear token operations and space. It minimizes summed literal tokens among equivalent programs of this class. No bound on multiplicity, lengths, repetitions or ambiguity, no ordering on the alphabet. This does not cover arbitrary larger menus, support after deduplication, choice identity, linked decisions, availability, branching costs or runtime behavior. Token equality and indexing have constant cost in the model.

Use the noncommutative polynomial of counts. Multiplication is independent concatenation, addition is multiset union, and 1 denotes the empty word. Equality suffices by congruence and is necessary by the identity context. Cancellation over a field follows by leading words in length-lex order on the finite tokens in question. The order is used only in proofs. [Arvind, Joglekar and Rattan](https://arxiv.org/pdf/1501.00671) establish a different uniqueness result for variable-disjoint factorizations. [Schrempf](https://arxiv.org/abs/1706.01806) treats general factorization over fields. Here repeated letter variables across factors are unrestricted, coefficients count paths, and input factors have at most two terms. We make no priority claim.

## Rules

1. Distribute common prefixes and suffixes out of each binary menu. Split fixed words into letters. Identical alternatives give a scalar 2 and a fixed word. Move scalars to the beginning. Nontrivial remaining menus are optional 1+w for nonempty w, or divergent u+v with nonempty words differing in both first and last letters. Arms are unordered.
2. For a letter a, slide (1+ax)a to a(1+xa).
3. Adjacent optionals whose words commute can be sorted by increasing length. Equivalently these are powers of a common primitive root. Indeed if two words commute, prefix comparison and cancellation reduce the longer word by the shorter, proving the characterization by induction.

All rules preserve path counts. Extraction terminates by length and splitting fixed blocks, then each slide decreases an optional-before-letter inversion, and each sort swap decreases a length inversion among optionals. Neither increases the other measure. Here is completeness.

## A common multiple forces commutation

For words a≠b and c≠d, nonzero complex scalars λ,μ, suppose a+λb and c+μd have a common nonzero right multiple by finite word polynomials. Then a b⁻¹ and c d⁻¹ commute in the free group.

Otherwise these two elements freely generate a rank-two subgroup. For detail, by [Nielsen–Schreier and free-group centralizers](https://people.math.ethz.ch/~kowalski/expander-graphs.pdf#page=212) the subgroup is free, of rank at most two by abelianization and at least two by noncommutation. Its given generators form a basis since a surjective endomorphism of a finite-rank free group is injective. To see this last step, any nonempty reduced word is detected in a finite permutation group. Make its letters move along successive distinct vertices of a path, using backwards arrows for inverses. Reduction ensures a partial bijection per generator. Complete to permutations. For a fixed finite target, precomposition by an epimorphism permutes the finite set of homomorphisms by injectivity. Thus a kernel word would vanish in every such target.

Draw one edge {a s,b s} per nonzero monomial s of the first multiplier and likewise {c t,d t} for the second. These are edges of the free action by left multiplication. A reduced cycle would be a relation in the two generators. No loops, parallel or repeated edges are possible, as the action is free and generators have infinite order. This finite nonempty forest has a leaf. Its monomial coefficient in the difference of products has just one nonzero contribution, impossible. This proves the obstruction, including signed right multipliers.

## Reading off the normal form

The exponent of 2 in the common content is exactly the number of duplicated options. After removing them every remaining factor is nonzero modulo two, and the product stays nonzero by leading words. Remove and compare those exponents first.

A forced first letter must be literal in normal form. In an initial optional sequence all words can begin with that letter only if each optional word begins with it and the subsequent product is also forced to begin with it. The first nonoptional cannot then be divergent or empty. The last optional would slide over the letter. The empty product is detected by maximum length zero.

A divergent factor has reduced group ratio u v⁻¹ with distinct boundary letters preventing cancellation at either join, including the cyclic join. It has exactly two cyclic sign changes, hence is not a proper power. Indeed cyclically reduced powers repeat the cyclic sign pattern, and a pattern with both signs has at least two changes. By the forest obstruction and cyclic centralizers, two leading divergent factors must therefore have the same ratio up to inversion. Reading the positive and negative blocks gives the same unordered pair. An optional ratio is purely positive or negative so cannot commute with this mixed primitive ratio.

For a leading optional run write its product as F(p) for a primitive positive word p and

    F(z) = ∏ (1+z^e).

The competing run must have the same primitive root by commutation of its first word with ours. Call the remaining product T. No p−α with α nonzero complex can divide T on the left, even with a signed finite quotient. For a subsequent divergent or noncommuting optional factor this follows from the forest obstruction. A subsequent literal must start differently from p by normality, contradicting the top degree of a multiple of p−α. The empty tail has degree zero. Therefore the multiplicity of p−α on the left of the whole product equals the multiplicity of α in F. To justify the upper bound, cancel its known power. If a further copy divided F₀(p)T with F₀(α) nonzero, subtract the left multiple (F₀(p)−F₀(α))T. This would give the forbidden division of T.

Thus F is uniquely recovered by its roots and constant term one. The least positive degree gives the smallest exponent and its coefficient gives the multiplicity. Divide those terms out and repeat. Every leading factor or run is determined. Cancellation completes induction. Since the rules never increase stored tokens, every representation reaches the same minimum. The argument does not give such uniqueness for arbitrary field-valued binomials.

## Why linear

Use the prefix function to compute each primitive root. Keep a stack of letter and divergent barriers and groups of adjacent commuting optionals, recording each group's root by a rotation offset and exponent multiplicities by a growing array. Compare an incoming root with the current one only at equal length, charging comparison to the incoming word. Rotate a matching suffix of groups one step when processing a literal. Group order in the optional subsequence never changes. Adjacent distinct groups remain distinct under equal rotations.

Charge the first crossing and possible failed test to each literal. Charge further crossings to the neighboring pair just crossed together. After a literal separates them they never meet again. Their joint crossings spell a common prefix of the original periodic words at the time they met. For root lengths p,q this prefix has length below p+q−gcd(p,q) by [Fine–Wilf periodicity](https://cs.uwaterloo.ca/~shallit/Talks/wilf3.pdf). Otherwise both roots are powers of the same gcd-length block, contradicting distinct primitive roots. Each group has at most one left and one right neighbor over its life in the group sequence. Hence extra crossings cost at most twice total stored root lengths. Exponent array growth and emission are linear by charging each maximum to its attaining word. The implementation uses hashable tokens and unordered pairs. Deterministic comparisons up to arm order also suffice. Cost includes menu count to cover empty alternatives.

Fresh independent Sol reviews gave the prefix-mass and cyclic log approaches in review.md, checked the forest proof in forest.md and verified amortization in charge.md.

## Evidence

Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6. Op 3197 from 369673f13e520642ae93f0b4a9a65c579eb5e401caaf72a01680b8601fb5add8 to 650702f6fcd01f20caff3d09819165257c810297580857a2fc06985c32340327. Sync and byte/mode audit verified 128 unchanged and 3 additions. Configured vepo check scoped by CHECK_CHANGED_FILES to these paths ran formatting only with lockfile advisory. With PYTHONPATH pointing to Slot research/delta-algebra, experiments 62-series, 50-anchors and 66-discover run python3.13 -B -P -m unittest -v test_binary_normal test_discover test_trace_verify test_trace_product test_trace_triple test_trace_pair test_trace_plan (31 passed) and python3.13 -B -P on exhaust.py, rotation.py and panel.py. Compare saved.txt, rotation.txt and panel.txt.

Binary alphabet, sum of alternative lengths ≤7, excluding empty singletons and duplicate alternatives in this enumeration. All 308,106 plans, 95,374 ambiguous, agreed exactly with literal count equivalence in 69,844 classes. 2,435,360 incremental term products and 1,934,854 extra replay terms. Unit tests also cover constant multiplicity. On 1,000 seed 670 random plans, 5,239 individual slides and 644 swaps gave the same forms as 4,678 group rotations. Adversarial 512 identical optionals before 512 matching letters took 262,144 slides or 512 group rotations.

All 71 Git-derived 50 proposal plans normalized identically to their 66 blind recoveries. Counts fell from 5,287 stored tokens originally and 5,154 after prefix-constrained recovery to 5,114, with 21 further improvements over 66. Zero rotations on these real inputs. No CPU speed claim. Next invert the theorem on an arbitrary acyclic counting graph.

Evidence manifest SHA-256 8eb78fe16819032211ca0a9531a1814a12052afdc881cfb2ab8bffe0b1bca0d2.
