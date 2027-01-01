# A lower bound on every job start

OPSPAN's suffix upper bounds failed to reduce the weighted ancestry search enough. Instead precompute the earliest possible start of each job conservatively across all filtered routes that contain it.

## Abstract pass

At a vertex keep one nonnegative lower bound per file on its most recent finish time, absent entries zero. Initially all zero. Across an edge take the maximum over its touched files, including zero for an empty footprint. This is the job's start floor. Add duration and overwrite all touched entries with that finish bound. At joins take componentwise minima over all incoming vectors. Ignore unreachable predecessors. The transfer is monotone, so induction over the DAG proves a lower bound on each reached path. Coordinates attaining their minima on different paths can lose precision. This combines elementary lower-bound propagation with the [max-plus synchronization recurrence](https://repository.tudelft.nl/record/uuid%3A1add64d4-0dfc-4b5d-9db0-2d4be33dfeb3).

For each potential future edge e, store its maximum prior finish A(e) only when above the precomputed floor F(e). Implicitly this represents max(A(e), F(e)). On taking e, its true start is at least F(e), so the representation gives exactly the right start. Updating a later overlapping job by taking the maximum with e's finish commutes with clipping at its own floor. Nonoverlapping jobs remain unchanged. Componentwise comparison of clipped entries, together with current makespan, edit work and coverage obligations, therefore gives safe dominance. Without the optional OPSPAN trim this even preserves each individual start.

With the extra trim enabled, an erased entry may later be restored only to its floor. Such a value lies between zero and the discarded entry whenever trimming an above-floor value. The suffix-chain proof still applies for the makespan. More explicitly, unroll the clipped recurrence. It adds a term for each fixed floor followed by a continuation chain. Those terms are independent of the initial profile, so dropping a profile term already bounded by the retained height is safe.

## Evidence and limit

Run python3.13 -B -m unittest test_floors. Both variants matched the same 18,992 queries and 58,010 enumerated paths as OPSPAN. Trimmed search visited 70,759 transitions compared with 71,255 previously, a modest change. An isolated three-edge chain tests complete erasure with exact restoration.

On d6036f206787580a4b0f6d8548b43e1579589ecf **both variants capped** on the same comparison allowance. The controls replicated the 6,318 first-parent operations, 5,758 and 5,790 operations on the unit-objective witnesses, and 3,635 operations after full plan fusion. This rejects the forecast that global floors alone would close the weighted gap. Global minima lose correlations precisely where alternative histories meet. A stronger test would condition the start bound on the particular prefix being compared.

Sun Dec 20 02:09:24 UTC 2026 parent 98ec994af5e98ab5621dbb86f35c8eb3f6bacab4a541909ee04c33a96b45d666 new 51ba9c3051c18886cb0eacb49a304ff57c88cf8d5e6305e57b5df56915bf6684 op 3524. Clean CLI MCP 2bb27f6. Verified 664 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 687 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol floors_review confirmed clipping and advised conditional bounds. Both Git variants capped. Next conditional dominance.

Evidence manifest SHA-256 fd14c9c98f78c549900280debd8afdb18fe177c5463832dd5ca5d575f034918a.
