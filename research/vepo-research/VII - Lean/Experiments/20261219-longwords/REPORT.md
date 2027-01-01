# A linear number of vertices can require exponentially many operands

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Exact threshold

For every d ≥ 2 there are two unit-edge acyclic histories on 4d+1 available vertex IDs with d incomparable visible inputs and maximum finite distance three from the interface. Their shortest distinguishing request has exactly **2^d − 1 operands**. Even arbitrarily many legal fresh vertices cannot shorten it. An old request using input i exactly 2^i times suffices. This is an arity bound with repetitions. The count vector has a much shorter encoding.

More generally, for any natural K the threshold of the constructed pair is the sum of (K+1)^i for 0 ≤ i < d. The distance cap is K+2. Both models observe the ordered maximal list, raw winner and winner after maximal reduction. All names can be shared. The special sink becomes isolated in one graph. Legal new edges may enter old history only at visible inputs.

## Lean map and proof

Envelope.Length.SameTo quantifies over every legal separated extension and every visible or fresh word up to the length bound. BoundedHistory.sufficesTo shows that a visible reach table and the exact old optimal pairs at lengths two through m suffice. Each fresh route is projected at its first visible entry and uses the same number of operands. A fresh candidate has the same routes on both sides. Reduction cannot increase word length. BoundedLaw.boundedLaw proves the reverse for m ≥ 2 and bounded old IDs. One unary child detects a visible reach discrepancy and the score threshold probe preserves arity. No UnitRows assumption is needed for that equivalence under Envelope.Path.

In LongTable there are d inputs, d rival sinks numbered d through 2d−1 and one last sink 2d, the special. All inputs reach themselves at zero and no other input. The special costs K+1 everywhere. Rival j costs one from i<j, K+2 from j, and K+1 from i>j. Removing the special preserves all visible reach. LongPrice.difference computes its advantage over each rival, accounting for the fact that the rival wins a tie. With multiplicities n_i, the special wins precisely if

    n_j ≥ 1 + K (n_0 + ... + n_(j−1))   for every j.

The j=0 inequality says n_0 ≥ 1. These inequalities force every input to occur, so a diagonal entry cannot compete. ForcedCounts.forcedSize bounds each partial sum by induction. seed attains equality throughout. level proves the closed form for the new occurrence count, including K=0 without division. LongLaw.shape, tight, sharp and three prove the exact winner and substitution statements for the compressed rows. This strengthens the first draft's predecessor-only construction to all previous coordinates.

PrivateChains gives input i a chain of K+1 private nodes, with level zero denoting i. Edges run from level zero to higher-index rivals, level K to the special if retained and to lower-index rivals, and level K+1 to rival i. ranked certifies acyclicity and all incident IDs below 2d+1+d(K+1). LongWalk.paths enumerates exactly the directed walks from visible inputs, including the length-zero walk. PrivateLoss.ceiling gives the cap, attained at each input's own rival. The extra chain nodes can be common only on words repeating a single source, where self beats them. trim and pure remove those nodes from the old comparison without changing exact outcomes. LongGraph.graphLaw, concrete and exponential prove the general threshold, the old witness and the distance-three case in the actual unit-edge model. The count is linear in vertices at fixed K. The graph may have quadratic edge count.

## Independent review and evidence

A fresh Sol derived the same lower inequalities by projecting paths and explained why private interiors do not help. It suggested direct access to a hidden target would break the argument. Its repeated-single-child example overlooks the child's zero self cost. The relevant caveat is the shared interface. The proof does not admit direct access to hidden IDs. Another Sol confirmed the checked scope in three read-only commands, including the fact that arbitrary extensions need not themselves supply new distinguishing inputs. Inference costs unknown.

[Alon and Vũ, Anti-Hadamard matrices](https://web.math.princeton.edu/~nalon/PDFS/av1.pdf) develop much stronger large-weight phenomena for small-coefficient systems and threshold gates. The simple triangular recurrence here yields an exact lower and upper witness in the ranked history model, including extension and reduction stability. No general extremal optimality or priority claim. The preceding verified upper bound remains much larger.

long_control.py independently computed shortest paths on the unit DAGs and checked 10,082 count vectors across six parameter choices and seven fresh extensions. Bare thresholds were 2, 5, 3, 7, 13 and 15. Giving the special priority at ties lets a four-operand word win in the d=3, K=1 case, illustrating the rank condition.

long_fixture.py recreates the three-input profiles on a disposable Vepo repository. It sorts four actual sink IDs and assigns the last one the special role. Extra private ancestry above the sinks and a shared Git root are present. Queries are compared after aligning the three source IDs by their roles, since native Deltas change with ancestry. BFS on stored parents checked all 1,089 words of lengths two through six in both versions. The seven-input multiplicities (1,2,4) gave rival 0 at cost 15 versus the special at 14. The reduced winner remained rival 2 at five. The three draft reruns and saved execution produced clean CLI results for both versions. This verifies the distance and rank behavior on the extracted graph. The CLI does not expose all abstract outcomes and this is no proof of Rust refinement.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. Clean CLI and MCP 2bb27f6. Guarded op 3240 from 42350a376fec2a4ba4e8bf62006f0f9736302f2d332c1da4346de5487acd2b70 to 5ef8f4773c4d96ace2ed1738d17489a66903add851f8d81f6e7fa561a21b366e. Sync and 396 files verified by path, bytes, mode and full ID. Usage review found no recurring Vepo failure. Configured formatting passed with host lock advisory. No Rust tests selected.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-longwords/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/long_control.py
    python3.13 -B research/lean/long_fixture.py
    CHECK_CHANGED_FILES="$(vepo ls 5ef8f4773c4d96ace2ed1738d17489a66903add851f8d81f6e7fa561a21b366e research/lean)" vepo check

Next ask whether maximum distance two permits an exact quadratic cutoff, then examine general small-coefficient systems at distance three.

Pinned Lean 4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36), Std. Clean audit checked 1,678 theorems in 328 modules. 105 axiom free, others within propext, Classical.choice and Quot.sound.
