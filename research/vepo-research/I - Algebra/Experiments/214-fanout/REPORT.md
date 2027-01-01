# Broadcast is exactly solvable. Directed costs can diverge.

Take the add-only model in DELAYED. Allow each directed label to depend on the sender's ordered local completion history alone. A receiver uses its local history and incoming labels. Demand exact readiness on all legal prefixes with fresh labels and no false approval with stale labels. A broadcast is one sender event with any changed label. Concatenate outgoing labels if all recipients must receive the same payload. Count neither bits nor network routing. Initial labels are free.

## A common set of mandatory transmissions

For every receiver job j and each remote sender with a cover parent of j, grant its vote when all that sender's predecessors of j have finished. These static deadline votes are safe and fresh-exact by the cover argument. On every complete order they broadcast precisely at the steps at which **every correct protocol must broadcast**, even if causal labels can use arbitrary memory.

Suppose p is the last sender prerequisite of j. Follow a saturated chain from p to j, taking the first successor z. It belongs to another team, since p was last. Append to the actual pre-p prefix any missing strict prerequisites of z except p in topological order. This is legal because p is a cover parent of z. It adds no jobs of p's sender. Now p alone changes readiness of z. The receiver history and all other incoming labels stay unchanged. So the sender must update the channel to the owner of z on this very local step, also on the original schedule.

Equivalently mark the directed pairs (p, owner of z) whenever p covers from below and is last among its team's prerequisites of z. The marked events are exactly the broadcasts. A single broadcast serves up to k−1 recipients among k teams. Thus deadlines cost at most k−1 times any protocol's directed price, trace by trace.

## Which square-root bound survives?

Write N for job count. Per sender let h be the number of distinct mandatory broadcast events and q the number of teams owning a job with a direct cover from this sender. Its directed deadline cost is at most min(hq,N), since each target vote turns on only once. For static monotone labels every such channel changes at least once. The cover forces unequal labels somewhere, hence bottom and top must be different by monotonicity into a partial order. The same q bound applies to history-based mandatory positive votes. Against either comparator the per-sender denominator is at least max(h,q), giving factor at most √N. counts also uses the number of marked directed pairs to strengthen the denominator.

**Failure for general labels.** In hub(m,b) each of m sources owns x_i,a_i,y_i. A hub owns z requiring all x and w requiring all y. Each a_i requires z. Each of b receivers has one target requiring w and all x. Execute x, z, a, y, w, targets by groups. Each x is a direct target parent. Static monotone channels require mb source-to-target changes, plus 3m+b forced changes elsewhere. Deadlines attain this total.

Instead report x and y to the hub, z to sources and w and the conjunction of w and z to targets. A source tells targets x when both x and y have arrived unless a was already complete at that moment. Keep a sent fact forever. The target needs w and either the joint hub proof or all source facts. A missing source fact with w and all x complete implies a and therefore z. Stale facts are true. This costs just 3m+b on the given order and meets the marked lower bound. Even a static nonmonotone label suffices by reporting x exactly while both x and y are done and a is absent. For m=b=100 the comparison is 10,400 vs 400 with N=402. This refutes the original square-root prediction. The loss can be linear in k even for the best static monotone design against causal persistent facts.

## Even unrestricted static labels can be costly

Use replicated(n,r). A sender owns the n pairs of OBLIVIOUS. The relay owns z_i requiring y_i and an independent q. A gate team owns g requiring q. Each of r receiver teams owns n targets, target i requiring x_i, z_i and g. Use the OBLIVIOUS law then all z, q, g and targets in index order.

The expected optimum over arbitrary static messages is

    n + 1 + 2r + r(n+1)/2.

The first n changes are forced from sender to relay, one more from relay to gate. The gate must send to each receiver. The relay must send to each receiver at least once on this order. With all z and q, the relay cannot give the empty-state label, since q alone without z would otherwise permit approval using the stale empty label while all x,y,g are present. One change suffices by granting z_i only together with q. For each sender to receiver channel OBLIVIOUS applies with the receiver empty and fresh evidence of q,z_i,g. Its attaining rule works simultaneously on all channels.

The causal optimum replaces (n+1)/2 by 2 − 1/n. In each nonempty batch the sender must change its label to each receiver. For any i from that batch, compare the two sender histories at the block boundaries using the same receiver test with just q,z_i,g elsewhere. At the end exactness forces approval. At the beginning extend by y_i without x_i and use the old sender label. Safety forces denial. ONLINEVOTES attains one update per batch. Thus taking r=n gives an order √N ratio of expected totals, even allowing nonmonotone static labels. The matching general upper bound remains open. These prices concern the specified information boundary and include all channels.

## Validation

The small oracle directly checked when a completion changes another team's readiness holding fixed the sender prefix. It matched the marked pairs across 1,005 naturally ordered graph and ownership inputs through four jobs. It checked 19,490 incoming stale combinations. Weighted two-batch replay through n=r=4 used 30,078 job steps. At n=4 expected totals were 23 static and 20 causal. Checked 143 stale target combinations on the two-source hub including independently delayed bits. Run python3.13 -B -m unittest test_fanout.

On d6036f206787580a4b0f6d8548b43e1579589ecf, all 498,000 pending decisions matched. Each entry gives chronological / RESIDUALS. The separate static optima use DELAYED with one order known.

| teams | assignment | broadcasts | forced directed | static optimum | deadlines directed |
| ---: | --- | --- | --- | --- | --- |
| 2 | bands | 3/3 | 3/3 | 3/3 | 3/3 |
| 2 | random | 110/109 | 110/109 | 110/109 | 110/109 |
| 4 | bands | 11/12 | 11/12 | 12/12 | 12/12 |
| 4 | random | 175/169 | 189/185 | 195/193 | 198/195 |
| 8 | bands | 19/20 | 20/21 | 22/22 | 22/22 |
| 8 | random | 197/190 | 230/224 | 241/238 | 244/243 |
| 16 | bands | 36/37 | 37/39 | 44/45 | 45/46 |
| 16 | random | 214/210 | 259/256 | 264/264 | 266/266 |

The relay obstruction is weak on this history. Compare [Mittal and Garg on computation slicing](https://users.ece.utexas.edu/~garg/dist/dc-slicing04.pdf) for restricting the consistent cuts needed for global predicate detection. Here the observer is a local decision with delayed labels, and the quantity minimized is the number of sender steps visible to other teams.

Sun Dec 20 00:18:56 UTC 2026 parent 0c99da73489d1a3c0cda086ba87d904f7c5a7220852fd548379b43c77e49512e new 2ec02a83bccdd1445c5dd75161c354a05db06a1fbec62ecfd3f45a91775ee568 op 3472. Clean CLI MCP 2bb27f6. Verified 565 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 583 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol fanout_review confirmed broadcast and refuted the original unicast bound. Failed pilots retained. Next test if causality alone can force linear separation from unrestricted static maps.

Evidence manifest SHA-256 97f2dc74656b429e62762b5331caa367cf7f196a130ead7f6ef2729a77e17fc2.
