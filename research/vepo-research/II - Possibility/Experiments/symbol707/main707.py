from symbol707 import *
from learn702 import *
from core706 import all_effects
def trial(args,order):
    ix=Solver(*args)
    w=Work()
    ans=all_effects(ix.root,w)
    m=Map(order)
    v=m.compile(ix.root)
    n=m.sizes[v[0]]
    assert n==len(ans)
    for k in range(n):
        a,f=m.select(v,k)
        assert m.rank(v,a)==(k,f)
        assert (a,f) in ans
    return n,m.live(v),dict(m.w),dict(w)
if __name__=='__main__':
    ks=groups()
    for p,j,V,B,T,D,x,r in samples():
        K=ks[p]
        try:print('case',json.dumps([p,j,*trial((x,B,B|T,D,K),range(len(K)))]))
        except OverflowError as e:print("unknown",p,j,str(e))
