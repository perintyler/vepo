# Exactly how much extension can reveal one more edge of depth?

19 December 2026. Round 2 Algebra, SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Applies to the extension and rank model used in the preceding fixed-graph result.

## Sharp answer

Fix D≥2. Give the two visible leaves ranks 0 and 1. Their private, disjoint-interior unit paths lead to the common hidden root of rank 2. In one history both lengths are D−1. In the other both lengths are D. The least fresh-vertex budget for distinguishing the two by the Round 2 observer is **D+1**. This counts all new vertices, including disconnected and unqueried ones. The lower bound permits arbitrarily long query words, repetitions, arbitrary parent counts and interleaved fresh ranks.

Consequently no constant budget depending on just the number of visible labels suffices. For two visible labels the preceding universal construction needs D+5 fresh vertices when original inputs may also be queried. Thus across this class the sufficient and necessary bounds differ by at most four, even though the lower example only asks to separate one pair. The universal construction has an arity-independent graph budget. It places no finite enumeration bound on the set of all words.

## Argument and Lean map

Use namespace Envelope.Arms with d=D−1. Work first with rows listing the two tips and the shared root alone. All paths to candidates other than the root have identical costs at the two depths. Feasibility of every target and hence all directed reachability bits are unchanged.

ArmLength.countPath removes each fresh source from an available list as its path advances down the topological order. With at most D fresh vertices, the cost to any reachable nonroot candidate is at most D from a fresh input and zero from an old visible input. A fresh target has strict upper bound D. Reaching the root costs at least D from a fresh input and at least D−1 from an old input. Therefore any common nonroot candidate defeats the root. On a tie it must be an old leaf which ranks earlier. This includes fresh-only components disconnected from the old rows. ShallowBlind.unchanged and blind give all winner predicates and maxima on both words, including absence. They do not give score equality. A score oracle would already distinguish the bare two-tip query.

LongRoute.ramp appends a path of length D+1 to leaf 0. Give its top one additional edge to leaf 1. Use leaf 0 once followed by D copies of the top. Only leaf 0 and the old root are competitive. The former costs D(D+1) in both histories. The latter costs D(D+1)−1 at the shallow depth and D(D+1)+D at the deep depth. Both comparisons are strict. DepthSwitch.switch and threshold give the upper witness and the iff for compressed rows. In case of one fewer repetition the shallow costs tie and leaf 0 wins.

UnitArms.Edge, dag and path define actual unit arms on a bounded set of incident IDs and prove their acyclicity and exact walks from visible vertices. The active old counts by construction are 2D−1 and 2D+1, with unused rank gaps. PrivateArms.pure shows that a common private vertex can be replaced by its own visible leaf with no increase and an earlier rank. All old winners and optimum scores survive compression. The earlier substitution theorem lifts that result through every legal extension. PrivateArms.sharp proves the same budget for the full unit histories. No minimum is asserted for extensions restricted to a fixed arity or only a reduced comparison.

## Controls and review

A fresh Sol critic independently found the unrestricted construction. Its proposed reduced construction attached both arms to every source, which would make leaf 1 a common competitor. An alternative tie-order suggestion also omitted the anchor cost. These variants are excluded here. A separate fresh Sol type audit confirmed the active vertex counts, rank convention, strict witness and separation scope. Costs unknown.

depth_control.py imports the preceding independent BFS control's topological distance implementation. All 26,560 multiset comparisons on two- and three-input words and every forward extension of two or three fresh vertices in the respective small cases agreed below threshold. The exact switch passed for d from 1 through 25. Removing a repetition hid it at every tested depth.

arm_fixture.py uses two disposable native repositories with d=1 and d=2. The stored edges gave the predicted root at cost five and tip at cost six by independent BFS. Stable maximal reduction dropped the ancestor and duplicate, leaving one top ID. Actual CLI composition fast-forwarded to that ID in both orders on both fixtures. The ID roles are aligned structurally across repositories. This tests the raw versus reduced distinction without requiring content-address control or claiming that native composition exposes the raw winning ID.

[Gavoille et al., Distance labeling in graphs](https://www.wisdom.weizmann.ac.il/~ranraz/publications/Plabeling.pdf) give bounds for computing distances from labels. Here the tested resource is the number of added vertices needed to expose depth through a ranked winner, even with unbounded input multiplicities. No statement about the bit length of a representation or priority follows.

## Replay

Slot 29 vfr-1219-lean, owner ~/repos/vepo, Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean CLI/MCP 2bb27f6. Guarded op 3205 from 42d3e7bd588ae4bf72b66075c770b32e86bcd883c637916f211e68952cec1b3f to 0a5582dca1ab32fc7c7b48896246a3c0e3d27b474bde5004883323ac3ca9852e. Sync and verification of 270 paths by revision, bytes and mode. Configured cargo fmt passed with inherited host lock advisory. No Rust tests selected. No recurring Vepo failure in usage review.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-depth/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/depth_control.py
    python3.13 -B research/lean/arm_fixture.py
    CHECK_CHANGED_FILES="$(vepo ls 0a5582dca1ab32fc7c7b48896246a3c0e3d27b474bde5004883323ac3ca9852e research/lean)" vepo check

Next test the precise extra cost of removing repeated and comparable query inputs.

Pinned Lean 4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36), Std. Clean audit checked 1,190 theorems in 221 modules. 94 axiom free, others within propext, Classical.choice and Quot.sound.
