# One compact layout can serve all deadlines optimally on the Vepo fixture

Saved eff130ce739e5ab8aa765a6e160efd1e3fa92c1197a02b1d3e234288846fc7d9, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 2b94279f56956e644017c1b3dee0fd3f7eacf56e12008076cbd743e0e1c3256b.

Fix b≥2 chains of length 3b−1 on the F550 packed map. Worst deterministic reads on this map equal 6b−2 in one wave, 4b−1+floor((b−1)/2) in two, and 4b−1 in three or more. At b=3,4 these prices are globally optimal subject to minimum storage by F555 and F557. This reduces page charges to the individual [node-query model](https://arxiv.org/pdf/1510.08267) in one direction, and to covering a path in the other.

## Two-wave upper

Each chain has two dedicated middle chunks per side. Its b−1 remaining positions occupy an initial stream (high A, low B) and a conditional stream (respective partners). Each stream fills b−1 pages numbered locally 0 through b−2. Endpoint chains h=0,b−1 have only a high end. Every other chain h has high length h in page h−1, low length b−1−h in page h. Buy all initial pages and one middle page per chain, high A or low B. For endpoints use low B. For interior h use low B if h is odd and high A otherwise.

This probes a suffix on A and a prefix on B, leaving one middle chunk between them. On two marks flag immediately. On no marks test the remaining chunk on both sides. On one mark inspect remaining opposite partners. When that mark is opposite to the extra middle purchase, at most one dedicated page and one conditional page suffice. When on the extra side there are two dedicated pages and possibly its corresponding conditional partner. Endpoints never need the extra partner in this case. Interior extras go to odd-numbered conditional pages, since the two chains on either side select toward the same odd page. Thus after 2b−1 initial reads, at most 2b+floor((b−1)/2) suffice. Sol recovered the same pairing after correcting an initial split assumption.

## Matching lower

For each chain retain one representative diagonal from each full middle chunk and set the other bits to zero. Assign each pair of corresponding stream pages to a single incident chain and retain one more diagonal from that incidence. Assign disjoint pairs of successive stream positions to interior chains h=1,3,5,..., assigning a leftover position to the last chain. Every physical page now carries one free bit. With a=floor((b−1)/2), exactly a chains have four retained positions. The others have two or three.

For a chain of m retained positions a fixed first batch permits a negative reply requiring at least m+ceil(m/3) probes by F533. These replies can be combined across chains, and each remaining necessary bit is relevant to the global result with the other chains completed safely. Summing gives (3b−1)+b+a. This certifies optimality on the given map. No assertion of global compact optimality at b≥5.

## Replay

Python3.13.12 -B -P offline.py with PYTHONPATH pointing at saved research/foundations reproduces first.txt. Verify the representative assignment and all local pairs of mark extrema for b=2 through 10. Replay the 729 patterns of F559 using the observed block endpoints, requesting precisely the residual relevant sites after each first reply. Worst twelve, total 5780 compared with 8370 for F558 at two waves and 6098 for F558 at three. A better worst-case deadline can lose on a particular distribution. This is a policy experiment on the same map. The F558 reader remains unchanged. Presummed 863136 inclusive units. Inference unknown. Next replace path sharing by a general interaction graph.
