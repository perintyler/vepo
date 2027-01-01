# Full abstraction of finite parallel decision profiles

Fix r≥1. A task is a finite deterministic decision table with local unit probes and a designated accepting row. The observer is the complete achievable (worst work, designated work) tradeoff in at most r parallel batches. A continuation conjoins any independent finite tasks. Promise domains are allowed. Rejection ends the task. Only current and earlier batches count, including all probes chosen simultaneously with a rejecting answer.

**Theorem.** Two tasks have the same observations under every continuation exactly when their reduced POOLED profiles agree. More strongly, any missing coordinatewise domination has a separating finite context using only binary queries. Thus Pareto reduction gives a canonical representative of this contextual quotient. Its product is Pareto addition. The claim is about validation costs, with no identification of distinct software outputs or input domains under arbitrary shared queries.

Use separate(left,right) on two fixed-round profile sets. The result identifies a direction of distinction, an unmatched vector, and a succinct finite context with both budgets. Evaluation of a Gate takes a function from local bit identifiers to bits. Give different gates disjoint namespaces. The key promise is implemented in allowed. The designated assignment is all zero. The tables can be extremely large. No exhaustive enumeration of the general context is needed.

## Exposing a rectangle

Write the selected vector as v₁,…,vᵣ₋₁,e, with the implementation repeating e at the end. A profile point records cumulative work through each round plus the largest remaining minimax cost from the current answers, assuming only earlier designated answers. The final round records total designated cost. For r=1 the empty context suffices. For r>1 construct one independent gate per t=1,…,r−1. Aim to observe whether any profile lies coordinatewise below the selected point.

Each gate has K_t key bits. If all are zero, acceptance is promised. Otherwise the data are unrestricted. Output is even parity of K_t+1 pad bits and the result of a complete address tree. Write s=r−t. The tree has s−1 levels reading b-bit addresses, one per visited node, followed by a leaf bit. Separate nodes use disjoint variables. Encode every logical tree bit by the parity of e+1 fresh physical bits. Direct evaluation costs

    D_t = K_t + 1 + (e+1)((s−1)b+1)

in s rounds. This construction draws on the [adaptivity hierarchy via pointer queries](https://arxiv.org/abs/1702.05678) and the [multilinear degree method](https://web.vu.lt/mif/s.jukna/boolean/Nisan-Szegedy.pdf). Sol padding293 independently checked the fallback and timing arguments with a related multiple-copy construction.

Take K₁ = 2 max(v,e)+1. Set K_(t+1) = D_t + v_t − v_(t+1) whenever another gate is needed. Telescoping shows every K exceeds every selected coordinate. Choose b so 2^b exceeds H = K₁ + v₁ + sum D_i. This terminates since H grows only linearly in b for fixed vector. Set designated budget J = sum K_i + e. At each t<r the construction guarantees

    H − v_t = sum_{i≤t} K_i + sum_{i≥t} D_i.

For sufficiency, on the designated path query each entire key in its assigned round and make no other gate probes. Earlier rounds can price each untouched gate by D_i because sufficient rounds remain for direct evaluation on deviation. In its assigned round charge K_i+D_i. Later it costs K_i. POOLED therefore admits the combined plan at (H,J) if the base vector fits.

## Why no other scheduling evades the prices

1. On the designated transcript, a gate with incomplete key requires at least D_t data probes. Otherwise the observed bits must already certify even parity when an untested key bit is set. This requires all pad bits. For the addressed output every logical bit used to restrict a possible path requires all its shares. At a logical address with k unknown bits every one of 2^k reachable children must be certified. Inductively the minimum number of fully read logical bits is at least b−k + 2^k((s−2)b+1) ≥ (s−1)b+1 for s≥2, starting at one leaf. Each gate thus requires at least K_t and incomplete costs more than K_t+e. Hence all keys finish and at most e data probes occur across the entire designated path.

2. No gate can finish late. In its actual last key batch u>t, answer one remaining key bit nonzero. Up through that batch the data probes can return their designated answers, freeing every logical tree bit since at most e shares total have been fixed. Hold all other tasks accepting. With fewer than s batches remaining and fewer than 2^b probes, a deterministic strategy fails. At each address choose a child untouched by the new batch and answer the address consistently. Earlier designated partial assignments still leave every logical bit free. An unobserved leaf can flip the answer. This also covers s=1 with no batches left.

3. Before the first early completion, all gates i≥t are unfinished entering round t. Each must contribute at least D_i in data costs, including earlier data probes, to its own round-t profile coordinate. Indeed fix a remaining key bit nonzero. After q≤e earlier data answers the unrestricted fallback still has real polynomial degree at least D_i−q. At the logical level an address tree has a maximum-degree monomial using every address bit on one path and its leaf. The leaf occurs on only that path. Composing with disjoint nonconstant parity encodings after restriction keeps a monomial of the summed degrees, since all address bits are still free. Including pad parity loses at most one degree per fixed bit. Degree lower bounds even sequential probes. The current batch's key queries are additional charges. These bounds add by POOLED, including simultaneous adverse answers. Earlier keys through t have all been paid by step 2. Any additional completed future key costs more than v_t, exceeding H. Thus no such early completion exists.

4. Apply the same price lower bound at every round. The projected local transcript of the original task must meet all v_t and use at most e designated probes. This proves necessity. Equal Pareto sets suffice by composition. For unequal sets some point in one is not dominated by any point in the other, yielding the promised distinction.

## Smaller three-round test and evidence

For (a,b,e), take K=a+1, N=K+1+e, a promised K-bit key for even parity of N bits, and OR of 1+K+b−a bits designated first true. The OR contributes (1+K+b−a,1,1). The parity gate has profiles (N,N,N), (N,N+K,K), (N+K,K,K). Indeed fewer than N designated probes require finishing the key by round two, since a final unresolved bit forces all parity probes simultaneously. If finished in round one pay K+N there. If finished in round two pay K+N there. Direct evaluation, early and delayed certificates attain all three. Budgets N+K+1+b and K+1+e force the delayed option, testing the box exactly.

Run python3.13 -B -m unittest test_expose. Three small literal parity tables reproduced the predicted profiles. There were 43,200 box comparisons on abstract point sets, 3,072 small address-tree evaluations including restricted degree checks and 1,000 symbolic price checks across two through eleven rounds. The proof allows promises. Next ask whether unrestricted total Boolean contexts suffice.

Sun Dec 20 05:07:14 UTC 2026 parent 55c950b6fe578ad5d54759a72378978bd67b13ed32f03ec28ce77e9ffd6f73c8 new d5a885a7fdde764e8417db4eb360743f7d1fcd0dc8acbd37df86259005ca99e1 op 3596. Clean CLI MCP 2bb27f6. Verified 802 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 803 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol padding293 challenged gate deadlines. Next remove promises.

Evidence manifest SHA-256 b370a6c53e325fa911726359a232346d0abc334fbb94aa8605930e290fb5f828.
