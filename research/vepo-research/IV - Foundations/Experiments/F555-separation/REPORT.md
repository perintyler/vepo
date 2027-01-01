# One storage page can separate two-wave optima

Saved 70378de89d70d267a8677b21f20114e53df920a2ed4c8eaa97b4283b6ac1ff5a, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 45c245f5254f543080055394db7b3584795b52bf8a1f2d232e01248a51ef1609.

Take b≥3 chains each with n=3b−1 indexed pairs. Flag any A_i=B_j=1 with i≥j in a chain. Disjoint pages of capacity b, two committed waves. With 6b−1 stored pages the optimum worst reads are 4b−1. With only 6b−2 pages, the storage minimum, at least 4b reads are necessary. In particular at b=3 storage 17 versus 16 costs exactly 11 versus 12. This separates the physical layout constraint from the individual [node query model](https://arxiv.org/pdf/1510.08267).

## Saturation

On a chain with x first A probes and y first B probes, let z count doubly purchased diagonals and u=n−x−y+z untouched ones. The three demands of F552 force at least max(n+x,n+y,x+y+2u)≥4b−1 bits including first purchases. Chains can force these simultaneously. If the read budget is 4b−1 pages, equality holds per chain, z=0 and (x,y) is (b,b), (b,b−1) or its reverse. Every combination of local maximum demands must fill exactly all the slots of the acquired pages. Varying one maximum therefore makes each set difference a union of whole pages.

At (b,b) the two disjoint side maxima have size 2b−1, impossible. On each remaining chain denote by U the side probed b times first, by V the other side. Let X,Y,W be the positions bought on U, bought on V, and untouched. Their sizes are b,b−1,b. The alternative tight demands on the second wave are U_W with V_W, and V_X with V_W. Thus U_W and V_X occupy one dedicated page each. The common V_W across all chains occupies b pages. Of the 6b−2 compact pages, after the first 2b−1 and these 3b pages, only b−1 remain for all U_Y bits.

Now switch one chain to U_W with U_Y and all others to their two W groups. All b dedicated U_W pages and at least b−1 common V_W pages are needed. The 2b second-wave budget permits only one page for the chosen U_Y. This must work for every chain, but two groups of size b−1 cannot share a page. Contradiction. Sol independently recovered the argument.

## Construction

First buy the b highest A and b−1 lowest B per chain, packed together. Store the middle b by side on dedicated pages and the high B ends on dedicated pages. Store low A ends, each of length b−1, on their own pages. Storage 6b−1. Per chain both end hits flag immediately, one hit needs two remaining opposite pages, neither needs the two middle pages. This attains 4b−1.

For minimum storage concatenate the low A ends in b−1 pages. Chains requesting those ends instead of a full dedicated page incur at most floor((b−1)/2) extra reads in aggregate. Each interior segment uses two consecutive pages, and boundary segments one. Any selected run of interior segments adds at most one, and disjoint extra runs need two pages apiece. The algorithm therefore attains 4b for b=3,4.

Python3.13.12 -B offline.py reproduces first.txt. Presummed 540848 inclusive units. Equality alternatives through b=18 and subset union charges for the compact construction through b=12. Inference unknown. Next determine whether the loss from eliminating one page can diverge.
