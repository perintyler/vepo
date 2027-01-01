# From an upper book to a finite parent graph

Import EmitCheck and open Envelope, Envelope.AuditWalk and Envelope.EmitGraph. Use child-to-parent edges and the fixed ID order from RANGES.md. For one concrete example evaluate

    #eval EmitGraph.build [] [(1,0)] [0,1] (readBook [(0,[(0,0)]),(1,[(1,0),(0,1)])])

* Outer none rejects inclusion or the upper book. Some none certifies the reference class under deletion down to the supplied lower bound.
* Some (some p) supplies a list of (fresh ID, parent list) rows, distinct query inputs and an old target. Append edges p to either original list. On the upper graph the target wins. On the lower graph and every further deletion it loses. Both lists of inputs survive maxima reduction unchanged.
* To verify independently supplied augmented distance bundles use EmitGraph.replay es p bundle, where es is the original graph. It checks the interpreted sheets and consistency of repeated outer keys. None means invalid evidence. A valid result gives the Boolean target test on reduced inputs. For packets from build, diagnostic proves both answers under verification.

The compilation theorem connects a packet to a stable request under the allowed tie policies. Row count is bounded by twice the sum of twice the cutoff, two and the visible list length, plus twice the test word length for a nonempty test. It is independent of fresh ID offset. This does not bound bytes or runtime.

The printer pads beyond the reachable cut and every old edge source. Reusing numeric IDs without this guard can create a new walk from a fresh input through an unreachable old component. Under legal separated extensions, exact walk agreement from old visible and fresh starts holds iff all old edges leaving fresh vertices are already included in their parent lists. For overlapping names see matchesLaw.

    python3.13 -B research/lean/library.py check Envelope.EmitGraph.diagnostic
    python3.13 -B research/lean/emit_controls.py

The disposable native control builds the reference expansion in Vepo and verifies parent edges by ID. It evaluates the missing edge only in memory. Content-address allocation, extraction fidelity, physical execution order, Rust control flow and tie behavior on other inputs remain external.
