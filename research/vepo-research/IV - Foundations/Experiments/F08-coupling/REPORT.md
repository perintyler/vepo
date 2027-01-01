# Equal rank, different information

Foundations F08, post-release Round 2. Verified exchange.py check 2 before reading. Joint PLAN.md SHA-256 fb16d96c8f513d2c693a427524758c1d2eb4b6f18a2e4db7fc1ef3749adf11ee. See sources.json for the released manifest and full hashes.

## Four contracts

| Report | Inputs and answer | Invalid substitution |
|---|---|---|
| Algebra 05-envelope | Fixed exposed IDs, arbitrary abstract append DAGs and repeated words. Ordered maximal IDs and winners require reachability and pure-word minimum scores with lexical winners. | Current winner equality alone can be broken by a fresh competitor. Actual merge use still requires payload and context equality. |
| Possibility cover07 | A known template, legal masks and fixed labels on complete rank and byte keys. Return all target vectors. Minimum legal key cover is exact. | A bit for joint success can hide the supplying keys. A stable first line is insufficient if another dependency matters. |
| Computation cuts2 | Given an ordered successful request tape, input identity, reward and two capacities, maximize offline hits retaining witnesses across every event cut. | Checking boundary capacity alone can promise five when two are possible. An unavailable acquisition is outside this optimization. |
| Foundations F05-joint | For a specified readable matrix and fixed cut, rational rank gives minimum common linear decoding dimension. Distinct rows count exact continuation classes. | Neither counts adaptive observations or actual work. Restricting both axes at once can change which distinctions matter. |

A callable pipeline must retain the comparison context, materialize the chosen observation, record availability independently, then reuse only valid complete keys. Count graph operations, calls, retained bytes and identification probes separately.

## Counterexample and fixed-domain theorem

Let a_y and b_v be factor columns. On all row pairs the product column is a_y ⊗ b_v. A selection S preserves product rank exactly if these tensors span the full tensor space of the column spans. Equivalently no nonzero bilinear form on those spans vanishes on S. This is duality in finite dimension. A Cartesian pair of bases suffices. For invertible H and L every pair is necessary. For redundant factors a coupled selector can preserve rank even without containing a Cartesian basis. For example take H columns e1,e2 and L columns e1,e2,e1+e2,e1−e2. Give each H column a disjoint pair of independent L columns. The four products span despite no shared L index.

For the Director's H and L, two legal schedules have identical marginal coverage and rank two.

| Continuations in order | Scalar signature of (x,u) | Row classes | Exact full-row identification |
|---|---|---:|---|
| 00,11 | (1,x(1−u)) | 2 | impossible |
| 01,10 | (1−u,x) | 4 | two scalar probes |
| 00,01,10,11 | (1,1−u,x,x(1−u)) | 4 | two scalar probes |

The antidiagonal preserves identification without preserving rank. It loses every success on row (0,1), while the diagonal preserves existential success everywhere. The diagonal single probe 11 with both *local* responses returned instead identifies everything by (x,1−u). This requires knowing the exact factor family. Projection only governs calls, not whether an unavailable input can be assigned zero. For a linear transformation of columns P, the analogous condition is injectivity on the original row span of the map r ↦ rP.

**Unknown local decisions.** With an accepting anchor in a product of finite choices, each nonanchor option is an independent Boolean atom. Each probe reports the conjunction of selected atoms. Exact identification of the whole unrestricted table is possible iff every single-atom deviation is legal. Compare the world where all atoms reject to one accepting only that atom. The former transcript forces every such query even adaptively. These probes suffice. With every local answer instead, optimal cost is a minimum legal cover of the atoms by the same unseen-bit argument. Without an anchor, even promising nonempty local accept sets does not permit omission of any tuple from the available domain. A singleton positive at its neighbor and the two-point box including the omitted tuple agree on every legal probe. An adaptive plan can omit probes on a particular path. This differs from determining just the restricted subtable. Compare [Bshouty et al. on membership and equivalence queries](https://www.cs.ox.ac.uk/people/paul.goldberg/papers/bggm-sicomp.pdf). The new synthesis is the contract-specific fixed product comparison for these reports.

## Evidence

Fresh Sol coupling_attack independently derived both signatures and the anchor criterion. Exact enumeration of the 16 selectors matched. All anchored and nonempty-only projections for 2×2, 2×3, 2×2×2 matched their feasibility criteria. Nonempty-only full-domain fixed versus adaptive optima were 4/4, 6/5 and 8/7. 394 generated scalar table entries. No native or timing claim. From F08-coupling run shasum -a 256 -c EVIDENCE.sha256 and python3.13 -B check.py | diff - results.txt with pipe failure propagation. Python 3.13.12, no random seed. Evidence manifest SHA-256 86cf8854a8e94100a0143eed339abdfbcfe1c2ba232795d6dd3544ef873dacb0. Source 576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a, base d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6.

Next ask how many units a system can certify when most proposals are good, a few interactions fail and the verifier can return a bounded number of separate reasons.
