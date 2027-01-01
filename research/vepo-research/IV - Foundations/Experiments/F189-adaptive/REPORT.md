# Choosing which file to inspect next can reduce verification traffic

Use the F188 task of t independent four-bit rows ab OR cd on unrestricted inputs. The verifier reads at most 3t bits, must return the entire output or reject, and cannot err on fabricated messages. The worker can privately acquire t+e bits. With t=500 and e=25, any fixed set of worker positions needs **at least 433 message bits**. Two adaptive batches suffice with **at most 428 bits**, with no randomness needed during execution. Read caps include wrong advice. This is a finite information bound with potentially expensive codebooks.

## Two covers

Read b on every row. Write S for the support of ones and m for its size. Pick q≤min(e,m). Use a prearranged family of (m−q)-subsets containing at least one T inside each m-subset. This is a layer of a complemented [asymmetric covering code](https://people.math.sc.edu/cooper/codes.pdf). Uniform draws cover any S with probability

    p = binom(m,q)/binom(t,m−q).

Taking ceil((t ln 2+1)/p) draws and a union bound suffice. Now inspect c only on the q missed ones S minus T. The verifier will know T but need never learn S. Select a string z from a binary [universal set](https://users.cms.caltech.edu/~schulman/Papers/splitters.pdf) matching c on the missed positions. There are at most 3^t partial specifications on q positions and each is matched with probability 2^(−q) by a random full string. Thus ceil((t ln 3+1) 2^q) draws suffice. Fix a successful pair of families before inputs arrive, for example by exhaustive search. Send a combined index identifying the layer, T and z.

On rows in T test the first pair in order a,b then the other as needed. Since b=1, either this succeeds in two reads or a=0 is seen immediately. Outside T start with the second pair, c first if z=0 and d first if z=1. If needed test b then a. When b=0 the first pair costs only one after a failed second pair. For a missed one the order chosen for the second pair either proves success or finds its zero in one read. Thus all rows finish in at most three reads each. Under any bad hint refuse a fourth read in a row and never infer a result from a predicted bit. The verifier needs at most three waves.

For each layer use either q=min(e,m) or send S directly (q=0), whichever has the smaller displayed bound. Thus the message count is at most

    (t+2)(2t+2) Σ_m min{binom(t,m), 2^q binom(t,m−q)/binom(m,q)}.

Each ceiling is covered by the corresponding factor outside the sum. At t=500,e=25 the exact rational result is below 2^428. In contrast the F188 optimized fixed-placement lower bound has maximum tail probability below 2^(−432), even allowing the verifier unlimited waves.

## Checks and scope

Run python3.13 -B check.py for the first sizing attempt and fixed.py for the authoritative result. The first bound omitted the cost of specifying which extra bits to apply where. A universal set supplies them at known indices without transmitting the indices explicitly. The corrected run checks all local decisions and certifies the two finite inequalities by integer arithmetic, with diagnostic logs also for 100 and 2000 rows. The displayed numerical bound does not beat the fixed converse for every size and budget. The conjectured possibility of sublinear advice below 2t reads remains unsettled. Sol worker_order suggested stopping once a sign cannot change but gave no worst-case saving over 2t.

Two runs of 137779 structural units. Inference unknown. Saved e6ccdf727741e4c264d0cad5f7862b90160929104d2b41d473fe5881995e449c, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 14f12b857a468522d6c258cf294294256259814b1990d76004d9c008c3cb79b0.

Next replace the existence proof by a small explicit single-extra-query code that beats the fixed-placement converse and runs over saved inputs.
