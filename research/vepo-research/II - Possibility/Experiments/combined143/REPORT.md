# An automatic migration optimizer over sixteen Vepo revision pairs

Private c9ab49c6815d1520402d184f59ef91b68f58f78c2a3af75c8e7a839b2c75d195 on 5259ab43cbabd393fcb8037434956961109f518c4e2f6922202ac5fd3cb3ecd9, Git d6036f206787580a4b0f6d8548b43e1579589ecf. Guarded op 3279, six files. Named Slot checkpoint, op log, MCP and CLI full-ID reads and disk comparisons for all six with mode 600. Clean CLI 2bb27f6 and MCP telemetry aligned with main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c. PR73 stayed at 525bb7d41dd6ce97710304d7ec1aea943620d320. No publication.

We can now automatically synthesize a provably optimal file import order for all sixteen development pairs without supplied orders or peak hints. Thirteen use shared core proofs and three use individual changes. The model imports each differing Rust file under crates exactly once. Count spelling observations missing both endpoint caches at each prefix, minimize peak then cumulative count. The implementation and limitations are in ORDER_PORTFOLIO.md. Source feasibility remains outside this objective.

A [generalized core](https://arxiv.org/abs/cs/0202039) search maintains direct forced counts by updating a row when it loses its last old member other than the proposed last file. Use disjoint bridge pairs for the chosen core. For loose bounds compile simultaneous reward thresholds on either side of a chosen pivot. Compared with adjacent141's [ordered diagram product](https://www.cs.tufts.edu/comp/150FP/archive/randall-bryant/bdds.pdf), one mask of surviving rewards plus two thresholds suffices. Each reward bit has flags indicating whether it is relevant before and after. On checker replay, enumerate every predecessor meeting both thresholds and require equality of their maximum to the claimed peak. Every order crosses one such edge or exceeds the peak. Drop global neutral files, minimize unrestricted totals on both sides via engine138's ordered blocks and require a full witness attaining both bounds. Sol combined143 proved any root touching a global neutral digit has both masks equal to that singleton and suggested a two-file mutation test. Verified that case.

|Pair|Peak|Total|Insertion peak / total|Proof|Search table states|Replay table states|
|---|---:|---:|---|---|---:|---:|
|126|71|428|71 / 443|pivot|138|66|
|144|422|3211|422 / 3242|core|16526|1148|
|192|73|495|73 / 504|pivot|502|262|
|222|31|108|32 / 109|pivot|156|116|
|240|73|570|73 / 581|core|335460|9040|

The eleven unlisted cases tied repeated insertion. Baselines from total136 start at certified peak plans and transfer139 from backward greedy. Results are retrospective. For 198, 4394 local table states exceed all 4096 subsets. On 021, 4788 states suffice for 151 files along with 14.3M score scans. Across all cases 442116 search table states vs 21770 for replay. Pivot compilation 5953 keys vs 608. Total score scans 25908640 vs 3517484, excluding separate projection, peak and observer work in summary.log. Every pass included 1315 parsed projections with 228 recovery flags and 14753 roots, counting repetitions. No claims about binding, builds or runtime.

Tiny permutation comparison against seed 13801 of engine138 closed 98/108 versus 38, with all accepted optima exact and all ten intervals containing truth. Wide stars, cliques and competing side minima limit applicability. 111 direct Python tests passed. Scoped configured check on six paths passed formatting only with host lockfile warning. Earlier unscoped nested lease errors remain separate. Fresh Vepo 126 synthesis and replay matched cached output. First statistics aggregation failed on a parser string, summary.py limits aggregation to additive integer fields.

From Slot run bash "$E/replay.sh" with E set to combined143 optionally passing the four caches in obligations11, search14, history118, transfer139 order. Exact Git controls in order_pairs.json. CPython 3.13.12. Stages exercised separately, wrapper syntax checked. Evidence 58c3f8f7ea1d46a00aa75e44d2268ddaa032377fcb396bce2aeab3df03cb9776. Next measure the mismatch between unconstrained migration and source integrity along the entire path.
