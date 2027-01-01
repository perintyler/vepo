# How merging changes the price of side information

Keep OVERLAPS. Team A sends a deterministic function f of its induced ideal. Team B knows its own current state y and the joint state is valid. B must authorize every local toggle. Now require f(x union z) from f(x), f(z) and y whenever both sender states are compatible with y. Call this assisted union. Contrast a global operation that works on every pair of sender states using just their labels.

## The assisted optimum

Form one graph vertex per distinct PORTS union label K(x), namely the exterior requirements and selected outgoing cover endpoints. Each determines an interval F(x) of compatible receiver states by CHUNKS. Connect distinct vertices when their intervals intersect, **including equal intervals on distinct keys**.

**Theorem.** The chromatic number is exactly the assisted alphabet size.

Take two sender states with a common receiver state and equal labels. Their intervals must agree by OVERLAPS. Suppose an outgoing sender job p covered by receiver job q belongs to x and is absent from x'. Merge both with x' using their common y. This yields nested sender states x union x' and x' with the same label and the same difference on p.

The smaller joint ideal is contained in D, the largest ideal omitting p. Grow that ideal to D one job at a time in topological order. For a receiver addition, use it on both sides. It is valid on the larger side because all prerequisites are already present there. For a sender addition merge both sides with the new smaller sender projection. Both calls are legal with the current common y and preserve equality of labels. The larger joint state remains the union of the smaller one and the initial larger ideal. At the end every strict predecessor of q except p belongs to D by the cover condition. B can add q exactly on the larger side, a contradiction. Thus distinct adjacent keys require different labels, even if f uses information beyond K.

Conversely a color and y uniquely identify the key. Authorize from its interval and merge by union of the two keys followed by recoloring. No probability or trusted history beyond the current validity promise is needed.

## Unassisted global union

When f merges on all pairs without y, its classes are join congruence classes. Equal labels imply that both states and their union have the same label, and so do all intermediates on the two ascending paths to that union. Each one-job sender step along such a path admits a common completion. Take the exterior portion of the downward closure of the larger sender state. Removing the one newly added job preserves validity since that job is maximal there. By the previous theorem the keys agree along every step. Therefore f must recover the whole PORTS key even though the receiver knows its state. The key itself suffices.

An alternating chain with m sender jobs and m−1 intervening receiver jobs has m+1 distinct keys. The overlap graph is a path, so assisted union needs only two colors. A third model hides y but promises common compatibility. For m≥2 exactly three labels suffice there. Two colors must alternate along the path, making the same ordered color pair return different larger endpoints on consecutive edges. Color by level modulo three instead. Compatible levels are equal or consecutive and the cyclic successor is unambiguous. The induced partial rule need only work on promised pairs. It is not globally associative.

## Verification

Run python3.13 -B -m unittest test_warm. Across 1,098 assignments of two teams on forward-edge orders through four jobs, closed an independent distinguishing relation under common-receiver merges until stable. It matched key inequality on every overlapping pair. Tested 27,468 legal assisted unions and 42,405 receiver proposals.

On d6036f206787580a4b0f6d8548b43e1579589ecf use the bands in OVERLAPS. Each entry gives the global then assisted minimum alphabet.

| bands | even sender | odd sender |
| --- | ---: | ---: |
| 2 | 64 / 64 | 7 / 7 |
| 3 | 114 / 112 | 42 / 42 |
| 4 | 36 / 17 | 33 / 24 |
| 5 | 41 / 22 | 299 / 258 |
| 6 | 545 / 486 | 67 / 47 |
| 8 | 110 / 40 | 54 / 24 |

Every coloring had a matching checked clique. Grouping identical intervals for greedy clique construction needed no branching. At eight bands the even sender's authorization-only optimum was 16. Supporting assisted union costs another two fixed-width bits there. The blind common-compatibility problem remains open in general.

Sat Dec 19 23:45:44 UTC 2026 parent f417e819b5369eb06256fa74f2e0f0c2daa8c78c56e15bc32759f072cdbde069 new d2f92efbc5d831978beebb22cafc9ce2352f1adfd930b385c89abd29946668b4 op 3459. Clean CLI MCP 2bb27f6. Verified 538 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 556 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol warm_review checked monotone extension proof. Next blind merge with compatibility promise.

Evidence manifest SHA-256 cd08de8fb62b5446e0e3cb3db2e84b697b383a76dafe8f778ccadb595354722f.
