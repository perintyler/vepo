from factor195 import *
from types import SimpleNamespace
from multi193 import solve as plan,replay
from ideal_index import Ideals
from random import Random

def choose(p):
    s=inverse(p)
    size=sum(bool(p[b]|s[b]) for b in p)
    best=(size,size*size,False,0)
    for dual,m in enumerate((p,s)):
        for h in p:
            if not p[h]|s[h]:continue
            *br,iso=parts(m,h)
            W.charge('cut',len(p)**2)
            cost=[size-sum(br).bit_count()+3]+[j.bit_count() for j in br]
            score=max(cost),sum(j*j for j in cost),bool(dual),h
            if score[0]<size:best=min(best,score)
    return best

def auto(p):
    start=W['entries']
    _,_,dual,h=score=choose(p)
    u=sum(p)
    if h:
        hist,e,stats=factor(inverse(p) if dual else p,h)
        f=(lambda x,y:e(u^x,u^y)) if dual else e
    else:
        d,H,*_=solve(p)
        hist=d.histogram(H)[2]
        f=lambda x,y:d.evaluate(H,x,y)
        stats=[len(d.edges),d.entries]
    assert W['entries']-start<=4000000 and len(hist)<=len(p)+1
    return score,hist,f,stats
def route(g,x,y,f):
    n=f(x,y)
    z=[]
    for i in range(n):
        for b in g.pred:
            W.charge("gradient",1)
            t=x&~(g.succ[b]|b) if x&b else x|g.pred[b]|b
            if f(t,y)==n-i-1:
                z.append((-1 if x&b else 1)*b.bit_length())
                x=t
                break
        else:raise AssertionError("no successor")
    assert x==y
    return z
def test():
    rng=Random(196)
    folder=Path(__file__).parent.parent
    truth={}
    for l in (folder/'square194'/'first.log').read_text().splitlines():
        if l.startswith('graph'):
            _,t,_,val=l.split()
            truth[t]={int(k):v for k,v in json.loads(val)[0].items()}
    import ast
    truth['021']=ast.literal_eval((folder/'twins195'/'first.log').read_text().splitlines()[1][8:-1])
    for t,p,rr in inputs():
        s=inverse(p)
        u=sum(p)
        g=SimpleNamespace(pred=p,succ=s,universe=u)
        idx=Ideals(g,W)
        try:
            score,hist,f,stats=auto(p)
            assert hist==truth[t]
            pairs=[(0,u)]
            for _ in range(2):
                pairs.append(tuple(idx.select(u,rng.randrange(idx.size(u))) for j in range(2)))
            n0=W['gradient']
            for x,y in pairs+[(y,x) for x,y in pairs]:
                z=route(g,x,y,f)
                assert replay(g,x,z)==y and len(z)==len(plan(g,x,y,u,W))
            print(t,score,stats,W['gradient']-n0,flush=True)
        except OverflowError as e:print(t,'cap',e)
    print(W)
if __name__=='__main__':test()
