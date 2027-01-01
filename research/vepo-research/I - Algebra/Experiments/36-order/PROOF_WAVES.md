# Ordered batches of ancestry proofs

Run `python3.13 -B research/delta-algebra/test_proof_waves.py -v`. The research API uses row_hint.py and its observer, including arbitrary tie positions for newly named vertices. Each query supplies two distinct integer tip IDs and positive multiplicities. Parent rows come from a single trusted, immutable, readable finite DAG. Provider exceptions propagate. No agreement about attempted reads, failures at unopened rows, time or other effects is implied.

    from proof_waves import Proposal, verify_batch
    from row_hint import encode

    graph = {3: (2,), 2: (1,), 1: ()}
    tips = (3, 2)
    request = (tips, (1, 1))
    p = Proposal(encode(tips, {3: (2,)}), frozenset({3}))
    batch = verify_batch([request, request], [p, p], graph.__getitem__, capacity=1)
    assert batch.fetches == 1 and len(batch.answers) == 2

## Capacity model

A wave is a contiguous nonempty block of the input query order. All distinct rows needed for its proofs must fit simultaneously. A row is fetched at most once, hence it must also stay resident between uses. The capacity unit is one retained parent row regardless of length. The count excludes metadata, answers, bitsets and temporary verifier allocations. This receiver executes synchronously, retaining each wave's rows until every proof in the block has been checked. No concurrency or latency claim.

For each row mark its first and last use. A block needs precisely the intervals intersecting it. Each such row either has an actual use inside or must remain cached across the block. Hence feasibility is inherited by subblocks. Take the longest feasible prefix. Trimming any optimal partition at this boundary leaves a feasible suffix partition with at least one fewer block. Induction proves minimal wave count for the supplied order and sets.

`compile_waves(sets, capacity)` accepts a sequence of row sets. It computes first and last counts and scans once. Extending a wave adds only rows first used there. At a cut, subtract all rows whose last use has passed. The returned intervals are half-open. A singleton overflow including carried rows makes the schedule infeasible. Expected work is linear in queries plus incidences under constant expected map operations. Explicitly listing every retained set can take longer.

`verify_batch` accepts one Proposal of frame bytes and a frozen row set per trusted query. Metadata guides scheduling only. Each actual request starts at tips or follows a returned parent and must be in the proposed set. The per-query proof uses only its own rows even if more are available. All proposed rows must be requested, and the ordinary receiver independently derives each answer. Rejection or infeasibility returns None. Reads already issued before rejection still cost work. Bound input size separately. Caller controls the trusted query list and callback. This prototype does not replace a native Vepo gate.
