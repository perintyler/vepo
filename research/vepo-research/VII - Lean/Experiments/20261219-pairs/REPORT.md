# A sharp square grid for two visible IDs

2026-12-19. Round 2 Algebra, finite implementation and evidence, release SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Checked release again before evaluation.

## Result and proof

For integer distance profiles in [0,D]² compare positive multiplicities p,q ≤ D+1. Equality of (score, winning ID) or absence there is equivalent to equality at every positive pair. Every profile that ever wins wins somewhere in that square. The side length is best possible for unrestricted profiles when D≥1 and unit DAGs when D≥2. This concerns using every point of a square. It gives no claim about the minimum number of chosen or adaptive probes. In the released distance-three example the sufficient square shrinks from 36 mixed multiplicity pairs to 16.

Grid.lean chooses a representative for **one** distinguished profile (u,v). Every relevant lower slope constraint has numerator at most v and denominator at most D−u. The upper constraints in reciprocal coordinates use u and D−v. Maximize each admissible lower ratio below or equal to the original slope or its reciprocal, including the default 0/1. Add the two vectors after undoing the reciprocal. The numerator is at most v+(D−v)+1. The denominator is at most u+(D−u)+1. Cross multiplication proves that weak advantages stay weak and strict advantages stay strict on both sides. No floating point or adjacent-fraction assumption.

Profiles.lean converts these inequalities to full lexical comparisons in witness. support preserves any winning profile. For equality, fix any profile of M. Find a grid witness preserving every advantage it has over any profile of L. If L covers M on the grid, some L profile beats or ties this M profile at that witness. It must also do so at the original weights. Apply this to each candidate and in both directions. Mutual domination preserves the optimum, including absence. finiteGrid handles arbitrary lists and repeated IDs. Unlike simultaneous order sampling, the representative can vary by candidate.

Sharp.lean proves the matching lower bound. For D≥2 take (2,0) with ID 0 and add (1,D) with ID 1. Throughout the D-square, 2p ≤ p+Dq, and ID 0 wins ties. At (D+1,1) the new line strictly wins. sharpOne handles D=1 by opposing zero profiles. That example only applies to abstract profiles. In a DAG with global unit shortest-distance bound 1, comparable inputs select the downstream ancestor and incomparable inputs have only (1,1) common profiles. One sample suffices in that special case.

CheckGrid.lean implements check and selected with proofs check_exact and selected_exact. The Boolean includes lexical tie winners. The caller supplies the bound. No automatic certification of the input metadata. The simple two-way scan takes O((D+1)²(1+|L|+|M|+|L||M|)) elementary comparisons and bookkeeping. Arithmetic bit cost is additional. The examples printed false, true, true for sharp comparison, hidden winner selection and the previous sliding tie.

Pair.lean gives the missing interface step. Models requires every supplied profile be feasible for both inputs with a common destination and every actual pair of paths be covered by a profile at that destination no more expensive in either coordinate. Minimum-length columns are enough, even if longer paths also exist. bridge converts sums to line evaluations with repetitions. pairPure treats homogeneous words separately by self wins. decideHistory identifies the executable answer with full substitutability for two distinct inputs, both Models proofs, both box bounds, a common lexical cut B and the unit diagonal laws. D bounds profile coordinates. B bounds old labels. The executable does not extract these premises from a store.

## Evidence and challenges

For a unit DAG take a→w→b, b→c₁→…→c_(D−1)→z, a→z and w→each c. Rank b before z. Delete only b→c₁ for the comparison graph. Before deletion every interior profile (2,i) is strictly dominated by b=(2,0), and z=(1,D). Afterwards only b is common. The shortcuts keep all finite shortest lengths ≤D. This realization is mathematical and executed, separate from the Lean profile lower bound. pairs.py checked D from 2 through 32, 12,524 pairs, including an actual abstract continuation exposing each missed score. It also tested 38,400 mixed words over 64 ordered four-vertex DAGs with six exposed pairs. Comparing the 4-square and 10-square gave identical classes and selected ID sets. This cross-check is bounded. No fresh native DAG preimage claim. The implementation fixture remains the one from 20261219-history, with BFS reconstructed IDs. No production two-interface checker exists here to compare with the Lean algorithm.

An independent Sol critic suggested interpolation and the same D+1 bound. The implemented proof uses one-sided domination. Another fresh Sol reviewer audited types, checked the global DAG bound, and isolated the D=1 distinction. Costs unknown. A first lower-bound idea used opposite zero profiles that cannot coexist in a DAG. Initial Lean drafts needed corrections to substitution names, negated Boolean rewrites and list-count simplification. All exported dependency prints use only propext, Classical.choice and Quot.sound on clean replay. [Mediants](https://webhomes.maths.ed.ac.uk/~v1ranick/fareyproject.pdf#page=8) and [linear coverage sets](https://ijcai.org/proceedings/2015/642) are established tools. The refinement is the bounded candidate-specific witness and its integration with the released substitution theorem. No absolute novelty claim.

## Replay

Owner ~/repos/vepo, Slot 29, vfr-1219-lean. Base d6036f206787580a4b0f6d8548b43e1579589ecf. Parent 5736011d5c2e67fe0a23cf8eac2789602af89a3e7f92ada5733ba9382ea16ef0. Saved 89948867f997afea3258f3c4e5ce90cd65efd6885d0fb67fa57b7ab5af1198d0. All 25 research paths verified at this ID by bytes and nonexecutable mode. Same CLI and MCP clean 2bb27f6 and pinned Lean 4.37.1 as first report. Python 3.13 deterministic. Only formatting ran under the scoped gate, inherited lockfile warning. From the assigned Slot

    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-pairs/EVIDENCE.sha256"
    PROOF_ROOT="$PWD/research/lean/Proofs" bash research/lean/replay.sh Envelope Probe Observer Grid Profiles Sharp CheckGrid Pair
    python3.13 -B research/lean/pairs.py
    CHECK_CHANGED_FILES="$(vepo ls 89948867f997afea3258f3c4e5ce90cd65efd6885d0fb67fa57b7ab5af1198d0 research/lean)" vepo check

Next question. What replaces individual path separation when successful payloads share complete keys but acquisition errors are per path?
