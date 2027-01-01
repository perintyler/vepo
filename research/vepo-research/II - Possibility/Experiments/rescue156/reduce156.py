from diagnose156 import *
from unittest.mock import patch
import branch
def reduce(g,h,L,H,j,T,w):
    while True:
        stats=Counter()
        for i in bits(H^L):
            w.charge('reduce',4*(len(h.old)+len(h.new))+2*len(h.a))
            if not g.pred[i] and h.cost(i)==h.cost(g.U^i)==0:
                L|=i
                w['neutral']+=1
                break
            delta=h.cost(H)-h.cost(H^i)
            r=sum(bool(a&(H^i|j) and b&~(L|j)) for a,b in zip(h.a,h.b))
            t=sum(bool(a&i and b&~H) for a,b in zip(h.a,h.b))
            child=(g.succ[i]&(H|j)).bit_count()
            if delta>=0 and r<=min(t,T) and child==0:
                H^=i
                w['drop']+=1
                break
            stats[(delta,r,t,child)]+=1
        else:
            print('residual',j.bit_length(),(H^L).bit_count(),stats,flush=True)
            return L,H
def reduced(g,h,T,w):
    v,b,C,_=cores(h)
    assert T==b
    s=Scheduler(list(range(g.n)),h.a,h.b,Budget())
    p=dict(lower=T,upper=T,core=C,pairs={str(j.bit_length()):s.pack(C,j) for j in bits(C) if s.forced(C,j)<T})
    for j in bits(C):
        bounds=transition(s,p,j)
        if not bounds:continue
        L,H=bounds
        L|=g.pred[j]
        L|=unite(g.pred[k] for k in bits(L))
        H&=~(g.succ[j]|unite(g.succ[k] for k in bits(g.U^H)))
        if L&~H:continue
        L,H=reduce(g,h,L,H,j,T,w)
        free=H^L
        w.charge('coarse',1<<free.bit_count(),1000000)
        q=free
        while True:
            x=L|q
            if not any(g.pred[k]&~x for k in bits(q)):
                w.charge('terms',2*(len(g.old)+len(g.new)))
                if max(g.cost(x),g.cost(x|j))<=T:
                    assert g.cost(x)==T
                    w.charge('edges',1,100000)
                    yield x,j,g.U^x^j
            if not q:break
            q=(q-1)&free
def two(h,T,w):
    H=h.old.most_common(2)
    rest=Counter(h.old)
    for m,v in H:del rest[m]
    return H,Costs(rest,h.new,w)
def seed(g,row,T):
    z=row['solver']['incumbent']
    options=[[1<<i for i in d['order']] for d in row['starts']+[z]]
    scores=[(max(curve(g,q)),sum(curve(g,q)),q) for q in options]
    p,t,q=min(scores)
    assert p==T and g.legal(q)
    return t,q
def run():
    for tag,g,h,row,r,T in weighted_cases():
        if tag.startswith('216'):continue
        w=Work()
        cap,q=seed(g,row,T)
        print(tag,cap,flush=True)
        try:
            with patch.object(branch,'boundaries',reduced),patch.object(branch,'separate',two):
                cost,seq=hybrid(g,h,T,w,cap,Proof(None))
            seq,swaps=sort(g,seq or q)
            z=curve(g,seq)
            print('result',cost,sum(z),max(z),swaps,dict(w),seq,flush=True)
        except OverflowError as e:print('failed',repr(e),dict(w),flush=True)
if __name__=='__main__':run()
