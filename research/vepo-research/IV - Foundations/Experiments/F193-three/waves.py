from solve import cache,put,E,forced,product,one
from itertools import combinations
import solve
count=0
@cache
def play(x,H,b,r):
    global count
    count+=1
    assert count+solve.steps<600000
    if not H or forced(x[:4]) and forced(x[4:]):return True
    if r==0 or any(one(x[:4],h[:4])+one(x[4:],h[4:])>b for h in H):return False
    left=[i for i in range(8) if x[i]==-1]
    for k in range(1,min(b,len(left))+1):
        for group in combinations(left,k):
            if all(play(tuple(bits[group.index(i)] if i in group else a for i,a in enumerate(x)),
                        tuple(h for h in H if all(h[i] in (-1,z) for i,z in zip(group,bits))),
                        b-k,r-1) for bits in product(range(2),repeat=k)):return True
    return False
for s in (0,1):
    for m in range(2):
        H=tuple(put(put(E+E,0,a),4+2*a,m^(a*s)) for a in range(2))
        print('parity',s,'message',m,'min waves',next((r for r in range(1,7) if play(E+E,H,6,r)),None),flush=True)
print(count+solve.steps)
