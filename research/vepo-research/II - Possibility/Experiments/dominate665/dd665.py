from index665 import *
from nav661 import components
from math import prod
from functools import cache
def count(C,w):
    @cache
    def step(rows):
        w.charge('nodes',1,150000)
        w.charge('cells',sum(map(len,rows)),2000000)
        if not rows:return 1,0,1
        groups=list(components(rows))
        if len(groups)>1:
            ns,ks,ts=zip(*(step(frozenset(edges)) for u,edges in groups))
            return prod(ns),sum(ks),prod(ts)
        u,edges=groups[0]
        if len(rows)==1:return (1<<len(u))-1,1,len(u)
        freq=Counter(i for e in rows for i in e)
        x=min(u,key=lambda i:(-freq[i],i))
        choices=[]
        for b in [False,True]:
            rest=frozenset(minimal({e-{x} for e in rows if not b or x not in e},w))
            if frozenset() in rest:continue
            n,k,t=step(rest)
            free=len(u)-1-len(set().union(*rest))
            choices.append((n<<free,k+int(b),t))
        cost=min(k for n,k,t in choices)
        return sum(n for n,k,t in choices),cost,sum(t for n,k,t in choices if k==cost)
    return step(frozenset(C))
def data665(name='index'):
    for line in Path(__file__).with_name(name+'.log').read_text().splitlines():
        if line.startswith('result '):
            p,C=json.loads(line[7:])
            yield tuple(p),{frozenset(map(tuple,c)) for c in C}
def measure(p,T,C):
    w=Work()
    support=len(set().union(*C))
    ans=count(C,w)
    print('dd',p,len(T),len(C),support,len(T)-support,ans,dict(w))
    if p[0]>16:
        n,_,_,hist,_,free,_,_=book(C,T,Work())
        assert (n>>free,min(hist),hist[min(hist)])==ans
if __name__=='__main__':
    selection=dict(data665())
    for p,V,B,T,D in trials():
        if p in selection:measure(p,T,selection[p])

