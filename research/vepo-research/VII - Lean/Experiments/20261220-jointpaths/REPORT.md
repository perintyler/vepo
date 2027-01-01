# Joint history, literal continuation and failure receipts

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea. Round 1 verified 20 December 2026. Possibility SHA-256 a6eec7c889c22574a5e2ef28dc5648ec2924b5790cae9b446c67637bf0295a13, manifest 8fe8c959bff60849e7d81a5e87cf5d982161a94e87eff41a27ce6dac81d98a4a.

Round 2 Foundations F05 final falsifier joins the history example underlying Algebra with the literal lower bound from Possibility, and Computation's separation of acquisition from reuse. This is a joint replay of released predictions with an additional tagged decoder calculation. The rational factor method extends the columnwise products in [Sidiropoulos and Bro (2000), Lemma 1](https://www.researchgate.net/profile/Rasmus-Bro/publication/239533454_On_the_Uniqueness_of_Multilinear_Decomposition_of_N-way_arrays/links/64535fd7809a53502148243f/On-the-Uniqueness-of-Multilinear-Decomposition-of-N-way-arrays.pdf) using groupstatus. No Rust correctness theorem, benchmark or atomic snapshot claim. Costs unknown.

## Machine checked

Shared.Replay.run uses a Boolean comparison value fixed by the chosen ancestry and the unchanged-side rule for these operands. Ancestor recovers Vepo.answer. Render concatenates two zero blocks of length zero or one, and ok accepts a one marker and no double zero. Product connects this to Controls.verdict. Independent and coupled characterize exact row identity with all queries and with the two continuation bits forced equal, respectively. In row and query order 00,01,10,11 the full rows are 1100,1000,1111,1010. Compare proves rational ranks four and two.

For all four queries the indicators of all three tagged outcomes require eight features with one availability bit per query and five with one shared availability bit. Complete observations take 42 and five distinct values respectively. ReceiptLaw and exhaustive cover the domain of the enumeration. ExactRows reduces the deduplication in the kernel. Availability here is a function of the query. Duplicate separately handles two possibly different statuses at the same input. Copying the earlier answer is correct iff the statuses agree. The Sol auditor distinguished the two different synchronization rules and the limits of the one-coordinate surrogate. A Luna hand check misread failure as disagreement with truth and suggested 46. Its interpretation was rejected by the specified semantics, independent enumeration and the proof.

## Disposable correspondence

joint_paths_control.py builds a temporary repository. Two independent writes A and B set marker to one. C descends from A and reverts to zero. Composing A,C returns C. Composing B,C returns one with both parents. The CLI records output IDs and conflict counts. Full and reduced comparison IDs in controls.log are computed independently by breadth-first traversal of the stored parent graph. The compose command does not expose those comparison IDs. Full pairs select A and the common root respectively. The reduced A,C query has one maximal input and no comparison.

Four literal files materialize the two optional zeros surrounded by ones. Reading marker and using grep for 00 on the selected file agrees with Lean in all 16 cells. The joint conjunction runs in the harness. Every repeated-read case acquires marker twice at a fixed immutable ID. The wrapper independently suppresses either result after successful acquisition. Both attempts are eager. Duplicating the earlier outcome fails for eight of sixteen supplied schedules across four paths. A real read of an absent path fails separately. As the challenger noted, a changed path cannot demonstrate two outcomes on an identical native request. The test records 103 subprocess calls, input order, marker values, graph-derived comparisons, native grep hits and wrapper refusals. It does not show native data loss, exercise internal caching, or enumerate production histories.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3514 from 31f2311f699c61b04bf0f1f48cda6cb713b558873bed69e98ee5783987cbfb16 to ed55d60f6e958efeaa4e53e552cc2b83fb39d030581fc1041823106ffea565f9. Sync and all 1140 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 980 modules, 4,297 theorems. Dependencies overlap, propext 4,070, Classical.choice 3,699, Quot.sound 3,871, 222 axiom-free. Both controls ran in the shared log.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-jointpaths/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/joint_paths_control.py
    CHECK_CHANGED_FILES="$(vepo ls ed55d60f6e958efeaa4e53e552cc2b83fb39d030581fc1041823106ffea565f9 research/lean)" vepo check

Next test which redundant masks add rank when local spaces differ.
