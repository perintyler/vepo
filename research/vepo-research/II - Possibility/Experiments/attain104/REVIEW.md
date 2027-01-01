Fresh Sol attain104. Asked monotonicity and worst-case gap under one split. One proof, cost unknown.

Fixing a coordinate only removes edges from the plan–output graph, so each branch's maximum matching is at most the unsplit matching. Taking the larger branch bound therefore remains valid and can only tighten the bound.

For a in r bits, define L_a(u,v,w)=u XOR v XOR (a dot w)e_1 for u,v,w of r bits. After fixing any one input coordinate to either value, at least one of u,v remains fully free. Every map still attains all 2^r outputs, so every branch and the unsplit graph have matching size 2^r. At any common input, the maps collectively produce at most two distinct outputs, and they produce exactly two whenever w is nonzero.
