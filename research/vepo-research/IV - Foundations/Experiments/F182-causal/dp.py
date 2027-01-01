from functools import cache
from fractions import Fraction as F
units=0
def tick():
    global units
    units+=1
    if units>=670000:raise RuntimeError(units)
def present(n):
    return tuple((1<<i)|(1<<(i+1))|(1<<(i+3)) for i in range(n-3))
@cache
def game(masks):
    if not any(masks):return 0,F(0),None
    choices=[]
    vs=set(i for m in masks for i in range(m.bit_length()) if m>>i&1)
    for i in vs:
        succ=[]
        for j in range(3):
            tick()
            state=[]
            for k,m in enumerate(masks):
                if m>>i&1:
                    # keep report if this is its designated letter
                    m=m^(1<<i) if i-k==(0,1,3)[j] else 0
                state.append(m)
            succ.append(game(tuple(state)))
        choices.append((1+max(t[0] for t in succ),1+sum(t[1] for t in succ)/3,i))
    return min(choices)[0],min(t[1] for t in choices),min(choices)[2]
for n in range(4,20):
    g=game(present(n))
    print(n,*g,'normalized',float(g[1]/n),'units',units,flush=True)
    if units>90000:break
