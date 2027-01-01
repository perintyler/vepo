# Two simultaneous waves of version identification

Saved 77d9f14623a274940e42971d413a6298cd9035b1aabfc4300c09a58939fda1af, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 25c77e17b780f9cdf4db389f938a660ffd7b17918f9ecc55081c6f728e718f23.

For b parallel site reads followed by b parallel reads chosen from their answers, m≥2b binary sites changing at most r≥1 times apiece down an ordered history, let U=min(br+1,2^b). The maximum number of identifiable versions is

    (1−o(1)) min(U²,mr+1)

as b grows, uniformly in m,r. The physical bound counts transitions. Each first answer picks a subsequence of the original order, so changes cannot increase on that subsequence. F595's counting bound applies twice. This extends the [ordered search in rounds](https://arxiv.org/pdf/2012.00738) viewpoint from single thresholds to a finite inventory of varying binary tests on histories one can design. At r=1 the upper is exact by a two-level ordered partition, with one separate threshold per split. Entropy and physical capacity alone would miss the U² constraint.

## Proof of achievability

Write H=2^b and q=m−b. All blocks concatenate by toggling the next address bit, keeping other physical bits unchanged and translating each next local path by the current pattern. No reset is needed. Unless noted, F595 on the first b sites gives P=(1−o(1))U distinct first answers, one per block. A prefix may suffice.

**Low rate, br≤H.** If q≤b^(3/2), distribute qr toggles cyclically over the q other sites, up to b per block. They fit since bP≥qr for large b. Each list contains distinct sites. Observing the list distinguishes its consecutive prefixes and yields P+qr versions overall. If q>b^(3/2), take min(P,floor(q/b)) blocks and dedicate b new sites to each, giving P versions per block by F595. This achieves the claim since P~br and q≫b.

**High rate, br>H and q≤b^(3/2).** Here U=H. Use just p=ceil(log₂(b⁴)) first-wave sites to address B=2^p blocks in Gray order. Also read the same b−p other first-wave sites every time. Let M=m−p. In block j give the lowest b reflected Gray digits to b consecutive sites cyclically from the M non-address sites, starting at j mod M. The second batch includes all of these outside the first batch, filled to b from other unused sites. Assign the remaining b−p high digits to the remaining observed non-address sites. Thus the second batch depends only on the address even though the other first answers vary.

Take L changes per block, the integer part of

    min(2^(2b−p)−1, r/(ceil(B/M)+B/H)).

In M successive blocks every site has each low role once so incurs at most L low flips. All high digits together change floor(L/H) times per block. The bound on L enforces the rate. Address flips are ≤B≤r for large b. Since M/B and M/H vanish, r≥H/b and M~m, B(L+1) gives the desired length. This construction recovers the capacity of frequently revisited first answers.

**High rate and q>b^(3/2).** Now q~m and P~H. Write t=q/P.

If t≤√b take T=min(P,floor(qr/b²)) blocks. Assign b consecutive labels cyclically from q sites in each, advancing by b positions. Each label occurs at most C=ceil(Tb/q) times. Now Tb/q≥(1−o(1))√b and R=floor(r/C)≥(1−o(1))b, so both roundings have negligible relative loss. Apply F595 separately on each block with cap R. This gives asymptotically min(TH,qr), equivalent to min(H²,mr) since a reduction in T only occurs where TH≫qr.

If t>√b give each block s=min(b−ceil(log₂(b³)),floor(t)−2) private sites. Give each group of up to b blocks a common set of b−s additional sites. The latter require ≤P+b sites, covered by the 2P slack. Sol proposed sharing low-frequency digits in a related construction. Let A=2^(b−s). Use all A assignments of the shared sites in reflected Gray order within every block. A shared site changes at most bA≤r since s≥√b−3. In each assignment take a reflected prefix of up to floor(r/ceil(A/s)) changes on the s private sites, capped at 2^s−1. Rotate the roles by one at every assignment. As in F595 the budget holds and each block yields asymptotically at least min(H,sr) versions since A≥b³. Because s~min(b,t) the product with P suffices. All losses vanish uniformly.

## Evidence and limit

Python3.13.12 -B blocks.py verifies explicit histories and decoding tables for all five mechanisms at small sizes with scaled address counts. Two b=6 shared-padding examples attain 4096 answer pairs and load at most 15 and 24 respectively. The initial fixture underallocated auxiliary sites, tripped the range check and was preserved without replay. Corrected fixtures reserve the full group count. 1047276 inclusive units. Inference unknown. These are best-case representations. Next investigate if additional rounds compound at the same rate without depleting the physical inventory.
