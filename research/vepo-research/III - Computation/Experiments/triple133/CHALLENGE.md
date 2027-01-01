2026-12-19T17:30:38Z
# A lower bound from balancing the third policy

For every positive integer m the three-policy horizon is at least 4m+1−floor(m/2). For odd m this is the conjectured value floor(7m/2)+2. For even m it is one below that value.

Let h=floor(m/2). Have policy A expose its first coordinate and policy B expose its second coordinate. Denote the cumulative numbers of outcomes of these types by x and y. Have policy C expose its first coordinate when x≤y and its second when x>y. Denote C's cumulative first- and second-coordinate debits by u and v. Each outcome debits exactly one of A and B. When u increases, the new x is at most y+1, and u≤x. When v increases, the new y is at most x, and v≤y. Monotonicity gives u≤y+1 and v≤x throughout.

Switch to the proved pair strategy on A and B once min(x,y)≥h+1 and both are live. Their capacities are (m−x,m) and (m,m−y). Their pair horizon plus the elapsed x+y steps is 3m+1+min(x,y), at least 3m+h+2. While no switch or death has occurred, C is live because u≤x≤m and v≤y≤m.

If A dies first, then x=m+1 and y≤h. Policy C remains live because u≤h+1≤m and v≤y≤m. Apply the pair formula to B=(m,m−y) and C=(m−u,m−v). Their minimum first and second coordinates are m−u and m−y, respectively. The pair horizon plus elapsed time is therefore
[
4m+2-igl[v+max(u-y,0)igr] ge 4m+1-h.
]
If B dies first, then y=m+1 and x≤h. Again C remains live, since v≤x≤m and u≤x≤m. Applying the formula to A and C gives
[
4m+2-igl[u+max(v-x,0)igr] ge 4m+2-h.
]
Taking the minimum of the three bounds proves the claim, including m=1.

For m=2h, the rule can attain only the lower bound along the outcome sequence (first, second) repeated h times followed by h+1 first outcomes. At the balanced state x=y=u=v=h the three capacities are (h,2h), (2h,h), and (h,h). A continuation of horizon 5h+2 from this state could repair the shortfall if it also handles the paths where the same final penalty is reached without visiting this state. In fact, achieving penalty h+1 requires y=v=h and u=h+1. Every second outcome must then have occurred with y<x, and the first h+1 first outcomes must all have occurred with x≤y. Those events must alternate up to the balanced state, so only that state needs a new continuation for this strategy.
