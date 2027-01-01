from move703 import *
from archive704 import Archive,evaluate
def queries(a,optional,w):
    opt=sorted(optional)
    ix=Archive(a.x,a.B,a.F,a.D,a.K,set(),optional)
    effects=ix.effects()
    for c,d in effects:
        assert (c[:3],d) in evaluate(effects,c[3],ix.work)
    rng=Random(704)
    counts=[]
    for x in [0,(1<<len(opt))-1]+[rng.getrandbits(len(opt)) for i in range(4)]:
        paths={q for q in opt if ix.bits[q]&x}
        direct=Lower(a.x,a.B,a.F,a.D,a.K,set(),paths)
        expected=direct.effects()
        assert evaluate(effects,x,ix.work)==expected.keys()
        counts.append(len(expected))
        merge(w,direct.work)
    return [len(optional),len(effects),counts,dict(ix.work)]
def run(sample,K):
    p,j,V,B,T,D,x,r=sample
    a=Pair(x,B,B|T,D,K)
    ans=candidates(a)
    chosen,c=discover(a,ans,Work())
    small={K[t][0] for t in chosen.values()}
    large={q for q,t,n in K}
    for tag,optional in [('group',small),('all',large)]:
        w=Work()
        try:res=queries(a,optional,w)
        except OverflowError as exc:print('unknown',p,j,tag,str(exc));continue
        print('case',json.dumps([p,j,tag,*res,dict(w)]))
if __name__=='__main__':
    ks=groups()
    for s in samples():run(s,ks[s[0]])
