# Parity search for a singleton supplying most disputed leaves

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same hidden scanner and proof requirements as virtual221. A conditional sharp result. Suppose that whenever OPT=3 with three templates, one template has a single row D. For the other two templates call their first divergent invocation the fork. Let K count other rows whose actual proof would disclose an A/B assignment at D's putative fork. Require that D supplies the actual fork leaf for at least a fraction

    (K+2)/(K+5)

of the other rows. Under this promise the optimal worst expected ratio is N/4+O(√N), with lower bound (N+2)/4 from pools223. For the singleton promise alone the argument below leaves a gap for smaller fractions. This is an observation-dependent selection rule as in [active learning](https://arxiv.org/pdf/1003.3967), here using alternating witness ranks and no stochastic independence of labels.

## Procedure

Use direct218's pilot and other branches. With two templates already in the independent pilot consider a fresh permutation. Process in order. Each reached row contributes its A/B fork disclosures from its assigned template and public bytes, whether paid or inferred. Use only earlier reached rows as witnesses. Give a new row ordinary payment exactly when the number of distinct external witnesses assigning it is even, including zero. On odd counts use the common assignment. Contradictions trigger recovery. Reintroduce pilot rows at their own ranks. As soon as every row is assigned, try a predicted cover up to three and recover on failure. Failure or contradiction permits immediate ordinary recovery in the original order. On seeing the third template restart in that order with the observed third row's actual disclosures. Assume that it is the singleton, so every other row is A/B. Skip rows directly assigned or inferred by sound A/B propagation. Once assignments are complete, buy a computed minimum cover up to three if needed. Always check complete actual proof closure, falling back to ordinary scan. Never pay twice.

The pilot hits the designated singleton with probability h/N, responsible for at most h expected extra work even if the assumption fails there. More than three optimal owners need no guarantee except cost N. With three owners and just two templates, all labels are assigned by the last optimal rank since inference is sound, for expected cost at most 3(N+1)/4 plus extras.

## Two optimal owners

Fix a nonowner target with k≥1 external witnesses including its owner. Its rank within these k+1 rows is uniform. All inferences are sound. Payment occurs with probability at most (floor(k/2)+1)/(k+1). For odd k this is half. For even k the excess over half is 1/(2(k+1)). When the target is last among the k witnesses, itself and the other optimal owner, it would have paid by parity but the predicted cover trial has already finished by the later owner. This saves probability at least 1/(k+2), including when that other owner is one of the k. Thus at most half the targets in expectation require ordinary payment.

## Singleton third

Condition on a two-template pilot missing D. Fix a nonowner target at continuous uniform priority x. If D precedes it and has an even number of true witnesses before D, tentative work either ended earlier or buys D. All inferences strictly before D are correct. Sol emphasized that hypothetical post-D witnesses need not be correct. This is why the policy does not use later witnesses to decide payment for D. Any earlier ordinary recovery also reaches D before the target. No later corruption matters on this event.

If the target's actual fork is supplied by D, its ordinary payment is now avoided. Among D and the k≤K true external witnesses excluding the target let index j=0..k count predecessors of D. The probability D precedes the target and has even index is

    sum over even j of (k+1−j) / ((k+1)(k+2)).

This is 1/4 plus 1/(4(k+1)) for even k or 1/(4(k+2)) for odd k. Indeed pair neighboring terms of the descending progression. Hence saving probability is at least 1/4+1/(4(K+2)).

Otherwise let e be the optimal owner of the target fork. Conditional on D,e before x and identities of true D witnesses below x, D's relative index among them and itself is uniform, even if e is a witness. So with probability at least half given this event the restart assigns the target before x. The integrated saving is at least ∫ x²/2 dx =1/6.

Weight these savings by the two population fractions, excluding the constant number of owners as an additive error. The displayed promise ensures at least a quarter saved, as needed. Without it, even a singleton third may give too few spare payments for this accounting. A hidden class with many representatives also invalidates the unique-row restart. No unrestricted improvement over size222 is claimed.

## Checks

Python 3.13.12 test.py all. 819246 finite cases including every permutation through seven external witnesses with the other required owner separate or shared. The finite alternating rank identity and early payment bound are Lean targets. Next examine whether a priority-dependent payment rule can retain these savings for more general support.
Evidence manifest SHA-256 6a5c07e0179a87bda036ce51b8e0f4d46350719fd9c718cc124c5b205012ffb1.
