# Unbounded interaction order from single-literal text emissions

**Theorem.** For every k≥2 and any chosen Boolean vector, two straight-line edit plans on the letters a,b can agree everywhere except on that vector. Each emitted letter is unconditional or gated by a single literal. Names can recur. The two output lengths agree on every input. The longest explicit plan uses 4·3^(k−2) token occurrences. With straight-line sharing, O(k²) binary concatenation rules and terminals suffice.

Thus no test radius depending only on the literal guard width suffices. Even under constant alphabet and width one, checking equality by querying only the equality bit at chosen assignments requires all 2^k tests in the deterministic worst case, or Ω(2^k) bounded-error randomized queries. On the all-equal transcript every unqueried point could be the hidden failure. For error ≤1/3, couple each instance to that transcript using the same coins. Each point must be queried on that transcript with probability at least 1/3 by the difference in acceptance probabilities. This lower bound does not cover seeing the actual emitted words, inspecting source, or the white-box contraction of 71.

## Construction

Write [w]_g for emitting w if a literal g holds. Start with ba versus [b]_{¬x}[a]_y[b]_x[a]_{¬y}. They have length two and disagree precisely at 11, using the two-bit building block from independent Sol linked_test in 71.

For each additional bit z transform both plans at the level of their guarded letters:

    [a]_g  →  [ab]_g
    [b]_g  →  [a]_{¬z} [ba]_g [b]_{¬z}

Allow g=true throughout. Let m be the larger number of potential b positions in the two original plans. For the side with s such positions, append m−s copies of [ab]_{¬z}. If z=1 the outputs undergo the injective uniform substitution a↦ab, b↦ba. If z=0 each old position emits one copy of ab per active letter plus an extra copy for each potential b. The result equals (ab)^(m+old output length) on both sides. Consequently a difference survives iff the old difference survives and z is true. No new conjunction guard has been used. This is a construction on guarded text, not a rewrite of only the realized output. Change literal polarities to move the exceptional point anywhere.

Both plans have equal numbers of potential a and b positions internally. The larger plan triples in length at each step and their length difference doubles. The exceptional words have length 2^(k−1). For an ordinary acyclic binary concatenation grammar with guarded terminals, share the expansion of each (level, letter, guard) through all remaining levels. There are O(k²) such triples and each needs constant work. Appended padding runs can use O(k) doublings at each level. The grammar does not require parameterized rules.

## A universal upper bound

If D bounds emitted length and h is a minimum distinguishing weight, restrict to the h changed names and fix all others. For h≥2 lengths agree everywhere by affinity. For any fixed word of length j<h, its number of scattered occurrences is a polynomial of degree ≤j in the bits. Each occurrence contributes a product of j literal indicators. A difference vanishing except at all ones would need degree h by multilinear uniqueness. Hence the exceptional words have identical scattered-subword counts up to h−1.

In particular pick a letter whose two position indicators differ. Form the polynomial P(t) with their differences as coefficients, indexed from position zero. The r-th derivative at one divided by r! counts differences of occurrences ending in that letter with r arbitrary preceding selected letters. Thus (t−1)^(h−1) divides P. Drop leading powers of t to get constant term of magnitude one and coefficients in {−1,0,1}. By [Borwein, Erdélyi and Kós, Theorem 2.1](https://www.cecm.sfu.ca/~pborwein/PAPERS/P122.pdf#page=6), h≤1+O(√D). The argument also applies to larger token alphabets. This leaves a gap between logarithmic and square-root dependence on explicit length.

Independent Sol four_construction observed a complementary rank constraint. Fix two oppositely colored tokens aligned at the exceptional assignment. Hold their controlling bits fixed. The other bits' single-flip changes to their rank difference can have no nonempty subset summing to zero since simultaneous flips then preserve the mismatch by affinity. For the special commutation template UW vs WU with fixed nonempty U and k inputs controlling W, a single exceptional input forces k≤|U|. Indeed for k≥2, length divisibility by the primitive period extends to the exceptional vertex by the affine parallelogram identity. Some W token then mismatches U repeated at its rank. Holding its controller fixed, |U| other flips would have a nonempty subset preserving its rank modulo |U| by a repeated partial sum.

## Replay

Git d6036f206787580a4b0f6d8548b43e1579589ecf Slot 19 clean Vepo 2bb27f6 unchanged d6de33845e248aba9f2320b2a3c204eafba3e9ea1a7234e50a03872f1db8379c. Set PYTHONPATH to saved research/delta-algebra. Run python3.13 -B on moments.py, lift.py and grammar.py. Evidence is in corresponding .txt files. An earlier attempt with solver.py and Z3 4.15.4 on fixed length-seven targets returned unknown after 12,001 SAT conflicts. No model or timing inference. The bounded scattered-word test through length eleven found the first three-equivalent binary words at length seven. The construction uses length eight at k=4. Explicit verification covered all 508 assignments at k=2 through 8, with minimum witnesses independently returned by 71 through k=5. Grammar replay matched after polarity changes through k=8. At 16, 32 and 64 names checked lengths only. The 64-name representation has 10,949 rules including terminals and exceptional length 9,223,372,036,854,775,808. Next ask whether a slight increase in guard expressiveness makes compressed comparison intractable.

Evidence manifest SHA-256 3334f35f6b0fd728313386cfc9abad03e4b0ffc29c63c9f29324aaa8133d2cb8.
