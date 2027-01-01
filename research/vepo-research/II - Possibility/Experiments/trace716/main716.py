from patch715 import *
from trace716 import EffectFamily
def run(key,args):
    x,B,F,D,K=args
    family=EffectFamily(*args)
    z=family.diagram
    factors=sorted(factor(z,family.root,Work()),key=lambda n:z.top((n,0)))
    g=[[z.select((i,0),k) for k in range(z.sizes[i])] for i in factors]
    offset=family.root[1]
    w=Work()
    def pinned(args,delta,expected):
        c,u,y=family.recover(delta,w)
        assert c==expected
        return None,u,y,{}
    original=deviation.__globals__['witness']
    try:
        deviation.__globals__['witness']=lambda x,B,F,D,K,d,c:pinned(args,d,c)
        prog=deviation(args,g,offset,Work())
    finally:deviation.__globals__['witness']=original
    check=Work()
    result=verify(args,g,offset,prog,check)
    print("patch",key,result,dict(w),dict(check),dict(family.work))
    rng=Random(716)
    ranks=range(family.count) if family.count<=512 else [0,family.count-1]+[rng.randrange(family.count) for _ in range(128)]
    obs={j:q for j,(p,q,n) in enumerate(K)}
    mx=0
    total=Work()
    for k in ranks:
        v=Work()
        d,h=z.select(family.root,k)
        c,u,y=family.recover(d,v)
        assert h==c==sum(u[i]!=y[i] for i in x)
        assert valid(u,B) and valid(y,F)
        assert labels(x,obs)==labels(u,obs)==labels(y,obs)^d
        assert labels(u,D)==labels(y,D)
        v.charge('audit',sum(map(len,B))+sum(map(len,F))+6*len(K)+4*len(D)+len(x))
        mx=max(mx,v['read']+v['walk'])
        merge(total,v)
    print('inverses',key,len(ranks),mx,dict(total))
if __name__=='__main__':
    for name in ['double','greedy']:run(name,data(name))
    ks=groups()
    for p,j,V,B,T,D,x,r in samples():run((p,j),(x,B,B|T,D,ks[p]))
