Sat Dec 19 18:27:26 UTC 2026
# Binary layout
Postorder full binary tree. Every job except first has a guard requiring previous bit one. For each internal node add requirement that its left child (ending left subtree) is zero. On all zero input exactly serial. A concrete path ending at subtree root must choose either left root or right root and cannot traverse from left to right because the only entry into right requires left root one. Predict height to a root O(log n), any path O(log² n), ratio Ω(n/log² n) at width two. Seek sharper lower and upper, plus small exhaustive discriminator.
