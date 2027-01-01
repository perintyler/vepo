# A schedule optimal on every stable binary snapshot

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Clean installed 2bb27f6 binary b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6. Same guarded binary graph as exceptions153. A position is one revision on one named path. Any private base failure, root outage or failed namespace validation overrides the entire row. If validation passes, every directory gate on its edited word is readable. Direct traversal of a requested word can still stop at another missing directory. After passing all levels it needs the shared original, followed by either a private edit result or the common original report. Preserve separate witnesses for direct and namespace error contexts, even for a single underlying object.

## Instance theorem

Let F count overridden rows, L live rows. If L=0 the exact cost is F. Otherwise K is the number of missing binary choices over all layers. Every one can be reached using known passing choices from a live row. Require all singleton reports and arbitrary ordered projections. Treat distinct stopping contexts as opaque, including original loss, direct failures, successful payloads and private CAS diagnostics. The exact per-snapshot optimum is

* original present, F+K+P+I where P counts private edited terminals on live rows and I indicates at least one accessible unedited terminal,
* original missing, F+max(L,K+1).

Every required stopping payload needs a witness. Every row needs a probe since an independent private gate could otherwise fail without changing the transcript. This gives both lower bounds. The model rules out deducing an independent report by guessing a diagnostic template. It also excludes historical gate evidence. These limits matter for transferring the result to other storage APIs.

Probe fresh rows first. At each level choose the opposite of the queried row's edited choice unless that opposite already has a known direct failure. In that case use the edited choice. A row override supplies its own private answer. Conditional on the row being live, its edited choices all pass, so this probes every choice still unresolved after its namespace evidence. A direct directory failure must be new. Keep using fresh rows, then reuse a live one if necessary. The first traversal reaching the original settles every remaining directory. This adapts [first-failure feedback](https://homepages.iitb.ac.in/~niranj/papers/Cascaded_group_testing.pdf) to the simultaneous namespace certificate.

If the original is missing the K+1 live observations to date have used different rows until exhaustion. Probe each untouched row once. If present, acquire outstanding private results on their edited words, stopping each disabled row at its override. The first visit to the original was either through a common name, or through an edit because all its opposites were absent. In the latter case with one edit per row the edited word was the unique surviving name and every live row edits it. No common payload is missing. Even a private CAS failure witnesses the original lookup.

Sol independently proved the generalization when each live row certifies the union of all its edited choices, each has at least one edit, and private payloads remain independent. Probe an uncovered choice at every layer with just one certified option, avoiding earlier failures. Complete outstanding private edits and probe a common word if necessary. A first terminal encounter always pays for one required record. This extension is a theorem in that model, pending the native multi-edit test.

## Live measurements

Two serial private fixtures, 67 snapshots each. All 13668 destination outcomes per run matched native across two client methods, plus one rotating cold vector per epoch. Cases include simultaneous absent originals, subtrees, disabled commits and private CAS faults, and all restorations. audit.py independently derived the lower bound from distinct original report identities or errors on live rows and the actual gate masks. All 67 snapshots hit the bound in both runs. Both schedules for the opposite method agreed. The alternate strategy improved 21 cases and tied the rest. Of 31 saved positions, 17 came from the 13 cases with missing original.

| policy | positions | calls | sent | received | parses |
|---|---:|---:|---:|---:|---:|
| native singleton vectors |12864|2144|954080|3285082|7|
| joint edit-first |500|500|55000|164416|7|
| joint opposite |469|469|51590|153254|7|

The opposite planner made 314 selection passes vs 142, including different scans. Each complementary choice examines h levels. Compiled receipts were 79266 bytes plus 1741 layout and 173390 tape bytes. Canonical expanded reports were 3811350. No warm parse reduction or timing claim. No improvement on fully intact input. Classifying an unexpected error or changing storage during acquisition falls outside this tested contract.

Python 3.13.12. Run python3.13 -B run.py "$OUT/new" "$(which vepo)" "$L" "$OUT/payload1.json" twice using new private roots, distinct outputs and bind61 helper L. Run audit.py payload1.json payload2.json. Each run used 107 direct launches, 3314 requests, 40521 submitted positions including controls and 185 byte-verified withdrawals and restorations. Full base and edited identities are in test1.txt and test2.txt and each payload's metadata. Next stress multiple independent edits and determine which property fails beyond binary branching.
Evidence manifest SHA-256 d75dc32a5237d4f60d05c66e3218f0e47417f38743b1798441723473ad492a88.
