from red615 import *
from reverse615 import maximize
def solve(data,rewards,on=(),off=(),price=True):
    V,C,H,L,N,K,n=data
    rows=C+[(t,) for j in sorted(on) for t in H[j]]+[tuple(-t for t in H[j]) for j in sorted(off)]
    W=[n*rewards.get(i,0)+(b*(2*v-n) if price else 0) for i,(_,_,r,g,b,v) in enumerate(K)]
    base=sum(b*v for _,_,r,g,b,v in K) if price else 0
    w=Work()
    try:
        cores,terms=reduce(rows,[tuple(t[2:4]) for t in K],w)
        score,x=maximize(V,cores,terms,W,w)
        def sign(t):return (abs(t)==TRUE or x[abs(t)])==(t>0)
        assert all(any(sign(t) for t in c) for c in rows)
        active={i for i,(_,_,r,g,b,v) in enumerate(K) if sign(r) and sign(g)}
        raw=sum(b*(n-v if i in active else v) for i,(_,_,_,_,b,v) in enumerate(K))
        assert (raw if price else 0)-n*sum(rewards.get(j,0) for j in active)==base-score
        assert set(on)<=active and active.isdisjoint(off)
        print('solution',len(active&set(H)),len(active&L),len(active&N),raw/n,(base-score)/n)
        return base-score,raw,x
    finally:print('work',dict(w))
if __name__=='__main__':solve(instance(),{})
