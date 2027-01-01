# Duplicates can change a native conflict decision

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1. Verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Why keep the raw comparison?

In a disposable Vepo repository the two-input request [anchor,far] conflicted. Appending two more occurrences of the **same anchor ID** gave a clean merge with marker 2. The ordered maximal list, reduced winner and set of stored parents were unchanged. Both original input orders gave this switch. Thus caching conflict or rendered marker by just maximal inputs is unsound on this fixture. Whether a change should be made to composition semantics remains a separate decision. No implementation edits.

In a second history the raw winner also switched, this time by repeating far, and composition stayed clean. There is no general implication from a changed raw winner to a changed payload.

## Machine-checked threshold

Fix any relation of attainable natural lengths and any word w of n≥2 inputs with a winner b. Only append members of w. For each jointly reachable rival c take its total of shortest lengths minus b's total, adding one if b precedes c on ties. Call this positive value the deficit. For each input x on which c is strictly closer than b, take the positive difference of their distances as the saving.

* The first possible change is the least ceiling of deficit divided by saving across these pairs. An empty set means permanent stability. The winner is stable exactly when its distance at **every** input is minimal among the common candidates.
* A change within k extra inputs is possible exactly when k copies of a single original input suffice. This includes k=0. A rival can defeat b without itself becoming the winner.
* If all common shortest lengths are in [L,D], a possible change can be achieved by (n−1)(D−L) copies. This is sharp for every n≥2 and L<D. Incomparable unit inputs allow L=1.
* Appending these copies leaves the exact stable maximal list unchanged, including its order.

ShortestRows in Envelope.Copies gives a shortest-distance specification for the relational Sum and Best semantics. dist defaults to zero on unreachable pairs and is used for decisions only after proving reach. eligible preserves the common set and sameMax handles first occurrences and reach. Neither DAG nor finite support of the candidate set is needed. The existential choice of shortest lengths is noncomputable.

DuplicateCost.changed establishes that loss of b here selects a different winner. defeats keeps the extra tie unit. For any fixed rival, aggregate bounds its advantage by the extra length times the largest single saving. DuplicateLaw.concentrate spends the full allowance on that operand. threshold and first prove the quota law with natural division, and stable gives both directions including the empty case. CopyCeiling.shortfall removes one coordinate saving at least one and charges each remaining coordinate at most D−L. reducedCeiling uses the zero-length identity axiom and incomparability. No minimum spacing above one is assumed.

SharpRows and SharpCeiling attain equality on n distinct incomparable inputs. Two common columns cost L+1 versus L on the first row, then L versus D elsewhere. The earlier ID is the incumbent. With positive L these are unit rows with diagonal self entries. The formal witnesses are relations. Independent tests build actual disjoint-interior unit chains at L=1. The L=0 construction does not satisfy the zero-length identity axiom.

## Failed strengthenings and review

A fresh Sol challenger independently derived the quota and provided the three-profile counterexample in Prescribed.lean. On inputs 3 and 4 the columns are (1,5), (3,3), (6,1) in ascending rank. Word [3,4,4] selects column 2. Appending [3,4] gives totals 17,15,15 and selects 1. Lean verifies that no number of repetitions of either symbol alone can select 1. The conclusion concerns changing the winner, with no prescribed replacement. A separate fresh Sol type audit confirmed the arity, finiteness, tie and sharpness scopes. Inference costs unknown.

duplicate_control.py checked 21,870 appends across 729 three-column tables with all entries 0..2, two original words and budgets through four. It checked 144 unit DAGs at threshold and one below. A previously absent operand can remove a candidate entirely. A singleton has no comparison and a duplicate can create one. Both are executable controls outside the theorem.

[Hemaspaandra, Hemaspaandra and Rothe](https://cdn.aaai.org/AAAI/2005/AAAI05-016.pdf) study how adding voters can prevent a particular candidate from winning, distinguishing that objective from electing a particular replacement. Here the scoring rule is additive on shortest distances with lexical ties, the existing coordinates can be repeated without limit and the ordered maximal list must be retained. No complexity or priority claim.

## Correspondence and limits

duplicate_fixture.py builds the preceding two-arm pair example at depths one and two with an anchor pointing to a, and a far port at distance four from a and one from the other tip. The raw root cost is (2+k)(depth+1) after k duplicates. The cost of a is 5+k when duplicating anchor and 5+4k when duplicating far. Only those two candidates compete. Independently reconstructed BFS from stored parents verified both answers and order. One duplicate can give a tie, tested against actual ID order. Two duplicates give strict differences. All 32 requests including controls passed on clean CLI 2bb27f6, with marker 0 on conflict and marker 2 when clean. Disposable IDs may differ on replay.

At the saved revision, crates/vepo-core/src/store.rs lines 1492–1589 use stable reduction before find_lca_id and retain all resolved input IDs for parent construction. crates/vepo-direct/src/lib.rs lines 3166–3353 pass the original inputs to repair, which can return early or perform a fresh comparison with the full list. That distinction is consistent with the observed asymmetry. No branch tracing, source-to-binary identity or Rust verification is claimed. The Slot Git base differs from the CLI build.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. Clean CLI and MCP 2bb27f6. Guarded op 3213 from d13b5b04b0d381c94ce83c63ce4a81b6be37699df19a7ba152974819f0f5228d to c4c6d05a1c93195749632ad235aef7da58bdd5fa632e1b4d154d02e24e5694da. Sync and 300 files verified by path, full revision, bytes and mode. Configured cargo fmt passed with host lock advisory. No Rust tests selected. Usage review found no recurring Vepo failure.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-repetitions/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/duplicate_control.py
    python3.13 -B research/lean/duplicate_fixture.py
    CHECK_CHANGED_FILES="$(vepo ls c4c6d05a1c93195749632ad235aef7da58bdd5fa632e1b4d154d02e24e5694da research/lean)" vepo check

Next test exact cache validity for all requests sharing a maximal list, including additional distinct ancestors.

Pinned Lean 4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36), Std. Clean audit checked 1,297 theorems in 245 modules. 94 axiom free, others within propext, Classical.choice and Quot.sound.
