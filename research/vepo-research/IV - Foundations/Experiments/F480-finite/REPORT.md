# A finite optimization for arbitrarily long histories with sparse revisits

Saved 4213655a78c704761a3a3e515ec03479850664165a062eb55b36bf2ae8b0e48d, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 0d0146dcdb20ef03c278544c98dbf405160322831ae84f0ded3249b06fcab368. Take n events with three distinct new files each, plus a bounded list of later edits to a fixed number r of special files. These files also originate in the triples. Each intervening edit changes the file to a value distinct from all earlier values. Hold fixed the simultaneous event memberships of special files and let their finitely many edit positions have limiting fractions in (0,1), with distinct limits for distinct event times. Require disjoint writes to count and pair records within each event. Use the two-batch conditional worst-case objective of F479 and its fixed paired menu. The normalized minimum has an exact finite characterization independent of n.

## Finite problem

Put anchors at all limiting special event positions plus 0 and 1. Partition all r special files plus finitely many ordinary labels into exceptional triples. Each ordinary label is one point chosen from the anchors. Distinct ordinary files may share a limiting coordinate. Keep the exact edit histories of special files. Choose any disjoint paired-site menu on these triples. Forbid putting two simultaneously edited special sites in the same triple or pair. For a window between open gaps of the anchors, a site changes iff some edit point occurs inside. Let S be the mixed triples. Write Q(S) for the minimum worst-case cost of recovery for exactly those mixed groups, using the selected menu. This is finite by enumerating first questions and sufficient second sets in each answer class. Counts one and two are equivalent by complementing minority indicators, so Q depends only on S. Every mixed pattern must be covered even if only one actually occurs in this workload.

Minimize the sum of three terms.

1. The local contribution 10/3.
2. The integral over 0<x<y<1 of Q(S(x,y)), equivalently the sum over distinct ordered gaps of the product of their lengths times Q.
3. One third the length on which the number of exceptional file introductions to the left is nonzero modulo three. Special files count only at their first edit. Ordinary labels may be at 0 or 1 with different effects on this residue.

Triple count can be bounded in advance. Let δ be the smallest gap length. A construction with r exceptional triples, one per special file, needs at most 2r direct reads for any window, giving total at most 10/3+r+1/3. A triple without a special site which is ever mixed contributes at least δ² to the integral lower bound by Q≥|S|. A never-mixed ordinary triple has three identical activation functions. It can be deleted, losing no information since its bits are fixed by counts, with any external XOR replaced by a direct read. This preserves residues unless it contains a mix of labels at zero and one. Keep at most one all-endpoint triple to realize their aggregate residue. Hence r+floor((r+1)/δ²)+1 triples suffice.

## Lower bound

Repeat F479's separation with the bounded set of groups touching special sites included among long groups. Use the F478 price on the remaining short groups. There are at most three exceptional neighbors per long group and only a bounded number of non-introduction events. Removing neighboring short groups affects the residue on o(n) cuts. Charge the *actual* Q for the long part with its inherited pair menu, replacing external links to revealed files by direct reads. No adaptive policy can improve the sum of the separate conditional worst cases when no mixed components communicate.

For each finite n use actual normalized special positions. With the menu fixed, Q is nonnegative, constant for a pair of gaps and zero inside one gap. The transfer argument of F479 rounds all other long positions to anchors without increasing cost. Ordinary coincidence is only a relaxation here. Removing surplus triples gives a uniformly bounded finite problem because the minimum gap tends to δ>0. Taking limits of this finite family is valid, or take a subsequence with the same labels and menu. The bound follows. The corrected offset in F477 is essential.

## Constructive converse

Assign the ordinary labels actual files from distinct fresh events within bounded distance of the prescribed positions, avoiding events introducing any special file. This needs a constant number of events for a fixed profile. The resulting exceptional rows and pairs are admissible. Their contribution converges to the gap calculation since only o(n) cuts see the perturbation. Keep them separate from the ordinary layout.

List all remaining ordinary sites in chronological order. Divide into chunks of nine, allowing a final chunk of 9,12 or 15. In a chunk of 3m sites put index j into row j mod m. At most three consecutive sites belong to any one event, so no group repeats an event. For a nine-site chunk link the three groups into a triangle. Take pairs in any order, and choose unused sites with different event labels. Each row always has at least two unused sites when adding an edge, so this succeeds. A larger terminal chunk needs only direct reads. Sol finite480 suggested the bounded patch and round-robin construction.

Away from the boundedly many deficient events the nine-site chunks with no residue offset give triples supported identically on three successive positions. Their three cut prices are 5,5,0 in cyclic order. With a nonzero offset a chunk has multiplicities 1,3,3,2 or 2,3,3,1 at four positions. The rows start in counts 1,2 or 2,1 and the crossing counts cycle through 1,2,3. Whenever all three cross, they form that chunk's triangle. The prices sum to 11. Preliminary and final partial periods are bounded per exceptional event. Two well-separated cuts involve disjoint chunks. All other windows cost bounded extra reads and have vanishing normalized contribution. The ordinary contribution is therefore exactly the first and third terms to leading order. This proves the finite characterization.

## One event revisited together

For s=1,2,3 files of a single event revisited together use normalized U,V,ℓ of F479. Set g_s=2,4,5 respectively. The minimum leading cost is

    10/3 + min(g_s U, g_s V + 1[s<3] min(ℓ,1−ℓ)/3).

offline.py repeats the F479 finite dominance check with one, two and three H labels. It uses the relaxed Q lower bound of F463. At one file the only extra profile costs 4V+2ac+c/3. If a≥c this exceeds 2U. Otherwise 2V+2ac≥a/3, giving the later-placement bound. Two files use F479. At three files every profile costs at least 5 min(U,V) by inspection. Both pure choices lift using two ordinary partners at I or J per special file. With three special sites, couple the three rows using ordinary endpoints. Repositioning three together changes no residue. With one or two choose the cheaper offset using at most one endpoint triple. Thus sparse updates can interact through both the rounding charge and the admissible verification batches.

Python3.13.12 -B offline.py and lift.py reproduce first.txt and lift.txt. Exact finite profiles, a positive rational grid and 480 seeded chronological lifts through 300 events. 874246 operations with replay. Inference unknown. Next determine how much information about future revisits an architect should acquire before committing to a layout.
