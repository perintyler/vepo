Fresh Sol layout116. Asked about disjoint short paths and sharpness. One proof unknown cost.

The bound is valid if the packed pairs use distinct hyperedges and exclude the directly forced edges. For a pair through a free bit x, the first edge is cut when x is not in S, and the second is cut when x is in S.

The bound can be zero while the constrained minimum cut is arbitrarily large, even when every edge has A intersect B nonempty. Take C={p,b} and n internally disjoint paths p to x_i to y_i to b. Encode each arc u to v as ({u},{u,v}), which is cut exactly when u in S and v not in S. With p selected and b excluded, each path forces a cut edge, and S={p} attains cost n. There are no direct edges or two-edge paths from p to b. Adding p to b makes the bound 1 and the optimum n+1, so even a positive bound has no constant-factor guarantee.
