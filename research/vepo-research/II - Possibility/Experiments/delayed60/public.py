from pathlib import Path
from block import game
import sys,json
base=Path(__file__).resolve().parent.parent
sys.path.extend([str(base/'certcost57'),str(base/'volume55')])
from dp import *
dom,raw,costs,order=json.loads((base/'minimax59/public.json').read_bytes())
boxes=tuple(tuple(map(tuple,box)) for box in raw)
keys=set(map(tuple,order))
B,rows=json.loads((base/'minimax59/game.json').read_bytes())
groups=[[(p,k) for c,k in ops if c==1] for p,n,ops in rows if n==1 and 2<=sum(c==1 for c,k in ops)<=5 and 'warm_target' not in p]
assert list(map(len,groups))==[3,5,2,3]
for g in groups:
    assert set(g)<=keys and len({(p,costs[p][k.bit_length()-1],tuple(i for i,box in enumerate(boxes) if dict(box).get(p,0)&k)) for p,k in g})==1
w=Counter()
def terminal(states,rem):
    d=dom.copy()
    paid={p:0 for p in d}
    for p,k in keys: paid[p]|=k
    for s,group in zip(states,groups):
        if s:
            for p,k in group: paid[p]^=k
        if s<0 or not s and rem:
            p,k=group[-1]
            d[p]^=k
    meter=Counter()
    F=optimize(d,boxes,costs,paid,meter,20,90)
    w.update(meter)
    assert w['states']<=85*20000 and w['retained']<=9000000 and w['pairs']<=20000000
    verify(F,paid,costs,boxes)
    assert F[0][0]==12243
    v=min((q for c,q,n,_ in F if c<=12263 and n>=10**12),default=91)
    print(states,rem,v,flush=True)
    return v
if __name__=='__main__':
    print(groups)
    print('game',game(list(map(len,groups)),2,terminal))
    print(w)
