from closure855 import *
from itertools import product
from random import Random
rng=Random(854)
def optimum(s,t,H):
    D=sorted(i for i in s if s[i]!=t[i])
    dp={0:0}
    for m in range(1,1<<len(D)):
        if valid(toggle(s,{i for j,i in enumerate(D) if m>>j&1}),H):
            dp[m]=min(max(d,(m^n).bit_count()) for n,d in dp.items() if n&m==n)
    return dp[(1<<len(D))-1]
for _ in range(500):
    V=range(1,7)
    x,y=[{i:rng.choice([False,True]) for i in V} for j in [0,1]]
    H={c for c in [tuple(rng.choice([1,-1])*rng.choice(V) for j in range(rng.randint(2,4))) for i in range(20)] if valid(x,[c]) and valid(y,[c])}
    rows,n,f,m=closure(H,set(V),Budget())
    target={tuple(t.values()) for t in [dict(zip(V,x)) for x in product([False,True],repeat=6)] if valid(t,H)}
    seen=set()
    for s in product([False,True],repeat=len(n)):
        t=dict(zip(sorted(n),s))
        if valid(t,rows):seen.add(tuple((t[abs(m[i])]==(m[i]>0)) if i in m else i in f for i in V))
    assert seen==target
    z=run(x,y,H,Budget())
    assert z['peak']<=optimum(x,y,H)
    if z['steps'] is not None:assert z['peak']==optimum(x,y,H)
# bit 3 hidden and unchanged. False forces equality, true leaves two bits free.
H={(3,-1,2),(3,1,-2)}
for b in [False,True]:
    x={1:False,2:False,3:b}
    y={1:True,2:True,3:b}
    assert run(x,y,H,Budget())['peak']==(1 if b else 2)
print('502 cases checked')
x=dict.fromkeys(range(1,4),False)
y=dict.fromkeys(x,True)
H={(-1,2,3),(1,-2,3),(1,2,-3)}
assert run(x,y,H,Budget())['steps'] is None
assert optimum(x,y,H)==2
