# Which grounding clauses preserve all positive caller requests?

From the repository root run

```sh
python3.13 -B research/possibility/source_subsets.py
python3.13 -B research/possibility/source_subsets.py --all --rank 41850
python3.13 -B -m unittest discover -s research/possibility -p test_law_index.py
```

Use the same local Vepo revisions and parser dependencies as [source repair](SOURCE_REPAIR.md). Both commands select the same theory. By default the zero-based rank addresses minimum-cardinality theories. With `--all` it addresses the full sufficient family. Use `--request` with one or more positive caller IDs to require their simultaneous presence. The JSON gives option clauses, cut and selection indices into that array, a mapping digest, source switch witness and audit. A selection must hit every cut. An infeasible request fails even on the reduced theory. Invalid IDs and out-of-range ranks give an invalid query. Resource exhaustion returns unknown on a guarded overflow. Keep all IDs bound to the corresponding mapping.

On 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b to d6036f206787580a4b0f6d8548b43e1579589ecf the lexical rules and seam guards stay fixed. Of 1137 additional grounding clauses, 49 occur in 34 minimal cuts. The number of sufficient selections is 152543250 × 2^1088. Exactly 640 use the minimum of 28 clauses. This counts theories. Realized source maps and caller requests have different multiplicities.

## Construction and proof

A caller selector implies its physical conjunction. The absence of a request leaves that caller unrestricted. Resolve the base and full formulas existentially onto requests. Both return forbidden edges with identical-link selectors folded by OR. Refine their group partitions together. Every request gained by removing some options contains a full forbidden edge with one caller per group that the base admits. This follows from downward closure. Conversely, any such edge admitted by a selection disproves sufficiency.

Batch up to 16 of these edges, retaining every choice of their individual callers. In each batch, condition each optional clause on its own selector and eliminate the physical variables. For each particular request, a projected clause excludes it exactly when its caller part is contained in the request and all the indicated options are enabled. Thus at least one of these option terms must be enabled. To disable them all requires omitting a hitting set of the terms. Keep the inclusion-minimal such cuts over all requests. A sufficient selection hits every cut. Restoring any member of one disabled minimal cut repairs the answer when everything else is enabled, so their union is the exact dependence set.

`LawIndex` factors the remaining choices by connected components of these cuts. It enumerates 238 local assignments on the pinned inputs. Independent local minima sum and all ties multiply. Pass one signed integer per option to `index.optimum(costs)`. The returned menu supports the same `count`, `select(rank)` and `rank(selected)` operations. Free options with negative cost are forced in, positive cost out and zero cost remain arbitrary. The 14 mixed batches use 38193 resolution pairs in addition to 108389 for both endpoint projections. Resource guards bound projection, request expansion, dualization and local states. One wide cut alone can exceed the local enumeration limit. The tests include that case.

## Source semantics

`index.lift(selected, model)` checks the reduced model, extends its positive labels greedily to a maximal full request and restores a physical witness by reversing elimination. Maximality makes the returned caller set exact when the input labels were already maximal. For a caller x and a single law requiring x, dropping that law preserves all positive requests but the empty active set can disappear on lifting.

The first minimum's reduced witness violates 277 omitted clauses. Lifting changes 143 physical bits while keeping all 500 active caller IDs. The command materializes and audits only the full witness, including reparsing the 128 attached files and independently checking direct providers and supported paths. This establishes the stated static observations. It supplies no compilation, runtime behavior or nearest-witness guarantee. No mixed source is executed.
