# How much can one passing history witness?

In the F259 ternary matrix construction the minimum number of passing histories that cover **all selected core splits** is exactly

    (n²/2) min(2L,n−1)     for even n ≥ 2, L ≥ 1.

These splits are necessary for proving connectivity to an auditor who allows arbitrary checkpoint guards and at most two free actions per rule. Covering them alone need not prove connectivity. With m actions and h checkpoints, such an auditor can require Ω(m min(m²,h^(2/3))) histories, even if the true rules have total arity at most three. Together with F259 this improves the lower bound when m^(3/2) ≪ h ≪ m³. The general upper bound remains O(min(mh,m³)).

## Local proof

Recall the permanent ordered core x₁,…,x_n. An observation (g,k) is a prefix in selected gap g with exactly k core actions done, 1≤k<n. Without such an observation the auditor can force x_k and x_{k+1} to agree throughout g. The endpoints put every core action in gap zero and gap h respectively, so agreement blocks their connection.

Pair windows zero and one, two and three, and so on. A partial core forces z absent in an even window and present in an odd window. Between split observations, the core stays partial. Progress of z cannot reverse, so no history covers observations from two pairs. In each pair we have a rectangular product order on 2L gaps and n−1 nontrivial levels. A history follows a chain. Increasing gap and decreasing level give an antichain of size min(2L,n−1). This is the classical [Dilworth decomposition argument](https://mathweb.ucsd.edu/~asuk/dilworth.pdf). Sol local260 independently gave the lower bound and both projected covers. Realizability with auxiliary actions requires another argument.

Place z in the first separator gap between the two windows. Either execute all core actions in one selected gap, once for each gap, or execute the first k at the very first selected gap and the rest at the very last, once for each k. Prefixes inside those boundary gaps count. The smaller family attains the bound.

To lift these choices, let lo and hi be the two outermost selected gaps of this pair. Give each helper initial gap hi. An arc x→y active in [l,r] means x must be present whenever y is present in those gaps. If q_y≤r impose

    q_x ≤ max(l−1,q_y)

on execution gaps by lowering q_x as necessary. This condition plus topological ordering of tied actions along active arcs is necessary and sufficient. Every gap graph is acyclic by F259. Iteration terminates on integers ≥lo. No prescribed action moves. Indeed the first forced decrease of a prescribed action would trace to a path through helpers from it to another prescribed action, using edges whose intervals meet [lo,hi]. A source bound hi cannot force any decrease. Bounds along backward propagation never get smaller.

Both windows are in the same row since n is even. In the union over their span, the two terminal connections of a path through helpers select this row and the two middle edges must correspond to the same column in it. Earlier cells lack the prefix edge and later ones lack the suffix edge. For the even path from x_n to z a backward bound from z is already past the end of the even cell, so cannot pass the prefix edge. On the odd path from z to x₁ the suffix edge forces any propagated bound to be at least the first odd gap minus one, already late enough for z. The direct core arcs respect the prescribed order. This proves the lift.

One history sees at most 2L+n−2 distinct observations, counting a first observation and then increases in gap or level. It can attain this by holding level one from the first to the last gap and completing there. For odd n the same upper bound holds and the projected maximum is attained on the first pair.

## Serial product

Take p copies sharing h=(n+2)n²+1 checkpoints, L=n. Each has 11n+1 actions. Add a left-moving carrier between each two copies. Require the carrier in gap h unless the preceding core's first action is in gap h, and in gap zero unless the following core's last action is in gap zero. These ternary rules forbid both present before the last checkpoint and both absent after the first respectively. Start the carriers in h and end in zero. Move modules to the right in turn by F259, moving the intervening carrier all the way left before the next module. Within-gap reorderings needed at the boundaries are possible since the added rules constrain only cuts. If a module exhibits any internal split, every earlier core is entirely in h and every later one entirely in zero. Each local cover lifts by holding inactive modules and carriers at those extremes. Hence the exact split cost multiplies by p.

Choose even n of order min(m,h^(1/3)) small enough to fit, and p of order m/n. Unused actions and trailing checkpoints can be ignored as in F259. This gives Ω(p n³), as claimed, with bounded sizes handled by F258–259. The step from n² independent windows to this law uses serial exclusion between modules. Counting windows alone misses it.

## Record

Run python3.13 -B exact.py and python3.13 -B series.py here. They use only the build definitions of ../F259-scope/matrix.py (SHA-256 2eeb975b30f2e8b77e81a61f47147a19f6017c8dbfa666f6ce6e659e47339c89). The dynamic program retains the best accumulated count per executed core size and z status at each gap. It recovers the two completed projected controls and gives five for the formerly incomplete (3,2) case. The script validates both covers including actual orders through n=8. The second checks lifted gap constraints and carrier positions for p=2,4,8 through n=6. At n=6,p=8 the 543 actions need 720 split histories. 27328+9744 structural transitions and checks, deterministic, inference unknown. EVIDENCE.sha256 digest 731888daea58fd5fab4de9c14658c755a1df26b79d4071df031210925ff0bc9f. Saved 872f951abc3f1d0ab7742670e76f8fe4dd143e23585f670355db71291bad4e38, Git base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged.

Next separate certificate size from the cost of finding legal witnesses when the checker only returns pass or fail.
