# Independent challenge to diamonds150

2026-12-19T18:37:37Z. Inference cost unknown.

Treat the request menu as all binary strings of length h, with h positive. A string chooses one of two gates per layer. Each query gives the first stopping gate and its record, or the shared terminal record. Assume stable independent gate availability, and that every singleton answer is determined by this result and the request name. Count logical acquisitions from this menu. The layer count excludes the terminal and any known-present root.

## Unrestricted adaptivity and a fixed suite

The common-order theorem gives minimax h+1. Each reachable layer before the first layer with two stops contributes at most one visible stop. If layer j has two stops, the count is at most j+1 and the terminal is hidden. If no such layer exists, there are at most h visible stops and one terminal. The assignment with exactly one passing gate per layer attains h+1. Each failed gate has a demanded witness and must itself be reached by some query. Changing an unreached failed gate to passing leaves all query observations fixed and changes that witness's answer. The terminal likewise needs a visit if its record or availability is unknown.

On the same one-passing-gate assignments, any chosen name can be the unique route to the terminal. A fixed suite omitting that name cannot distinguish two terminal outcomes. Thus exactly 2^h queries are needed in the worst case. This lower bound assumes acquisitions must be named singleton requests. Independently fetching known object identities or acquiring a whole tree in one operation changes the menu. The all-present assignment supplies a low-benefit control. The two complementary names certify all gates and reach the shared terminal, using a fixed suite of two.

## Fixed rounds

For 1 ≤ r ≤ h, the optimal worst-case logical query count with r rounds of simultaneous requests is Θ(r·2^(h/r)) with universal constants. The bound concerns choices that cannot depend on replies within their round.

For the upper bound, partition the layers into r consecutive blocks with sizes differing by at most one. In each round, send all block prefixes after one established passing prefix, using an arbitrary common suffix. Every reachable gate in that block is tested because there is a block prefix following the earlier passing gates and then selecting it. If a layer has no passing gate, downstream answers are already determined. Otherwise, use one surviving block prefix to continue. The last block includes a terminal visit whenever the terminal is reachable. The cost is at most r·2^ceil(h/r).

For the lower bound, maintain a committed prefix that has exactly one passing gate per layer, leaving the remaining layers and terminal unobserved. If q requests in a round extend the committed prefix, look at their next b = floor(log₂ q)+1 bits. If b fits in the remaining depth, choose an absent b-bit prefix and commit it, with exactly one passing gate per new layer. Every request stops within the committed layers. For q = 0 the round costs no depth. If b exceeds the remaining depth, choose any completion and reply honestly. A correct protocol must reach such a round, since the terminal can have two different outcomes while unobserved. On that execution the sum of these b values exceeds h, so h < r + Σ log₂(q_i+1) ≤ r + r·log₂(1+Q/r), where Q counts all requests, including those that do not extend the prefix. The independent h+1 lower bound handles h/r ≤ 2. For h/r ≥ 2 this inequality alone gives Q > r·2^(h/r)/4. Consequently any fixed number of rounds still requires exponentially many queries in h.

## Output and native controls

With 2^h explicitly materialized singleton answers, output alone requires Ω(2^h) records. If each record serializes its full h-component name over constant-length components, it requires Ω(h·2^h) name bytes. Two full orderings can reuse the same records but still need Ω(2^h) emitted references per ordering if materialized separately. A compressed answer with a lazy enumerator changes the output contract. The query gap can reduce backend work even when emission dominates end-to-end cost.

For a native comparison, hold replica readiness and acquisition menu fixed and compare two cold runs with the same missing-object assignment. Report bytes and logical names separately from physical reads. If the backend supplies a physical object's status without a named traversal, or errors lose the identity needed for projection, the singleton theorem by itself predicts neither count. Check common-order projections for both requested output orders independently of the query-count measurements.
