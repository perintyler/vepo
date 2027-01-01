# Separate semantic coverage from scheduling

Can an optimizer that uses the same mask for two different purposes exploit SYNCLABEL safely? For a DAG of weighted jobs the physical file mask determines exact support T for the ANCESTRAL observer. The scheduling mask only determines the partial order on each path. These unions need not agree from one path to another.

Sol adapter_review observed the simplest failure on parallel routes. The test uses a diamond, starting each arm with a one-file job on the same real file and ending with an empty job. Give the two initial jobs different labels. Taking the more expensive route's label union as target discards the cheaper feasible one, even though the orders agree on every route.

## Compilation

Validate the replacement masks against the original possible covers and existential incomparabilities. Remove arcs touching forbidden real files. Backwards from the sink compute union and intersection of support across remaining suffixes, ignoring unreachable children. At each vertex split by remaining obligations Q. Initially use T minus the guaranteed suffix files. On taking a job remove its real mask and the child's guaranteed files from Q. Discard a state if the possible future files cannot cover Q. The empty suffix guarantees nothing. A discarded guarantee must occur on the edge or still be guaranteed afterwards. Thus Q is exactly the uncovered portion of T modulo guarantees. The sink accepts precisely when all of T was covered. A deterministic update gives each admissible route a unique lift, and reading original vertices in reverse correspondence recovers a unique admissible route from any accepting lift. The number of states can still be exponential.

Put scheduling masks on lifted arcs, retaining real weights. Append a unique terminal arc of duration zero touching every scheduling label in the product, including labels on any dead branches. This forces the same scheduling union for every accepted route. It leaves work unchanged and can only be last in a chain, leaving span unchanged. Even a feasible empty route lifts to one terminal job. Equal transitive closures preserve weighted height for nonnegative durations because missing direct comparisons can be expanded through intermediate jobs without lowering weight. Hence the same optimizer and checker can operate on this compiled problem. This is a reduction between the previously tested support and scheduling interfaces, using the [max-plus job dynamics](https://repository.tudelft.nl/record/uuid%3A1add64d4-0dfc-4b5d-9db0-2d4be33dfeb3).

## Evidence

Run python3.13 -B -m unittest test_remap. Every feasible route and only those routes had unique lifts in 18,992 OPSPAN queries with 58,010 enumerated real paths. Under synthetic labels every returned optimum matched the brute oracle and the independent checker accepted every portfolio.

On d6036f206787580a4b0f6d8548b43e1579589ecf all variants gave 470 vertices after the source and 576 jobs, including the sentinel. All reproduced CONDITIONAL's eleven work-span pairs. All 33 decoded routes replayed with the predicted per-edge logical index work, weighted span, real union and final files. CUTCURVE verified the original eleven witnesses separately with each encoding.

| Scheduling labels | Search edges | Comparison allowance used | Peak row | Lookahead edges | Proof crossing reads | Proof curve entries |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 432 real | 2475 | 56162 | 66 | 638094 | 1431889 | 1379263 |
| 67 selected | 2475 | 56162 | 66 | 638094 | 1336328 | 1268247 |
| 19 synthetic | 4392 | 166688 | 90 | 1133100 | 509249 | 372153 |

Every proof expanded 14,129 edges and inspected 30,420 budget intervals. The 19-label mapping saved 922,640 crossing reads and 1,007,110 charged curve entries against the compiled identity. But search expanded 1,917 more edges. The uncompiled baseline took 2,464 search edges and 1,378,112 proof entries. The semantic solution sets agree while the approximations behave differently. These counts exclude preprocessing, mask width, per-lookup work, and seed discovery. They do not establish net runtime savings.

Next distinguish the effect of adding optional transitive comparisons from that of merely using fewer labels. A different representation may be optimal for each phase.

Sun Dec 20 02:32:49 UTC 2026 parent ceacf8967307fd5d5f27a926790cd88a1038c1a5cc25b2a7840f583e608fb4d4 new dce14676857399da447ce501d0ddf8f92eecf770761dca2fbff01775d0b5baf9 op 3535. Clean CLI MCP 2bb27f6. Verified 682 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 707 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol adapter_review verified the compilation and supplied a failure of reference label coverage. panel.py reads witnesses from 248-conditional/panel.txt. Next investigate representation-dependent lower bounds.

Evidence manifest SHA-256 f9afe492610e566320d504a9c70d642153e442f5879a1db3ecb71c97275f3686.
