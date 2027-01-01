# Exact depth of feedback for hidden groups

Saved 75e23c92be777760b3809a72eb6ceb60c49315fac8a200a86299fd1968a28f4d, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 0f9dba6a1386089fb9e5d8ec21509f8569f16a0d68ede1b476aed2009061859b.

Uniformly place m>0 disjoint groups of h≥2 vertices among hm+z vertices. Querying a vertex reveals its group or that it is isolated. Winning requires actually querying every group member with budget hm+r, 0≤r<z. F626 supplies the pair case in its audit regime. For larger h this is an abstract information model. The [semi-adaptive literature](https://proceedings.mlr.press/v134/esfandiari21a.html) studies approximate guarantees under adaptive submodularity. Here a complementary objective has an exact depth law.

Let g(a)=a−ceil(a/h). The least parallel batches attaining fully sequential success is one plus the iterations of g to reach zero from m. Thus for matching errors it is floor(log2 m)+2. Neither spare budget nor isolate count changes this equality threshold until the whole population can be bought.

## Proof

In any viable state let a be the number of unexplored groups, t the allowed remaining misses. All unseen positions outside revealed groups are exchangeable. Reserve the price of all known members. A serial simulation can follow a batch policy in fixed within-batch order, skipping known members, stopping exploration upon finding the final group or incurring one too many misses. Buy pending members if viable. This wins on every batch win and realizes sequential optimum by symmetry.

While a>0, an exact policy must never probe more than a+t fresh unknowns in a batch on a reachable viable history. Otherwise with positive probability the first a unknowns expose distinct groups and the next t+1 are isolated. This batch loses, the simulator wins. There are always more than t remaining isolates. Pointwise domination prevents offsetting this loss. Randomization only averages fixed policies.

Conversely take a+t fresh unknowns. A batch exceeding the miss allowance cannot also expose all remaining groups, hence the serial simulation loses there too. On any viable outcome the batch sees at least a group members, exposing at least ceil(a/h) distinct groups. Repeat and buy pending members in a final batch. Costs fit because known members are always reserved. This gives the bound.

Against any safe batch of b unknowns, return min(b,t) isolates, packing the other b−min(b,t) observations into as few groups as possible. This positive-probability branch leaves at least g(a) unexplored groups and always admits a sequential win by hitting groups next. At the final possible discovery step, either multiple groups remain before the step, forcing some still unseen after it, or the single remaining group can expose at most one member, leaving cleanup. Sol independently gave the same proof.

## Independent finite optimization

Python3.13.12 -B -P offline.py. Given more than one batch, enumerate all possible fresh sizes b and outcomes with s isolates and d groups seen. The occupancy count is C(z,s) C(m,d) times the coefficient of x^(b−s) in ((1+x)^h−1)^d. With one batch left use the chance that every hidden member fits. Counts use exact fractions, with pending members reserved throughout.

Across 240 cases h=2..4, m=1..8, z=1..4, r=0..z−1 the predicted depth equals sequential success and one fewer round strictly loses. The maximal safe exploration size is suboptimal for two batches in 188 cases. For h=2,m=3,z=1,r=0 it wins 12/35 versus 13/35 from probing four. 1007190 inclusive units. Inference unknown. Next derive relative efficiency before exact equality.
