# A last-step criterion for diagnostic feedback

Round 10 Possibility, SHA-256 1f7720d6670b894fbfb2a70becc53f6795510c1716fec07e7fec5f2299513363. Manifest 92dc3ef1facc56d2c6a0a318cf8fdf80b9e5780e64acffadcc8d62e9bbe802ea. The released stable-color shift holds. Request-dependent diagnostics can require **two** extra calls. There is an exact test for when one suffices, even if enlarged requests change their failure messages.

## Model and law

Diagnostic.Signal maps the query mask and the entire persistent dead mask to a color. This signal is read only on failure. All requested values or a single color are returned. The empty dead mask is the healthy world. Query is a reply-dependent decision tree, trace the transcript. Values are independent by key, arbitrary and stable, in any nonempty alphabet with at least two alternatives. Multiple paths may have the same key. ExactD requires agreement on the entire mask and every live label for any two equal transcripts. No partial labels, label-dependent errors, new failures, timing information or request restrictions besides those stated.

DiagnosticTree.complete reduces transcript recovery to Pay. Fix an assignment of labels, tracking the set of paths acquired so far. A label unaccounted for can be varied on its key, while a policy that only uses successful acquisitions and failed colors suffices to compile a correct tree. Every failure retains just its bucket. The compiler is existential.

DiagnosticCut.Find identifies damaged states alone, branching on success versus each color. Ready has the same recursion, with one additional demand. At the end of the all-success route any remaining damaged world must already have every live key covered by the acquired paths. No such demand is placed on a route with a failure. For nonempty damaged masks and the directional key condition below, DiagnosticLaw.exactCondition gives

    acquisition with absence in t+1 calls  iff  Ready at depth t.

After a failure the healthy world is excluded. Save one live-set query for the damaged leaf. On the all-success route a final all-path request will succeed for the healthy state. A damaged state must fail, so its labels must already be covered. This explains why only one branch has an additional obligation. Delay.delay adds at most one test to any identification policy to make it Ready. Thus if the optimal identification depth is t the full cost is t+1 or t+2. Query permits empty requests as padding. NonemptyQueries.cleanCompile removes those on a nonempty path type, and StableLaw.noEmpty does the same for identification.

StableLaw.stableLaw matches the released nonempty-request contract for independent paths, a nonempty path type, pairwise incomparable damaged states and at least two such states. Policy.distinctKeys identifies the order condition. StableLaw.oneProbe says that one damaged identification call works precisely when one may delete at most one mask and leave distinct colors. This yields the two-call test without counting a finite palette.

## How much stability is needed

LocalShift.universal gives an exact criterion for the shift to hold at every positive identification depth on every subfamily. Check only whether each subfamily identifiable in one test is Ready in one test from an empty acquisition history. This is Local. Necessity uses the same subfamily quantifier, not just one initial problem. For sufficiency reuse the identification plan until the final test. Only a residual all-success bucket needs the local test. Previously acquired labels can help. The property does not assert that the same probe is suitable for both objectives.

A sufficient condition Refines allows colors to change. When a request succeeds in some candidate, enlarging it to that candidate's full live set must keep originally distinct failures distinct on the other candidates that already failed. Then one can enlarge the one-step test isolating a single success. No enlargement is needed when all fail. Stable colors trivially meet this condition. [Klonowski, Kowalski and Pająk](https://arxiv.org/abs/2112.01340) study feedback about tested intersections. Our signal may inspect the whole world, and there is a separate value acquisition obligation. No priority claim.

## Sharp counterexample

In Fading, paths 0,1,2 can individually fail and path 3 is always live. Only the request {0,1} distinguishes a failure at 0 from a failure at 1. It identifies all damaged worlds in one call because failure at 2 gives success. No other request can separate three worlds in one call. But success at {0,1} does not acquire path 3. Adding it to the probe merges the two failure colors. Fading.sharp proves acquisition impossible in two calls and possible in three. The two failure values are represented as truth values in Prop. Delay.twoWorlds proves a pair of candidates satisfying the directional condition can always be made Ready in one call. Three damaged worlds are therefore minimal for this penalty. No minimal path-count claim.

## Directional key condition and fixed schedules

Hard requires that for each ordered pair of distinct candidates, the paths live in both cannot cover all the first candidate's live keys. Earlier Gap implies Hard. The converse fails when two paths with the same key are live in opposite worlds. Personal.hardStrict checks that example. A draft overlooked the need for a representative live in both worlds, which motivated this refinement.

Personal.truncationLaw proves Hard necessary and sufficient for truncation on **all** subfamilies, all prior acquisitions safe in every remaining world, and all call budgets. To see necessity take the paid candidate and the other candidate alone, with their common live paths already acquired. A last call can acquire the other world's remaining keys and distinguish the pair. If the other live set is contained in the first one's, both are already paid and the roles reverse. With Hard, neither candidate could finish after a last failure, while two successes cannot distinguish them on fixed values. This is a residual theorem, not a necessity claim at the initial empty acquired set.

For fixed schedules, StaticColors.staticLaw proves that coverage alone suffices when the common live paths cannot pay **both** worlds. fixedCriterion detects the necessity of that condition already on subfamilies with one fixed query. If both can be paid, request their common live set and the responses can be identical. With identity keys, ordinary supplies the condition for any family. Consequently no deterministic failure color can improve fixed recovery there, even one depending on the request.

## Controls and replay

The deterministic solver uses bit masks and separate recursions for damaged identification, Ready and direct acquisition including no loss. It reproduces all 203 stable partitions of two groups of three. Of 31 two-color partitions, 25 require three calls and six require four. The four-path example gives depths (1,2,3), against (1,1,2) under stable colors or after removing path 3. No native Vepo error-channel assumption. A fresh Sol challenge confirmed the all-success obstruction and warned that requiring merely two incomparable members is insufficient. A separate Sol reviewed quantifiers and the alias caveats. Its empty-test concern is handled by the additional nonempty compilation and identification results. Unknown inference costs.

Owner ~/repos/vepo, Slot 29, base d6036f206787580a4b0f6d8548b43e1579589ecf, clean CLI and MCP 2bb27f6. Guarded op 3141 on vfr-1219-lean from fa388296c30505a44f9040e0d462e0aea7c85d28acc3748cae203e41f9a1699f to 7f89b70aa8740dd1b3c686fbafd463ec510eb8ee8244c7a23a7b03f5d4cef345. Saved path, byte and mode checks on all 118 files. Scoped check selects cargo fmt, with inherited host lock warning and no Rust tests.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 10
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-diagnostic/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/diagnostic_control.py
    CHECK_CHANGED_FILES="$(vepo ls 7f89b70aa8740dd1b3c686fbafd463ec510eb8ee8244c7a23a7b03f5d4cef345 research/lean)" vepo check

Pinned Lean 4.37.1 replay audited 87 modules and 529 named theorems. 57 axiom-free. Overlapping counts propext 472, Quot.sound 437 and Classical.choice 414. The core diagnostic results use these three standard axioms. hardStrict uses none. Next test the Round 10 Algebra pending-row completion criterion for all input multiplicities. Public Round 13 verified.
