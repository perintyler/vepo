plans={}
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
                        b-k,r-1) for bits in product(range(2),repeat=k)):
                plans[x,H,b,r]=group
                return True
    return False
H=tuple(put(put(E+E,0,a),4+2*a,1-a) for a in range(2))
assert play(E+E,H,6,3)
def dump(x,H,b,r):
    if (x,H,b,r) not in plans:return
    g=plans[x,H,b,r]
    print(''.join('-' if v<0 else str(v) for v in x),b,''.join('abcdefgh'[i] for i in g))
    for bits in product(range(2),repeat=len(g)):
        dump(tuple(bits[g.index(i)] if i in g else a for i,a in enumerate(x)),
             tuple(h for h in H if all(h[i] in (-1,z) for i,z in zip(g,bits))),b-len(g),r-1)
dump(E+E,H,6,3)
print(count+solve.steps)
