# Two-input functions suffice for a two-wave separation

Binary independent arbitrary DAG tables, positive per-vertex prices, all outputs required. The unrestricted deterministic two-wave optimum can beat every plan assigning each whole node to one wave. The threshold in maximum indegree is exactly two. Unary forests satisfy equality by F163 (sum over components, or round jointly). Four vertex layers suffice and three cannot by F167.

## A useful failed construction

Sol degree_two proved that two-input terminal jobs alone cannot give a separation in a common family. Suppose an intermediate table sees a selector x known after wave one and a single still-unknown bit y. Every terminal consumes a pair of intermediate outputs. If the two tables have k and l early entries in the selected slice then the terminal's possible inputs number at least 4−min(k,l) on replies chosen as the identity in y. These replies suffice simultaneously. Zero early entries on either table allow four pairs, one on the less-probed table allows at least three, and two on both allow two. Average over a uniform selector. Draw one common uniform threshold on [0,1] and advance each complete table exactly when its early fraction exceeds that threshold. Expected intermediate work matches the partial scheme and expected terminal savings are at least as great by concavity of minimum. This comparison keeps x and y timing fixed.

Adding one three-input terminal breaks this. Use root x and y(x) costing eight, then F(x,y),G(x,y) at price two per entry and unit-price sinks (F,G) and (y,F,G). Root costs one. When y is pending, the four fixed relay plans all cost 29. Advance one complementary y slice on each relay for both x. Then the first sink has three possible inputs, the second four. The overall cost is 28. check.py enumerates all 256 probe masks and selected replies and verifies both optima with y pending. One early y probe can miss, giving a lower bound of 1+16+8+2+2=29 on that branch. If y is fully advanced, let q count the early relay requests over all four (x,y) inputs. Choose an input hit at h≤floor(q/4) relays. Both sinks still require at least 2^{2−h} entries apiece, and the relays require q+2−h. The total is at least 1+16+2(q+2−h)+2·2^{2−h}≥29. Sinks can always move to the last batch. This finishes the global comparison.

## Binary construction

Use eleven vertices. One unit-price root x feeds y(x) and z(x), both priced at 48. Three unit-price intermediate functions are F(x,y), P(y,z), Q(y,z). The five terminal jobs and prices are

| Inputs | Price per query |
|---|---:|
| P,Q | 3 |
| P,z and Q,z | 1 each |
| P,F and Q,F | 2 each |

One advance request at y or z already lets the adversary force 144 spent on those two vertices by choosing x to miss that request. Move x earlier and all terminal jobs later without loss. Since y,z can both take any value at final dispatch, every entry of P and Q is necessary. Advance both in full at no extra price.

Fix the realized x. Let k be the number of F entries probed early on this slice. The exact worst terminal bill is 36,34,34 for k=0,1,2 respectively. For k=0 all five jobs can see every pair, using P=y and Q=y plus z modulo two. For k≥1 attaining more than 34 would require four distinct (P,Q) pairs because that job costs three per query. Thus P,Q are distinct balanced partitions of the four (y,z) inputs up to complement. They must include either the y partition or the z partition since there is only one other balanced partition. Using the z partition loses two from the corresponding job with z. Using the y partition loses at least two from the job with F because at one y the F value is fixed. The upper bound 34 is attained by using P=z and Q=y plus z modulo two and giving F the identity on all probed y values. Completions on unqueried entries can vary separately when determining required inputs.

The baseline is 1+96+8+2=107 before the terminal jobs and any F entries outside the selected slice. If a,b are the numbers of advance F entries for the two x values, the remaining worst bill is

    max(b+V(a), a+V(b)),    V=(36,34,34).

This has minimum 35 at a=b=1. The fixed possibilities a=b=0 and a=b=2 both cost 36. Thus 142 versus 143. The gains come from conflicting demands on what the already evaluated P and Q tables can reveal simultaneously. More observations on F stop helping as soon as a different pair becomes the limiting one.

## Relation and evidence

The proof uses the small-alphabet partition constraints from [combination networks](https://arxiv.org/abs/1901.01058) and the possible-input interpretation of F166. It prices partial evaluations of entries beyond the realized inputs, related to the distinction between thrifty and unrestricted computation in [tree evaluation](https://arxiv.org/abs/1005.2642).

Run python3.13 -B check.py and game.py. The second enumeration considers all 256 P,Q tables for each k with identity F on the probed rows. Its matching upper bound for all F replies follows analytically above. Count 20736+6144 tuple checks. The second candidate was recorded before testing in advance.md. No Slot changes. Inference costs unknown. Saved 7f9aaf7aa856df152396b632665f0168e6460c5502efb3f738a980afb74d8737, base d6036f206787580a4b0f6d8548b43e1579589ecf. Final EVIDENCE.sha256 digest 0412794b7f2413215e56588e83271d239bc3df0461d4af5d22a89e365f145773.

Next test the role of the price assumption. Can equal-price probes on binary two-input DAGs create the same effect?
