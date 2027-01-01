# A uniform law even when the number of rounds diverges

Saved 77d9f14623a274940e42971d413a6298cd9035b1aabfc4300c09a58939fda1af, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence a204c2810e9084e07cee2d1b4555bfa9913545ea491e31a2de088900ab37cc2c.

Write M=M(b,r) for the exact one-wave maximum from F595. Design an ordered history of m binary sites, each changing at most r≥1 times. Identify an unknown version with d adaptive waves of at most b parallel observations each. For m≥db, maximum length is

    (1−o_b(1)) T,    T=min(M^d,mr+1)

uniformly over r,m and even unbounded d. The upper follows by restriction to subsequences as in F597. For m<db read everything and obtain exactly M(m,r). This extends the [round-limited ordered search](https://arxiv.org/pdf/2012.00738) model to repeated changes and limited physical labels. It is an extremal design result with an implicit radix.

Replacing M by its leading approximation is wrong for arbitrary d. At r=2 we have M=2b by parity and two successive sweeps through the sites omitting the last change. For d=b² and sufficiently many sites, the ratio to the prediction using 2b+1 tends to zero. With enough disjoint sites an exact M-ary tree attains M^d by translating successive local traversals. The issue is getting close to that many states using only the necessary physical inventory.

## Terminal packing

Suppose earlier waves already distinguish A blocks. With q≫b fresh sites and one last wave we can obtain asymptotically min(AM,A+qr) versions, uniformly. Here and below asymptotically denotes ratio tending to one. All paths start from the current label values, by binary translation.

If qr≤Ab use cyclic sweeps of at most b fresh labels at a time across the blocks, for exactly A+qr. Else A is negligible relative to qr. Put H=2^b. When br≤H, use min(A,floor(q/b)) blocks with independent panels realizing M, discarding surplus blocks. Since M~br by F595 this suffices.

For br>H and q/A≤√b take n=min(A,floor(qr/b²)) blocks and consecutive cyclic assignments of b labels advancing b each time. Each appears at most C=ceil(nb/q) times. As in F597, nb/q grows at least on the order of √b and R=floor(r/C) at least on the order of b. F595 with cap R yields asymptotically min(nH,qr) states, sufficient since n<A implies nH≫qr.

If br>H and q/A>√b, use F597 padding with s=min(b−ceil(log₂(b³)),floor((q−b)/A)−2) private sites per block, the rest shared among groups of up to b blocks. This fits since shared slots require ≤A+b. Here s~min(b,q/A) and s≥(1−o(1))√b. At most b·2^(b−s) changes per shared label suffice. Cycling the private roles over 2^(b−s) addresses gives asymptotically min(H,sr) states per block. This proves the packing claim.

## Early waves

Take J least with M^J≥T. For J≤2 apply F595 or F597. Suppose J≥3. First let m>Jb√b. Following Sol, require A=ceil(T/M) earlier blocks. Group them consecutively in sets of up to M, then group the parents in the same way up to the root. There are J−1 early levels and O(T/M²+J) internal nodes. Use an exact M-state walk or its prefix at each. A maximizing walk may be shortened to first occurrences and translated. The maximum load a of one site in such a walk can be made O(M/b). Indeed for r<2H/b this follows from a≤r and F595. Otherwise use a full reflected traversal over D=2^ceil(log₂(b²)) outer assignments with cyclically rotated inner Gray paths. Each inner site changes at most ceil(D/(b−log₂ D))(H/D−1)~H/b times. Outer loads are at most D. Thus M=H there.

At each level share one panel of b sites across floor(r/a) nodes at a time. Different levels have disjoint sites. The early cost in physical labels is

    O(bJ + (ba/r)(T/M²+J)) = O(bJ + T/(Mr)) = o(m).

Each query node resides on its own history interval, distinguishable from its siblings by ancestor answers. Concatenation costs no extra transitions on the shared panel because the next traversal starts at its preceding endpoint. Thus use terminal packing with q~m. It achieves the desired bound and loses a vanishing fraction just once.

## Dense case

Suppose m≤Jb√b. Necessarily r>H for large b. Otherwise M²/r is at least order b² by F595, so M^(J−1)/r grows at least as a constant times b²·b^(J−3), contradicting M^(J−1)≤mr. Thus M=H and r≥H^(J−1)/m. Split J waves into two groups with a=b floor(J/2) and c=Jb−a queries, implementing a two-stage policy. Put p=ceil(log₂(m³)), B=2^p. Then p=o(a), B≤r and m/2^c=o(1), uniformly.

Repeat the F597 mixed construction. Read p addresses and a−p common sites in the first group. At each of B addresses on the Gray path put the c fastest reflected digits on c consecutive non-address sites, starting one place later at each address. The second group covers the required sites missing from the first group and fills to c. The remaining observed sites serve as high digits. With z=m−p, take

    L=floor(min(2^(Jb−p)−1, r/(ceil(B/z)+B/2^c)))

changes per address. Each site takes ≤ceil(B/z)L low flips plus ≤BL/2^c high flips. Since z~m and z/B,z/2^c vanish, B(L+1) is asymptotically T as claimed.

Python3.13.12 -B offline.py checks the integer allocations in 360 parameter settings including exact radices for r=1,2 and r≥H, through 30 waves. It substitutes the base target for J≤2, checks a half-target floor and upper bound for the nonbase counts and separately checks the parity divergence. These are arithmetic checks. F597 tested explicit decoders at smaller settings. 272200 inclusive units. Inference unknown. Next price how much of this design capacity is available on fixed repository histories.
