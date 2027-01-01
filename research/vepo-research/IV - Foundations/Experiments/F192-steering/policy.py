import solve as s
from solve import *
def policy(H):
    def tree(x,H,r):
        if not H:return '!'
        if forced(x[:4]) and forced(x[4:]):return '.'
        for i,b in enumerate(x):
            if b!=-1:continue
            paths=[(put(x,i,a),tuple(h for h in H if h[i] in (-1,a)),r-1) for a in (0,1)]
            if all(ok(*p) for p in paths):return ('abcdABCD'[i],*(tree(*p) for p in paths))
        raise ValueError
    return tree(E+E,H,6)
L=[put(put(E+E,1,a),(5,6)[a],b) for a,b in product(range(2),repeat=2)]
for m in range(1,15):
    H=tuple(h for i,h in enumerate(L) if m>>i&1)
    if ok(E+E,H,6):
        print(m,policy(H) if len(H)>1 else '-')
print(s.states)
