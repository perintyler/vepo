2026-12-19T11:30:04Z

# Orthogonal Vectors reduces to reachability at a prescribed test

Assume the Orthogonal Vectors conjecture in the form that, for every fixed `ε > 0`, some constant `c` rules out time `O(N^(2−ε))` for deciding whether two lists of `N` Boolean vectors in dimension `⌈c log N⌉` contain an orthogonal pair. Then prescribed first-difference reachability for general ordered byte-test maps has no uniform `O(S^(2−ε))` algorithm for fixed `ε > 0`, where `S` includes the explicit menus and the ordered tests. This holds with a fixed byte alphabet, menus of arity at most three, and no holes in the sets of available word lengths. The supplied reference trace is always reachable. The construction also rules out `O((nM)^(1−ε))` for fixed `ε > 0` when `n` is the balanced output length and `M` is the explicit menu input size, even when the tests have size `O(n)`.

## Construction

Let `A_1,…,A_N` and `B_1,…,B_N` be the input lists in dimension `d`, with `N ≥ 1`. Choose the least odd `L ≥ d+1`. Use distinct byte symbols `p, g, m, f, x, 0, 1` for padding, guard, marker, flag, poison and the two bits. Set `n = 8NL+2`. A balanced vector selects one word per menu and concatenates them to length `n`. Positions are zero-based.

The menus, in order, are

1. One flag menu `{ε,f}`, where `ε` is the empty word.
2. `n/2` copies of the padding menu `{ε,x,pp}`.
3. For each `j = 1,…,N`, a singleton menu emitting `g p^(2L−1)`, followed by `L` menus of the form `{ε,b}` for the successive bytes `b` of the word `m B_j p^(L−d−1)`. The notation `B_j` here encodes its bits as bytes.
4. One singleton menu emitting `g`.
5. `n/2` further copies of the padding menu.

Each menu's length set is an integer interval. The only arity-three menu has lengths `0,1,2`.

For each position `k = 0,…,n−1`, test membership in the subset of the alphabet defined below, and require answer true in the reference trace. Define the real row starts as `r_i = 2L(N+i)` for `1 ≤ i ≤ N`.

- Reject `x` everywhere. Allow `g` only at multiples of `L`.
- Allow `m` only at the real row starts.
- For `1 ≤ t ≤ d`, reject byte `1` at `r_i+t` exactly when bit `t` of `A_i` is one.
- Allow all other cases.

The prescribed last test is at coordinate zero and asks whether the byte equals `f`. Its reference answer is true. One reference witness emits the flag, uses `L−1` prefix padding bytes, skips every optional part of every `B_j` gadget, and fills the remaining output length with suffix padding. The guards align at multiples of `L`. Both padding lengths are even, nonnegative and at most `n`, so the menus can realize them.

## Equivalence

Consider a witness reaching the last test with all earlier answers true and taking the false branch. The flag must be absent and all padding choices have even length. For each gadget, from its guard to the next guard, the distance is `2L+s`, where `0 ≤ s ≤ L` counts selected optional bytes. Both guards lie at multiples of `L`. Hence `s` is zero or `L`, and the optional part is wholly absent or wholly emitted. The mandatory guard words and terminal guard have total odd length `2NL+1`. Since `L` is odd and `n` is even, the number of emitted optional parts is odd. In particular, at least one part is emitted. Its marker places it at a real row start `r_i`, and the tests at the next `d` positions imply `A_i · B_j = 0`.

Conversely, suppose `A_i · B_j = 0`. Omit the flag and emit only the optional part for `B_j`. Use `r_i−2Lj = 2L(N+i−j)` bytes of prefix padding, placing its marker at `r_i`. This prefix length is even and lies between zero and `4NL`. The guards align, the bit predicates pass, and the remaining suffix length is even since the emitted optional part has odd length and cancels the parity of the mandatory length. The suffix length is nonnegative and at most `n` by construction. The completed vector reaches the prescribed false branch.

## Cost and scope

The construction uses `O(N(d+1))` alphabet symbols, menus, tests and constant-size predicate tables. Word-RAM construction time has the same bound with words large enough to hold positions. Explicit bit encoding of the test positions adds at most a logarithmic factor. Thus on logarithmic-dimensional OV instances, both `n` and `M` are `O(N log N)` in the word model and any fixed subquadratic saving survives the logarithmic factors. The reduction uses one specified sibling and a fixed coordinate order with a single repeated coordinate. Arbitrary leaf labels can all be identical.

The no-hole hypothesis concerns declared menu lengths. Some declared lengths fail the earlier predicates, which can create holes in the surviving lengths. The construction gives no lower bound under an additional hypothesis that lengths remain interval-valued after predicate filtering. The coordinate predicates encode arbitrary rows of the OV instance. Transferring the bound to an actual native parser requires showing it realizes a suitable family of traces and predicates. The abstract result gives no native timing or trace claim.

This was a paper challenge. Test runs, measured runtime and inference counts are unknown.
