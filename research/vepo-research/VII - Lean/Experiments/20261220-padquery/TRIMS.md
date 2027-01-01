# Two menus and three inserted runs

Given an explicit sequence of A={0,00} and B={00,01}, count distinct words at a prescribed length. Lean uses false for A, true for B and a separate list of bits for each output. The deficit d from twice the number of sites counts shortened A sites. A word can have many explanations.

## The target

Take A^d M A^d with d≥4 and an arbitrary middle M of P sites. For each distinct word retain the set R of pairs (i,j) of left and right pad deficits over all explanations. Always i+j≤d. The released statistic U counts words with (0,d) and (d,0) but no pair with both coordinates less than d.

EndTrim.bothEnds proves U equals the sum of the two single-trim counts less the untouched and double-trim counts. Always keep d fixed. Restore two zero bits per dropped site before comparing words. The double trim needs one explanation that fits both smaller pads. The intersection of the two single trims can use different explanations. EndTrim.equality gives the exact aggregate condition for more general relations.

EndTrim.totalError bounds the cost of ignoring odd shifts and shortened internal markers for d=2q. Under Guards, the count V retaining both extremes and excluding only the other even shifts with all internal markers long satisfies

    0 ≤ V−U ≤ 2^(P−q−g+D) (2q+1).

Here D counts A sites in M. The initial run must contain q+g B sites. Every marker at zero-based p must have p≥q, p+g+q≤P and at least g B sites immediately after it. The release's isolated markers and longer end runs suffice. Once a shortening pattern and i are fixed, j is determined.

## Recover U from a single count

This section gives a mathematical derivation. At this checkpoint EndTrim.Tags.projection proves the abstract identity. The physical encoding and digit recovery have separate finite tests. The proof of graph hardness in Round 16 Algebra is a separate dependency.

Use L=2P+4d+8, T=2^L, x=L, y=2L+1 and z=4L. Ask for the distinct count N of the following sequence at the same deficit d.

    A B^x A B^y A^(d−2) M A^(d−1) B^z A

From N read three signed digits e,b,c in base T starting at the bottom. At each step take the residue in [−T/2,T/2), subtract it, and divide by T. Return **e+2b−c**.

For example d=4 and M=BBBABBB give L=38. The original U=1. All inserted runs together add 267 sites. The query has 282 sites and required length 560.

### Why the digits work

Split off the first 2x+2y+4 bits and the last 2z+2 bits. The old word is the intervening substring padded by four leading and two trailing zeros. Every left pad has at least d bits and every right pad has at least d bits. Thus the cuts always fit and the only additional choices live inside these ends. Count the different ends separately for each old word.

Write X=2^x, Y=2^y, Z=2^z. The last A places the right run in one of two opposite parities. A zero right block permits every j. Each of Z−1 nonzero blocks for a long A permits 0≤j≤d−1. Each of Z−1 for a short A permits 1≤j≤d. For each of those three ranges let a,b,c be indicators that R contains an eligible pair with i in [s,s+d−2], for s=0,1,2 respectively. These three tags refer to shortening neither, one or both of the first two A sites.

For a fixed right range, the number of distinct left blocks is

    XY (a+2b+c) − X (ab+bc) − (Y/2) (2b+ac) + abc.

Indeed, use inclusion and exclusion over 00,01,10,11 where a one denotes shortening. Each enabled family contributes XY. Pairs with the same first bit share X. Pair 01,10 shares Y. Pair 00,11 shares Y/2 since their second runs differ by two positions. Each of the other two pairs shares just zero. Every triple and the quadruple share just zero. The two negative singleton contributions and the last four positive and one negative contributions reduce to abc when weighted by the tag indicators.

Sum the three range counts with weights 1,Z−1,Z−1. Since X=T, Y=2T² and Z=T⁴, the first three signed digits aggregate abc, −(ab+bc) and −(2b+ac) for the full range less both restricted ranges. There are at most 2^(2P+3d) old words, and each digit receives at most nine in absolute value per old word. Hence each lies strictly within half the base.

For each range b implies a or c. The digit combination therefore detects exactly a and c with b absent. This requires left deficits 0,d and no interior left deficit. Restricting to j≥1 makes d impossible. Removing j=d affects only the pair (0,d), so subtracting the j≤d−1 case leaves exactly U. No symmetry or spacing of M is needed for this reduction. The added length is linear.

## Replay

    python3.13 -B research/lean/end_controls.py

The independent Python automaton counts distinct strings by deterministic sets of possible parser states. This check has no polynomial running-time guarantee. The Lean and Python models concern output counting. No Vepo solver or performance claim follows.
