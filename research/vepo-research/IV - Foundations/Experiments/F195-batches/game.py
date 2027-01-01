import residual as g
from itertools import product
import solve
E=g.E
put=g.put
def states():return g.steps+solve.steps
# all four last-query pairs must occur. The two new pairs may be swapped.
wins=[]
for roles in product(range(4),repeat=4):
    if sorted(roles)!=list(range(4)) or roles.index(2)>roles.index(3):continue
    if roles.index(0)>1 or roles.index(1)%2:continue
    base=[(0,2),(1,2),(2,0),(2,2)]
    for t in product(range(2),repeat=3):
        sign=(0,)+t
        for m in (0,1):
            H=[]
            for j,role in enumerate(roles):
                a,b=base[role]
                h=(put(E,0,j//2),put(E,0,j%2),E)
                H.append(put(h,a,put(h[a],b,m^sign[j])))
            if not g.ok((E,)*3,tuple(H),9):break
        else:wins.append((roles,sign))
        print(roles,sign,m,'win' if (roles,sign) in wins else '-',states(),flush=True)
print('wins',wins,'states',states())
